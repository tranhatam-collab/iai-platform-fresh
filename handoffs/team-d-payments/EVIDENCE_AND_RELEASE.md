# Checklist evidence và release

Áp dụng lần lượt cho từng `site + rail + environment + candidate SHA`. Dùng một mã flow xuyên suốt. Ghi giờ UTC và thời điểm ICT vào receipt, giữ các bản lịch sử gắn ngày capture thật.

## 1. Intake và quyền cấu hình

- Khôi phục `docs/PAY_IAI_ONE_SITE_PAYMENT_ACTIVATION_INTAKE_BOARD_2026.md`, đúng form `PAY_IAI_ONE_VN_BANK_ACCOUNT_AND_SITE_ONBOARDING_FORM_2026.md` hoặc `PAY_IAI_ONE_INTERNATIONAL_BANK_ACCOUNT_AND_SITE_ONBOARDING_FORM_2026.md` và verdict Team 1 từ kho nội bộ có thẩm quyền. Ghi owner, trạng thái, next action, proof ref và ngày. Board thiếu nguồn thuộc `BLOCKED`.
- Khóa mapping tenant/site, `routing_mode=pay_iai_one` nếu dùng gateway, provider/channel, currency, đúng pháp nhân của merchant of record, account ownership đã mask, giá từ catalog server, return/cancel/callback, environment và target deploy. Dùng proof từ provider dashboard hoặc readback chính thức. Một route đang enabled vẫn cần receipt merchant, quyền hạch toán và giao dịch.
- Kiểm binding site-scoped và tách production/preview/sandbox: `PAY_IAI_ONE_API_KEY`, endpoint/base URL, signature key đúng verifier và các provider-specific secret IDs. Với mail, kiểm `MAIL_API_BASE_URL`, `MAIL_API_KEY`, `MAIL_API_WORKSPACE_ID`, `PAY_EMAIL_ADAPTER_INTERNAL_KEY`, và `MAIL_API_WEBHOOK_SECRET` ở runtime có inbound verify. Xác nhận `EMAIL_PROVIDER=mail_iai_one` nơi được chọn. Receipt ghi tên binding, scope, deployment và kết quả thử độc lập. Secret raw, session tokens, hồ sơ KYB, số tài khoản đầy đủ và PII ở kho giới hạn quyền.
- Mail Team xác nhận MX/SPF/DKIM/DMARC theo provider được duyệt, alias/inbound truth và domain allowlist đúng workspace. Theo sender policy Team D, receipt dùng `pay@`, billing/failure/refund dùng `billing@` theo profile, reply-to `support@`, `noreply@` được kiểm alias nhưng bị cấm làm sender payment. Giữ BCC theo gate của từng site và kiểm inbox thực tế ở Gmail, Outlook và mailbox nội bộ nơi checklist yêu cầu.

## 2. Kiểm thử và phục hồi

| Lớp | Receipt cần có |
|---|---|
| Source / CI | Repo, PR, head/base SHA, tên workflow/job, run URL, required check inventory, exit code, test counts gồm fail/skip, typecheck/build và secret scan. Thử CI từ clone sạch, xác minh output được xây từ đúng source. |
| Migration | Schema trước/sau, migration order, ảnh chụp metadata và count đúng phạm vi, duplicate/NULL/legacy report, backup ID, kết quả restore drill trên DB cô lập, kiểm integrity và rollback procedure. |
| Runtime | Environment, account/target, deployment ID, artifact digest hoặc release marker, health contract, secret binding readback và test tenant/router. Đối chiếu gateway Worker entry `pay.iai.one/src/index.ts` với bản triển khai. Dùng `apps/pay/src/server.ts` cho lane Node nếu deployment manifest xác nhận lane đó. |
| Staging E2E | Checkout → provider event → gateway ledger → verified callback → consumer ledger → quyền → email provider message ID → inbox → refund/cancel → quyền bị thu hồi đúng policy → finance reconciliation. Provider sandbox, DB, queue và mailbox phải cô lập. Ghi rõ rail, provider mode và đối chiếu các ID trong cùng một flow. |
| Failure / retry | Test đồng thời, replay, event lệch thứ tự, giá hoặc currency sai, sai tenant/merchant, crash giữa các bước, callback/email thất bại, mất kết nối sau provider call, checkout timeout, refund lỗi. Assert số charge, order, effect và provider send. Check kết quả bị mất xử lý có đường readback an toàn. |
| Vận hành | Dashboard/alert cho callback lag, stuck attempts, queue, mail bounce/uncertain, chênh ledger và sai merchant. Có owner/on-call, ngưỡng dừng, hold switch, chạy đối soát và biên bản rollback. Bảo toàn ledger và evidence khi quay phiên bản. |

