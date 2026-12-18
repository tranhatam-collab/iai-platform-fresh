// Team Pay, offline, pinned pair of application handlers. No production bindings.
import {it,expect,vi} from 'vitest';
import {DatabaseSync} from 'node:sqlite';
import {randomBytes,createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {createFixture,closeFixture,insertKey} from './helpers/gateway-fixture';
import {createSqliteD1,seedTenantSite} from './helpers/sqlite-d1';
import {setSePayEnv,insertSePayAccount,tx,hook,hmacHeaders} from './helpers/sepay-fixture';
import gateway from '../src/index';
import * as site from '../site.mjs';
vi.mock("cloudflare:sockets",()=>({connect(){throw new Error("No mail transport");}}));
const hash=(b:any)=>createHash("sha256").update(b).digest("hex");
// Include the standalone SKU posted by apps/web/src/pages/kits/solo-legal.astro.
const cases=[...site.P5_SKUS,...site.P1_SKUS,...site.KIT_SKUS,'p11','bundle', ...Object.keys(site.CHECKOUT_ADDONS).flatMap(k=>site.CHECKOUT_ADDONS[k].map((s:string)=>k+'+'+s))];
const runs=cases.flatMap(label=>['admin','r2_only'].map(storage=>({label,storage})));
it.each(runs)('site ↔ Pay ↔ signed SePay ↔ ledger ↔ grant ↔ reconcile: $label ($storage)',async ({label,storage})=>{
  expect(cases).toHaveLength(20);
  expect(new Set(cases).size).toBe(20);
  const [sku,addon_sku]=label.split('+');
  const f=createFixture(), sql=new DatabaseSync(':memory:'), gw=f.d1.sql;
  const key=randomBytes(32).toString('hex'),secret=randomBytes(32).toString('hex');
  const ids=seedTenantSite(gw,{tenantCode:'tranhatam',siteCode:'tranhatam-net',domain:'tranhatam.net'});
  const binding='THTNET_SEPAY';
  insertSePayAccount(f,{id:'pa_thtnet',tenantId:ids.tenantId,binding});
  setSePayEnv(f,{binding,bank:'MBBank',holder:'TEST ONLY',account:'0000000010',codePrefix:'PIO',secret});
  await insertKey(gw,{id:'store_key',...ids,plaintext:key,scopes:['internal:checkout-session:create']});
  const files=new Map<string,Uint8Array>();
  const root=new URL('../../net-release/',import.meta.url);
  const manifest=JSON.parse(readFileSync(new URL('checks.json',root),'utf8'));
  // The gateway's SQLite helper uses run() inside batch, discarding SELECT rows.
  // Match D1's SELECT behavior without editing either project.
  const db=createSqliteD1(sql), prepare=db.prepare.bind(db);
  db.prepare=(query:string)=>{
    const stmt=prepare(query);
    if(/^\s*SELECT/i.test(query))stmt.run=stmt.all.bind(stmt);
    return stmt;
  };
  const env={ENVIRONMENT:'test',SITE_URL:'https://tranhatam.net',EMAIL_PROVIDER:'mock',AI_PROVIDER:'mock',
    DB:db,PAYMENT_PROVIDER:'pay-iai-one',PAY_IAI_ONE_API_KEY:key,
    SALES_P5:'true',SALES_P1:'true',SALES_K1:'true',SALES_K2:'true',SALES_K3:'true',SALES_K4:'true',SALES_K5:'true',SALES_BUNDLE:'true',SALES_P11:'true',
    FILES:{
      async put(k:string,stream:ReadableStream){files.set(k,new Uint8Array(await new Response(stream).arrayBuffer()));return this.head(k)},
      async head(k:string){const z=files.get(k);return z?{key:k,size:z.length,uploaded:new Date()}:null},
      async get(k:string){const z=files.get(k);return z?{body:new Response(z).body,size:z.length,httpEtag:hash(z)}:null}}};
  const trace:string[]=[];
  let loseDetails=false;
  vi.stubGlobal('fetch',async (url:string,init:any)=>{
    if(new URL(url).origin!=='https://pay.iai.one'||init.redirect!=='manual')throw Error('outbound denied');
    if(loseDetails && new URL(url).pathname.startsWith('/v1/payments/'))return new Response('{}',{status:503});
    const r=await gateway.fetch(new Request(url,init),f.env as never);
    const body:any=await r.clone().json();
    trace.push(new URL(url).pathname.split('/').slice(0,3).join('/')+' '+r.status+' '+(body.code??''));
    return r;
  });
  const count=(q:string,...a:any[])=>sql.prepare(q).get(...a)?.n;
  const call=(path:string,init?:RequestInit)=>site.app.fetch(new Request('https://tranhatam.net'+path,init),env);
  const expected=[...(sku==='bundle'?site.BUNDLE_KITS:[sku]),...(addon_sku?[addon_sku]:[])].filter(k=>k in manifest);
  try {
    // Mirror the verified seven-object R2 inventory separately from the admin upload flow.
    if(storage==='r2_only'){
      for(const [k,m] of Object.entries<any>(manifest)){
        const file=readFileSync(new URL(m.file,root));
        expect(hash(file)).toBe(m.sha256);
        files.set(k==='f3'?'f3/bo-khoi-dong.zip':'kits/'+k+'/bo-kit.zip',file);
      }
      expect(files.size).toBe(7);
    }
    for (const k of [...expected,...(label==='k1'?['f3']:[])]) {
      const m=manifest[k],file=readFileSync(new URL(m.file,root));
      expect(hash(file)).toBe(m.sha256);
      const path='/admin/api/'+(k==='f3'?'f3':'kits/'+k)+'/package';
      if(storage==='admin'){
        const data=new FormData();
        data.set('file',new File([file],k+'.zip',{type:'application/zip'}));
        const up=await call(path,{method:'POST',body:data});
        const body=await up.json();
        expect(up.status,JSON.stringify([k,body.code,body.error])).toBe(201);
        expect(body.sha256).toBe(m.sha256);
      }
      const details=await (await call(path)).json();
      expect(details.exists).toBe(true);
      if(storage==='admin')expect(details.meta.sha256).toBe(m.sha256);
      else expect(details.meta).toBeNull();
      expect(details.size).toBe(m.bytes);
      if(k==='f3'){
        const obtain=await call('/api/f3/download',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email:'starter@example.invalid',consent_processing:true,turnstile_token:'local'})});
        expect(obtain.status).toBe(201);
        const d=await call((await obtain.json()).downloadPath);
        expect(d.status).toBe(200);
        expect(hash(new Uint8Array(await d.arrayBuffer()))).toBe(m.sha256);
      }
    }
    const req=new Request('https://tranhatam.net/api/checkout',{method:'POST',headers:{'content-type':'application/json','cf-connecting-ip':'192.0.2.1'},body:JSON.stringify({sku,addon_sku,email:'buyer@example.invalid',name:'Người thử',consent_terms:true,consent_processing:true,consent_marketing:false,turnstile_token:'test'})});
    const result=await site.app.fetch(req,env);
    const o:any=await result.json();
    expect(result.status,JSON.stringify([o.code,o.error,trace])).toBe(201);
    const id=o.orderId,code=o.instructions.transferNote;
    const get=(k:string,token=o.accessToken)=>call('/api/orders/'+id+'/kit/'+k,{headers:{'x-order-token':token}});
    for(const k of expected)expect((await get(k)).status).toBe(404);
    expect(code).toMatch(/^PIO[A-Z0-9]{8}$/);
    expect(o.instructions.amountVnd).toBe(o.amountVnd);
    if(label==='p11')expect(o.amountVnd).toBe(990000);
    const nowVN=new Date(Date.now()+7*3600000).toISOString().slice(0,19).replace('T',' ');
    // Production may leave the structured code blank. Retain a bounded code in the bank description.
    const message=storage==='admin'?code:'MB '+code+' THANH TOAN';
    const body=JSON.stringify(tx({gateway:'MBBank',accountNumber:'0000000010',transactionDate:nowVN,
      code:storage==='admin'?code:null,description:message,content:message,transferAmount:o.amountVnd,referenceCode:'FT-SYNTHETIC-1'}));
    const headers=await hmacHeaders(secret,body,Math.floor(Date.now()/1000));
    const bad=await hook(f,'tranhatam',body,{...headers,'x-sepay-signature':'sha256=invalid'});
    expect(bad.status).toBe(401);
    await site.advanceOrder(env,id);
    expect(count("SELECT count(*) n FROM entitlements")).toBe(0);
    const r=await hook(f,'tranhatam',body,headers);
    expect(r.status,JSON.stringify([r.body.code,r.body.reason])).toBe(200);
    expect(r.body.success).toBe(true);
    expect((await hook(f,'tranhatam',body,headers)).body.success).toBe(true);
    const transferEvents=()=>gw.prepare("select count(*) n from provider_events where tenant_id=? and provider_code='sepay' and event_type='sepay:in' and signature_valid=1 and processed=1").get(ids.tenantId)?.n;
    expect(transferEvents()).toBe(1);
    const reviews=()=>gw.prepare("select case_type,case_status,actual_amount from reconciliation_cases where tenant_id=? and provider_code='sepay' and provider_order_id=?").all(ids.tenantId,code);
    expect(reviews()).toEqual([]);
    // A second bank transfer with the same code is different from a retry of the first webhook.
    const second=JSON.stringify({...JSON.parse(body),id:92705,referenceCode:'FT-SYNTHETIC-2'});
    const otherHeaders=await hmacHeaders(secret,second,Math.floor(Date.now()/1000));
    for(let i=0;i<2;i++)expect((await hook(f,'tranhatam',second,otherHeaders)).body.success).toBe(true);
    expect(transferEvents()).toBe(2);
    expect(reviews()).toEqual([
      {case_type:'duplicate_payment',case_status:'open',actual_amount:o.amountVnd}
    ]);
    loseDetails=true;
    await site.advanceOrder(env,id);
    expect(sql.prepare('select status from orders where id=?').get(id)?.status).toBe('pending');
    expect(count("SELECT count(*) n FROM entitlements")).toBe(0);
    expect(count("SELECT count(*) n FROM ledger_entries")).toBe(0);
    loseDetails=false;
    await site.advanceOrder(env,id); await site.advanceOrder(env,id);
    expect(sql.prepare('select status from orders where id=?').get(id)?.status,JSON.stringify(trace)).toBe('paid');
    expect(gw.prepare('select count(*) n from ledger_transfers where tenant_id=? and transfer_type=?').get(ids.tenantId,'payment_capture')?.n).toBe(1);
    expect(gw.prepare("select sum(case when entry_side='debit' then amount else -amount end) n from ledger_entries where tenant_id=?").get(ids.tenantId)?.n).toBe(0);
    expect(count("SELECT count(*) n FROM ledger_entries WHERE order_id=? AND kind='thu'",id)).toBe(1);
    const skus=[...(sku==='bundle'?site.BUNDLE_KITS:[sku]),...(addon_sku?[addon_sku]:[])];
    expect(count("SELECT count(*) n FROM entitlements WHERE source_order=?",id)).toBe(skus.length);
    const before=count("select count(*) n from email_outbox");
    expect(before).toBeGreaterThan(0);
    await site.advanceOrder(env,id);
    expect(count("select count(*) n from email_outbox")).toBe(before);
    let downloads=0, refundedSku='';
    if(expected.length){
      const listing=await call('/api/orders/'+id+'/kits',{headers:{'x-order-token':o.accessToken}});
      expect(listing.status).toBe(200);
      const kits=(await listing.json()).kits;
      expect(kits.map((k:any)=>k.sku).sort()).toEqual([...expected].sort());
      for(const item of kits){
        expect(item.ready).toBe(true);
        expect(item.downloadable).toBe(true);
        expect(item.downloadPath).toBe('/api/orders/'+id+'/kit/'+item.sku);
      }
      expect(await site.sweepKitDeliveries(env)).toBe(1);
      expect(await site.sweepKitDeliveries(env)).toBe(0);
    }
    for(const k of Object.keys(manifest).filter(k=>k!=='f3'&&!expected.includes(k))){
      expect((await get(k)).status).toBe(404);
    }
    for (const k of expected) {
      const res=await get(k);
      expect(res.status).toBe(200);
      expect(hash(new Uint8Array(await res.arrayBuffer()))).toBe(manifest[k].sha256);
      expect((await get(k,'invalid')).status).toBe(404);
      downloads++;
    }
    const mails=count("select count(*) n from email_outbox");
    if (addon_sku==='p11'||label==='k1'||label==='p11'){
      refundedSku=addon_sku??sku;
      const amountVnd=sql.prepare('select amount from order_lines where order_id=? and sku=?').get(id,refundedSku)?.amount;
      const result=await site.recordRefund(env,id,{sku:refundedSku,amountVnd,reason:'offline file regression'});
      expect(result.remainingVnd).toBe(o.amountVnd-amountVnd);
      for(const k of expected) expect((await get(k)).status).toBe(k===refundedSku?404:200);
      expect(await site.sweepKitDeliveries(env)).toBe(0);
      expect(count("select count(*) n from email_outbox")).toBe(mails);
      expect(count("select count(*) n from ledger_entries where kind='hoan' and reconciled=0")).toBe(1);
    }
    if (site.P5_SKUS.includes(sku)){
      const refunded=await site.recordRefund(env,id,{amountVnd:o.amountVnd,reason:'offline fixture'});
      expect(refunded.locked).toBe(true);
      expect(count("select count(*) n from entitlements where status='locked' and source_order=?",id)).toBe(1);
      expect(count("select count(*) n from ledger_entries where kind='hoan' and reconciled=0")).toBe(1);
    }
    const summary=await site.reconcileDaily(env,new Date());
    expect(summary.checked).toBe(1);
    expect(summary.mismatches,JSON.stringify(trace)).toBe(0);
    expect(count("SELECT count(*) n FROM reconciliation_rows WHERE result='match'")).toBe(1);
    expect(count("SELECT count(*) n FROM ledger_entries WHERE kind='thu' AND reconciled=1")).toBe(1);
    expect(count("SELECT count(*) n FROM ledger_entries WHERE kind='hoan' AND reconciled=1")).toBe(0);
    expect((await site.reconcileDaily(env,new Date())).skipped).toBe(true);
    console.log('RECEIPT_NET',JSON.stringify({label,storage,vnd:o.amountVnd,grants:skus.length,downloads,mails,f3:label==="k1",refundedSku,reconciled:summary.checked,refund_local:!!refundedSku||site.P5_SKUS.includes(sku)}));
  } finally {vi.unstubAllGlobals();sql.close();closeFixture(f);}
},15000);