### Receipt cho từng flow

| Trường | Điền từ đâu |
|---|---|
| `site`, `tenant_code`, `site_code`, `provider`, `currency`, `amount`, `merchant_ref` | Manifest đã ký và provider dashboard đã mask |
| `source_sha`, `deployment_id`, `environment`, `observed_at_utc` | CI artifact và deployment readback |
| `order_id`, `checkout_session_ref`, `provider_ref`, `provider_event_id` | Checkout, event receipt và provider settlement readback |
| `signature_verified`, `gateway_ledger_ref`, `consumer_ledger_ref`, `entitlement_ref` | Signed callback trace, truy vấn canonical/D1/PG chỉ đọc và trạng thái quyền |
| `template_id`, `provider_message_id`, `messages_ref`, `events_ref`, `delivery_attempt_ref`, `inbox_ref` | Mail API provider results, canonical records và inbox do QA đối chiếu |
| `refund_ref`, `reversal_ref`, `reconciliation_ref`, `rollback_receipt_ref` | Provider refund/cancel, quyền/ledger sau reverse, Finance/Ops sign-off |
| `review_ref`, `founder_decision_ref` | Independent QA/reviewer và decision log Team 1/Founder |

## 3. Evidence riêng của Team D

### Trạm Sài Gòn

Hồ sơ cùng ngày trong `docs/release-evidence/pay.iai.one/YYYY-MM-DD/tramsaigon.com/`.

| Gate | Files và điều kiện |
|---|---|
| `EXT-MAIL-01` | `dns-live-proof.json` lấy theo selector thật, `secrets-live-proof.json`, `public-send-guard-proof.json`, `mail-allowlist-readback.json`, `mail-readback.json`. Allowlist lấy từ runtime/API có thẩm quyền: `workspace_id`, `allowed_domains`, `verification_status`, `proof_ref` truy cập được bởi reviewer. Nếu thiếu allowlist proof thì lấy từ Mail owner và giữ trạng thái `BLOCK`. |
| `EXT-PAY-04` | `manifest.md`, `provider-response.json`, `d1-readback.json`, `mail-readback.json`, `ops-runtime-proof.json`. Gắn checkout/payment, provider signature, merchant/channel live đã xác minh và bản ghi canonical với cùng flow. |
| Activation | `checkout-screenshot.png`, `inbox-proof-pay@tramsaigon.com.eml`, `inbox-proof-customer-gmail.png`. Ba file từng được báo `MISSING` trong snapshot 2026-05-13. Lưu bản thật có quyền truy cập và khớp message ID/order. |

Mail readback gồm `payment_receipt`, `checkout_status_update`, `payment_failed_notice`, `refund_notice` theo đúng flow của từng template, có message ID và trạng thái quan sát được. Ghi `202 accepted`, provider `sent/delivered` và inbox receipt thành các lớp riêng. Với Wave 1, Team Mail cung cấp các chuỗi `action_ref → message_id → messages/events/delivery_attempts → DB log → inbox` theo checklist đích nhận.

### Trần Hà Tâm và Omdalat

- Trần Hà Tâm: `docs/reports/teamd/TRANHATAM_COM_PAYMENT_ACTIVATION_EVIDENCE_YYYY-MM-DD.json`. Checker có thể fallback về bản cũ hơn. Luôn ghi tên file thật và ngày, kiểm inbox truth cho cả bốn mailbox, đối chiếu bốn runtime bindings từ artifact thực, rồi xin Team D/Team 1 ghi nhận đối với `LOCAL_PROOF_ONLY`. Không tự sao chép trạng thái xác nhận sang ngày mới.
- Omdalat: `docs/reports/teamd/OMDALAT_COM_PAYMENT_ACTIVATION_EVIDENCE_YYYY-MM-DD.json`. Nộp mailbox/alias/inbound, gateway order/provider/session, mail messageId, canonical D1 và inbox trong cùng flow. SMTP relay acceptance và queue ID giữ nguyên là evidence transport. Phase 2 cần proof thật và quyết định Team 1 trước khi đổi claim sang `PAYMENT_LIVE`.
- Với lane Node có `PaymentEventEvidenceStore`, đối chiếu chuỗi audit `payment_email_accepted → payment_event_callback_received → payment_event_proof_attached` trên một canonical row. Xác minh build mới materialize trước khi thử route từ `dist`.

### Chạy checker

Chạy từ repo điều phối sau khi mount evidence đã duyệt vào đúng đường dẫn. Các lệnh dưới đây chỉ đọc input và in kết quả với `--no-write`. Chạy từng lệnh, ghi exit code và đối chiếu trường readiness trong báo cáo. `--status-only` có thể thành công ở lớp sinh báo cáo dù gate còn đỏ. Intake test lịch sử cần các fixture gốc dưới `docs/`.

```bash
evidence_date="$(TZ=Asia/Ho_Chi_Minh date +%F)"
node scripts/pay-team-d-intake-board-check.mjs --date="$evidence_date" --no-write
node scripts/pay-team-d-tranhatam-evidence-check.mjs --date="$evidence_date" --no-write
node scripts/pay-team-d-omdalat-evidence-check.mjs --date="$evidence_date" --no-write
node scripts/team-email-tramsaigon-ext-mail-01-check.mjs --date="$evidence_date" --no-write
node scripts/ext-pay-04-tramsaigon-status-check.mjs --date="$evidence_date" --no-write
node scripts/pay-team-d-tramsaigon-evidence-check.mjs --date="$evidence_date" --no-write
```

Sau khi khép input, chạy strict checker trong checkout dành cho evidence và dùng `scripts/team1-tramsaigon-pay-closeout.mjs` để gom báo cáo Trạm Sài Gòn. Closeout gọi checker con và có thể ghi báo cáo. Team 1 đối chiếu nguồn và ngày trước khi chấp nhận verdict. `overallPass` của checker có thể chỉ thể hiện chính sách giữ gate đúng. Đọc thêm `activationEvidenceComplete`, `liveClaimBlocked` và thiếu mục nào.

## 4. Trình tự ký và release

1. Builder giao từng PR exact SHA kèm receipt source, CI và lệnh kiểm lại. Independent QA lấy từ clean clone, kiểm policy/negative paths, ghi verdict cùng SHA. Nếu SHA đổi sau review, chạy lại job liên quan và cập nhật receipt.
2. Ops khóa manifest vendor/merchant/target và order migration, diễn tập backup/restore/rollback trên staging. QA ghi staging E2E cho từng rail, gồm webhook, durable store, entitlement, mail và refund/reversal.
3. Finance/Legal/Security duyệt merchant, thẩm quyền, giá trị giao dịch pilot, phí, phương án hoàn/đối soát và phạm vi dữ liệu. Founder duyệt pilot cụ thể. Ops chỉ bật canary sau khi có decision và xác minh được artifact/target.
4. Nộp live receipt đã kiểm đúng beneficiary, tiền tệ, nguồn thanh toán, provider ref, signed lifecycle, canonical row, quyền, email/inbox và đối soát settlement. Refund/reversal pilot theo phạm vi được duyệt, lưu chênh lệch và người xác nhận. Owner tự tái lập record bằng truy vấn đọc.
5. Team 1 ghi verdict theo từng site/rail. Khi gate bị khóa, verdict thiếu, sai merchant, mismatch SHA, thiếu approval hoặc thiếu proof thật, giữ row ở trạng thái phù hợp trước live. `READY_FOR_LIVE` cần toàn bộ evidence bắt buộc và quyết định gate đã mở. `LIVE` cần thêm proof deploy/canary vận hành đúng target. Khi phát hiện sai beneficiary, sai amount/currency, duplicate effect hoặc mất reconciliation, dừng mở rộng, chuyển Ops/Finance xử lý và ghi incident receipt.
