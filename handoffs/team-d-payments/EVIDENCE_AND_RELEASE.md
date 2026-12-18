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

## 5. Kiểm tra và sửa SePay ngày 14/12/2026

**HOLD mở bán thêm.** Biên nhận chốt 13:15 ICT. Lúc 13:17 ICT đã kiểm lại cả sáu URL Vercel, kết quả không thay đổi. Đã đọc 11 cấu hình trên [SePay](https://my.sepay.vn/webhooks), 9 cấu hình còn hoạt động. Tại [Vercel](https://vercel.com/tranhatam-6714s-projects/~/settings/invoices), nhóm báo `Overdue`, hóa đơn 25/11 còn 21,24 USD. Shop, Chốt Cọc, Sách đều trả HTTP 402 và `DEPLOYMENT_DISABLED` trên cả trang chủ và URL webhook. Vercel ghi trạng thái bản dựng là `READY`. Chưa chứng minh thanh toán hóa đơn sẽ tự khôi phục cả ba site.

[Biên nhận JSON](SEPAY_RECEIPT_2026-12-14.json) · [Bản vá F-05](TRANHATAM_NET_F05_2026-12-14.patch). Mỗi repo có đường dẫn, remote, nhánh, SHA và số thay đổi trong `source`. Chi tiết phiên bản đang phục vụ, thời điểm, kết quả, truy vấn tổng hợp và kiểm thử nằm trong các phần `vercel`, `cloudflare`, `supabase` và `test_receipts`. Các số E1–E8 chỉ dùng trong biên nhận này.

### Giao dịch cần xử lý trước

- **E8, 20:27 ngày 11/12.** Một khoản thử 10.000 ₫ cho `tranhatam.net`. Mã và tham chiếu ngân hàng trùng giữa SePay và D1. Sáu lần gửi lỗi gồm bốn lần sang Shop và hai lần sang hai webhook Chốt Cọc. Không có mã của các site này trong nội dung. Cổng nhận HTTP 200, xác minh chữ ký, xử lý xong, một bút toán thu với nợ và có cùng 10.000 ₫. Không gửi lại. Site ghi giao hàng, hoàn nội bộ và khóa quyền, hai dòng thu và hoàn đều chưa đối soát. Chưa có bằng chứng thư vào hộp đích. Tìm theo mã đơn ở bốn Gmail được nối không có kết quả.
- **E6 và E7, ngày 08/12.** Hai khoản 10.000 ₫ lúc 11:16 và 15:57 chung mã, khác tham chiếu. Webhook gateway được tạo 11:47 sau E6. Chỉ E7 khớp tham chiếu khoản thu. Tách E6 đối soát thủ công với Finance. Kiểm tra E7 theo hồ sơ K-25 và E8 theo F-05. Truy vấn SePay chiều ra 08–14/12 không tìm thấy khoản 10.000, 20.000 hoặc 30.000 ₫. Cần bằng chứng ngân hàng riêng trước khi kết luận đã hoàn. Không tự trả tiền, tự ghi sổ hay tính các khoản thử vào doanh thu khách ngoài.
- **Sách.** Hai khoản SePay chưa khớp trong bảng riêng có ngày 28/10 và 12/11, không có mã THT, chưa gắn đơn. Kiểm tra sổ ngân hàng gốc trước khi phân bổ. Không gán hai khoản này cho 11 SKU mới.

### Xử lý theo repo và điều kiện tiếp tục

| Thứ tự | Repo và webhook | Bằng chứng | Việc tiếp theo |
|---|---|---|---|
| 1 | `pay.iai.one` #81830 và `Tranhatam.net` | `VERIFIED_CURRENT` đã thêm PIO + 8 chữ hoặc số, bật xác thực thanh toán, chỉ mã PIO và tự thử lại khi lỗi. Đã tải lại giao diện và đối chiếu MCP. 154/154 ca cục bộ gateway. 9 cờ bán đang bật tại /api/config. D1 chỉ có 2 đơn nội bộ. | Team Pay và T1 xử lý bản vá bên dưới, kiểm đơn mới qua bộ lọc và đối soát. Không suy ra nghiệm thu 9 SKU từ F-05. |
| 2 | `namtrieu10d` #70903 | `BLOCKED` 402 trên shop.tranhatam.com. SHA Vercel 86904bb, 24/24 ca local. Nhận mọi tiền vào. | Infra khôi phục site. Shop phát mã NT10D kèm dấu cách, SePay yêu cầu tiền tố chữ cái. Chuẩn hóa song song mã cũ và mới, thử đúng, sai và lặp trước khi lọc. |
| 3 | `chotcoc` #75121 và #75119 | `VERIFIED_CURRENT` đã tạm ngưng #75119, giữ #75121 đúng tên trong docs/SEPAY_WEBHOOK_STATUS.md. Cùng MB, URL, JSON, HMAC, 4 giao dịch trùng, 3 cặp HTTP 200. Sáu kiểm tra local ở d067fd6. | 402 và F-CC-01/04 còn chặn. Cần quyết định mô hình nhận cọc và xử lý khóa theo F-CC-08. Mã BG + 8 của báo giá có thể có gạch nối. Tránh dùng mẫu BG + 16 của Bàn Giao. Bản chính vẫn nhận tiền không liên quan. |
| 4 | `may-kiem-tien-tu-dong-` #80719 và `WEB-TRANHATAM.COM` #73391 | `VERIFIED_CURRENT` cùng lọc THT + 8. Bản #80690 vẫn tắt. API .com GET 405. Sách 402, 11/11 SKU pending_approval, đơn 99.000 ₫ hết hạn chưa trả, 0 đơn VietQR chờ còn hạn. Kiểm thử cục bộ 117/117 và 12/12. SHA deploy Sách chưa xác định. | Đội hai site tách mã sau khi kiểm đơn cũ. Chỉ chạy đơn kín mới sau khi xác thực lại dịch vụ, thụ hưởng, webhook. Đối chiếu một dòng tiền, quyền, thư và ZIP trước khi mở danh mục. |
| 5 | `iai-goi-viec` #73866 | `VERIFIED_CURRENT` GV, HTTP 201 ngày 18/11, một sự kiện, một dòng sổ, có thời điểm cấp hàng. 23/23 ca local. | Kiểm phiên khách và tệp tải. |
| 6 | `iai-ban-giao` #73862 | `VERIFIED_CURRENT` BG, HTTP 201, một sự kiện matched, một quyền cùng người, sản phẩm, dự án và chế độ. 29/29 ca backend local. | Xác nhận tệp được giao. Tương quan quyền theo thuộc tính chưa phải khóa ngoại của đơn. |
| 7 | `iai-chot-viec` #73855 | `VERIFIED_CURRENT` CV, HTTP 201, một sự kiện, đơn kit paid. Route tải kiểm trực tiếp trạng thái paid, không cần hàng entitlements cho kit. 27/27 ca local. | Cả ba trang 5–7 chuyển tới Cloudflare Access. Mỗi bên có một đơn 490.000 ₫. Cần kiểm đầy đủ phiên tải, hóa đơn, hoàn tiền và duyệt phạm vi truy cập trước khi công khai. |
| 8 | `Universe.iai.one` #82976 | `VERIFIED_CURRENT` cấu hình staging API Key, UNIV + 10, không tự thử lại, GET 401, 0 lần gửi. 3/3 ca FastAPI dùng SQLite và dữ liệu giả lập. | Team Infra và Pay kiểm lớp Access, phiên mua Genesis được duyệt, webhook thật, giao quyền, hóa đơn và thu hồi sau hoàn. Chưa có bằng chứng production. |

### Bản sửa F-05 và cách phục hồi

- `VERIFIED_CURRENT` nhật ký Worker 12, 13 và 14/12 cùng ghi `pay_iai_one_status_http_409`. Khi thu tiền, đơn lưu tham chiếu ngân hàng. Bộ nối gửi nó vào `provider_order_id`. Cổng K-25 trả `PROVIDER_ORDER_MISMATCH` nếu mã không khớp. D1 xác nhận bản ghi F-05 có tham chiếu ngân hàng và chỉ dẫn chuyển khoản còn mã PIO.
- `VERIFIED_WORKTREE_ONLY` trên nhánh `codex/sepay-f05-reconcile-20261214` từ `fac66c9`. Chọn mã theo phiên, kiểm định danh trả về, giữ riêng chứng từ ngân hàng, đưa lỗi vào hộp duyệt, giữ cờ đối soát khi thiếu số tiền ở trạng thái chưa xác nhận. Đơn thử không tự cộng vào doanh thu. Trước sửa 6/26 ca tái hiện lỗi. Sau sửa cuối `pnpm check` thoát 0, 372/372 ca, 69 tệp, dựng 32 trang, dry-run Worker, Guardian 36 tệp không vi phạm, 9 phép kiểm hàng việc. Mô hình 79 ca gồm 3 lỗi dự kiến.
- Áp dụng `git apply --check` rồi `git apply` với bản vá trên đúng nền sạch nếu chưa có worktree. Đã thử tái tạo bốn file và kiểm chiều ngược. Chỉ sau khi được duyệt phát hành, kiểm cron 06:30 ICT, so mã đơn và tiền tại cả hai D1. Kỳ vọng F-05 khớp thu, quyền vẫn khóa, không ghi thêm dòng thu hay xác nhận tiền hoàn thay ngân hàng. Không sửa các kết quả cũ. Nếu lỗi mới gây lệch, dừng mở rộng, khôi phục phiên bản Worker đã lưu sau khi được duyệt. Không lùi sổ tiền.
- SePay có thể phục hồi bằng cách bỏ lọc PIO trên #81830, tắt hai tùy chọn xác thực và thử lại về mốc cũ, sau đó tắt mẫu PIO nếu không còn bên dùng. Chỉ bật lại #75119 nếu có bằng chứng bản chính không đáp ứng, tránh bật cả hai cùng lúc. Không xóa lịch sử hoặc gửi lại hàng loạt.
- MB doanh nghiệp đuôi 5586 đang kết nối. Hồ sơ K-25 ghi Thành Tâm Phát cho .net. Không sử dụng làm bằng chứng nhận tiền cho KASAN hay pháp nhân khác. Không thay đổi khóa, nơi nhận, phương thức USD, quyền truy cập hoặc phê duyệt phát hành.

[Hướng dẫn cấu hình mã SePay](https://developer.sepay.vn/vi/sepay-webhooks/cau-hinh-ma-thanh-toan) · [Mã lỗi Vercel](https://vercel.com/docs/errors/deployment_disabled)

SHA-256 của biên nhận là `a040fefcc358a4e09b49af154756d959be0e2e3c61db3b26caeda33f66bfc679`. SHA-256 của bản vá là `cb4723fa0f2b5b4933086df15cff7f1bda26eb467dd438349600a9e7e592f10d`.

## 14/12/2026 · Team Pay kiểm lại sáu lượt lỗi SePay, 14:38 ICT

**HOLD mở mới. P0** — [Shop](https://shop.tranhatam.com/) và [Chốt Cọc](https://chotcoc.iai.one/) cùng hai đường dẫn `/api/webhooks/sepay` trả HTTP 402, header `x-vercel-error=DEPLOYMENT_DISABLED` lúc 14:38:23–25. Màn hình [hóa đơn Vercel](https://vercel.com/tranhatam-6714s-projects/~/settings/invoices) ghi quá hạn 21,24 USD, hóa đơn 25/11. Chưa thanh toán. Trạng thái build trên dashboard không chứng minh tên miền phục vụ được. Chưa có xác nhận Vercel rằng xử lý hóa đơn là đủ để khôi phục.

[Biên nhận đọc lại, lệnh, SHA và kết quả](SEPAY_402_RECHECK_2026-12-14.json) · SHA-256 `f5c65ea6ce8ea457b930bed69105863e5f52f63d1721956526a9d443c037ff50`. Nguồn bàn giao là checkout `tranhatam-collab/iai-platform-fresh`, nhánh `handoff/team-d-payments-2026-12-03`, HEAD `5fa0f73f73cf907b2df7338ab4b37f8e4f7274fc`. Worktree đã có thay đổi. Giữ nguyên biên nhận cũ và bản vá F-05.

### Giao dịch đã xác minh

- `VERIFIED_CURRENT` · [Nhật ký SePay](https://my.sepay.vn/webhooks) từ 01–14/12 có đúng sáu lần gửi lỗi ngày 11/12. Bốn lần #70903, một #75121 và một #75119, cùng một giao dịch 10.000 ₫, mã PIO kèm 8 ký tự. Cả sáu trả 402. Cùng giao dịch tới gateway #81830 trả 200 lúc 20:27:47. Không phát lại vào shop hoặc Chốt Cọc.
- `VERIFIED_CURRENT` · D1 gateway và site cùng ghi thời điểm thu 11/12 lúc 20:27:46.498 ICT. Đơn `test-10k` của `tranhatam.net`. Gateway có một lần thu, hai dòng sổ cân nhau, `paid`, giao hàng `pending`, số bản ghi hoàn bằng 0. Site có thời điểm giao và ghi hoàn nội bộ lúc 20:33:03.259, cả thu lẫn hoàn chưa đối soát, ba ngày 12–14/12 đều `check_failed`. MCP SePay trên chính tài khoản nhận, lọc tiền ra đúng 10.000 ₫ ngày 11–14/12, trả 0 kết quả và hết trang. Chưa có bằng chứng hoàn qua ngân hàng. Không tính là doanh thu khách hoặc tự hoàn thêm.
- `VERIFIED_CURRENT` · 9/11 webhook bật. #70903 nhận bằng API Key và bật xác minh. #75121 dùng HMAC và chưa bật xác minh. #75119 trùng đích đã tắt từ trước, kiểm lại vẫn tắt. Không thay cấu hình, khóa, mẫu mã hay lịch sử. Mẫu BG 16 ký tự dùng cho Bàn Giao không khớp mã BG 8 ký tự của Chốt Cọc. Mẫu NT10D hiện có khoảng trắng. Chưa lọc cứng khi còn mã cũ.
- Cài chính thức [SePay cho Codex](https://my.sepay.vn/ai-agent#skills) từ `sepayvn/sepay-skills`, plugin `sepay@sepay` 1.0.4 đã bật và CLI 0.1.9. CLI chưa đăng nhập riêng. Truy vấn sử dụng MCP SePay đã có quyền. Không sao chép khóa.

### Bản vá cục bộ và giới hạn

Mỗi bản vá có nguồn, branch, SHA và hash từng tệp trong JSON. Trước khi dùng, đối chiếu đúng SHA gốc và chạy `git apply --check` trong checkout sạch tương ứng. Đã áp thử từng patch lên bản sao tệp gốc, khớp 23/23 tệp. Mọi thay đổi dưới đây là `VERIFIED_WORKTREE_ONLY`.

| Ưu tiên và nguồn | Sửa và kiểm tra | Điều kiện còn thiếu |
|---|---|---|
| 1 · [Namtrieu10D](NAMTRIEU10D_SEPAY_2026-12-14.patch) · `86904bb9ca42` khớp nguồn Vercel | Kiểm người nhận và mã mâu thuẫn, tách PIO sau xác thực, trả kết quả theo biên nhận khi nhận lại. Next 15.5.29. Typecheck, 733/733, build 78/78 trang. Handler đã build được gọi cục bộ với ba tình huống 421/401/200, PIO trả `success=false`, 0 fetch | Xác minh lại HTTPS, tài khoản và pháp nhân shop, trạng thái CHECKOUT_ENABLED, thử đơn riêng với DB thật, giao tệp, kiểm tải, thư, đối soát và hoàn. Không suy ra giá trị biến từ tên |
| 2 · [Chốt Cọc](CHOTCOC_SEPAY_2026-12-14.patch) · `e4690c37b961` kế thừa bản sửa memo, khác nguồn production `d067fd632d18` | Bỏ điền hộ tài khoản nhận, chặn tiền lẻ, sai ngân hàng, quá hạn và mã nhập nhằng. ETag chống ghi đè cùng lúc, tiếp tục được sau lỗi ghi một phần. 453 phép kiểm, 11 assertion P0, 19/19 ca handler với kho mô phỏng, thêm 15 vòng đều đạt. Chrome cục bộ 36 kiểm tra, 13 ảnh thử, giải mã VietQR khớp. Lần đầu đường dẫn đọc ảnh sai, đã chạy lại đúng thư mục và kiểm cả số lỗi do script in ra | Có tên BLOB_STORE_ID và SEPAY_WEBHOOK_SECRET. Không thấy DEPOSIT_REGISTER_ENABLED trong danh sách Production. Cờ giao diện vẫn tắt. Cần nghiệm thu trên Blob riêng, kiểm lỗi ghi và đối soát nếu retry nhà cung cấp tắt. Cần kế toán và pháp lý chốt mô hình nhận cọc F-CC-04, rồi CC-4 thử thật |
| 3 · [Pay, cách ly dữ liệu đối soát](PAY_RECONCILIATION_2026-12-14.patch) · `fb039094e4f1` | Liên kết theo ID khoản thanh toán và kiểm tenant, không dùng mã trong chứng cứ để tra đơn khác. Ca trước đánh dấu lỗi dự kiến đã thành kiểm tra bắt buộc. Typecheck, 1.014/1.014 ca gồm kiểm liên kết sai. Chỉ tái hiện với fixture | Thẩm định độc lập, kiểm môi trường riêng và duyệt candidate. Không suy ra có sự cố rò rỉ thực tế |
| 4 · [Pay sandbox](PAY_N004_SANDBOX_2026-12-14.patch) và [NLA](NLA_N004_SITE_2026-12-14.patch) · REQ-N-004 | Hợp đồng thử và cách chạy ở `src/sandbox/README.md`. Site 366/366. Một luồng cục bộ với hai D1 Miniflare, mô phỏng PayPal và Turnstile, thu 300 cent, hoàn 300 cent, thu hồi quyền, 2 thông báo chờ gửi | `BLOCKED` PayPal Sandbox bên ngoài, hồ sơ Business KASAN, quyết định về luồng và điều khoản. Không dùng hồ sơ Thành Tâm Phát để mở cho KASAN |

Quét Trivy offline ngày 14/12 trước cập nhật báo ba cảnh báo của cross-spawn và ba của Next. Sau cập nhật khóa phụ thuộc, không còn cảnh báo trong bốn tập đã quét. Gateway dùng bản kê cài đặt cục bộ. Semgrep bốn quy tắc cục bộ trên 17 tệp JS/TS không báo lỗi. Gitleaks trên năm patch không phát hiện khóa. Quét cả tệp nguồn ghi một cảnh báo tại mẫu thử có sẵn trong `tests/lib-payments.test.mjs:831`, dòng này trùng HEAD và nằm ngoài patch. Mức kiểm tra này chưa thay thế kiểm toán độc lập.

### Thứ tự khôi phục

1. Chủ tài khoản xử lý hóa đơn hoặc cho phép chi đúng hóa đơn. Infra kiểm lại hai tên miền, hai URL callback, alias, phiên bản đang phục vụ và trạng thái giới hạn của team. Nếu vẫn trả 402, tra cứu theo [hướng dẫn của Vercel](https://vercel.com/docs/errors/DEPLOYMENT_DISABLED).
2. Pay và Finance đối chiếu F-05 riêng với sổ ngân hàng, quyền và thư của đơn thử .net, bảo toàn ba lỗi lịch sử. Không tự chuyển tiền để bù dòng hoàn nội bộ.
3. Dev và QA áp từng bản vá đúng gốc, chạy lại staging độc lập. Với mỗi site, kiểm một đơn, chữ ký, một lần vào sổ, giao hoặc xác nhận cọc, thử gửi lại và tình huống lỗi, hóa đơn và hoàn. Chỉ mở từng site sau khi có bằng chứng và phê duyệt đúng ứng viên. Nếu sai lệch, dừng mở mới, giữ quyền đối soát, khôi phục bản đã xác minh theo runbook của site. Chưa diễn tập rollback hoặc triển khai.

## 14/12/2026 · Team Pay · kiểm tra lại lúc 15h49 ICT

**HOLD mở rộng bán.** P0 ở ba cửa hàng Vercel và khâu giao ZIP trên `tranhatam.net`. Lần này chỉ sửa cục bộ, thử nghiệm và đọc dữ liệu tổng hợp. Không phát lại giao dịch, đổi khóa, ghi production, chuyển tiền, nộp hóa đơn Vercel, commit hay triển khai.

[Biên nhận JSON](PAY_E2E_2026-12-14.json) · SHA-256 `1b3d87d3f6534638e6869827ff50b018a6086fefa2c833edc421905d01837d59`. Mục này bổ sung cho bản kiểm lúc 14h39 cùng ngày. Checkout Team D `tranhatam-collab/iai-platform-fresh` ở nhánh `handoff/team-d-payments-2026-12-03`, nền `5fa0f73f73cf907b2df7338ab4b37f8e4f7274fc`, đã có thay đổi cục bộ. File mới ở worktree. Mở JSON để lấy phiên bản, lệnh, từng ca, thời gian UTC, kết quả GET, SQL tổng hợp, mã băm và trạng thái nhánh riêng.

### Thứ tự xử lý sự cố và mở bán

| Ưu tiên / đội | Phạm vi kiểm chứng | Điều kiện để tiếp tục |
|---|---|---|
| P0 · T0, T1, T2 · tranhatam.net | `VERIFIED_CURRENT` Worker `22a1b8fd` bật 9 cờ, kho `tranhatam-net-files` trống, không có metadata kit. D1 chỉ có 2 đơn `test-10k`, một hết hạn, một ghi hoàn. API admin trả 302 sang Access. Tên Worker staging trong cấu hình trả 10007 ở tài khoản đã kiểm. AI_PROVIDER trỏ aiagent nhưng chưa thấy tên khóa AIAGENT trong bindings. | Ưu tiên chặn rủi ro thu tiền khi chưa giao được hàng. T0 quyết nạp 7 ZIP hoặc tạm khóa các gói thiếu tệp. Chỉ nạp qua admin được phép, đọc lại SHA-256 và kích thước từng tệp. Nghiệm thu ứng viên hoàn tiền và đối soát trước khi thu đơn mới. Tách nghiệm thu dịch vụ P1/P5 và AI. |
| P0 · Billing, Namtrieu10D, Chốt Cọc, Sách | `VERIFIED_CURRENT` 6/6 GET còn 402 DEPLOYMENT_DISABLED lúc 15h46. Vercel vẫn ghi READY ở ba bản dựng. Shop trùng main, Chốt Cọc deploy `d067fd6` khác main `0292068`, Sách chưa có SHA. SePay ghi 4+1+1 lỗi liên quan cùng một khoản thử PIO. | Chỉ chủ hóa đơn hoặc người được ủy quyền chi cụ thể xử lý khoản tồn. Kiểm lại sau khôi phục. Không phát lại PIO sang Shop/Chốt Cọc. Xác minh chỉ nhận đúng tiền tố dự án, đúng thụ hưởng, chặn sai chữ ký và giao đúng một lần. Sách giữ 11 SKU ẩn, mua riêng 99.000 ₫ chỉ sau khi tách luồng THT với .com và kiểm tra MB, thư cùng SHA tệp. |
| P1 · Gói Việc, Bàn Giao, Chốt Việc | `VERIFIED_CURRENT` mỗi D1 có 1 đơn kit 490.000 ₫ và 1 sự kiện. Gói Việc có một dòng sổ, Bàn Giao có quyền cùng người, dự án, sản phẩm và mode, Chốt Việc kiểm đơn paid khi tải. 3/3 host trả 302 Access. | Đội sản phẩm kiểm trong phiên mua được phép, tải tệp, so hash, xác minh hóa đơn, hoàn và thu hồi quyền. Chưa phân loại thành doanh thu khách ngoài. Không bỏ Access để thử. |
| P1 · Pay, .com, Universe, NLA và các dự án tiếp theo | `VERIFIED_CURRENT` 12/12 SHA đầu PR khớp PR_BASELINE theo git ls-remote. Trong 12 dòng ánh xạ D1 gồm cả dòng kiểm tra, tenant của .net và .com có SePay/payOS, member.vetuonglai.com có payOS. Universe webhook staging là API Key. | Kiểm riêng theo tenant và site. Không suy quyền nhận tiền từ việc có khóa hoặc SHA. AAL đang inactive trong ánh xạ. Chưa chứng minh merchant của NLA/KASAN, lane USD hay quyền nhận tiền của các miền khác. Không dùng thụ hưởng TTP cho KASAN. Xem ROADMAP theo owner và mã D-PAY. |

### Bản sửa và cách tái kiểm

- **Tranhatam.net** `VERIFIED_WORKTREE_ONLY` trên `fac66c9` cùng SHA với dev đã đọc. Áp dụng bản F05 trước và [bản sửa hoàn, cấp quyền](TRANHATAM_NET_REFUND_2026-12-14.patch) sau. Trước sửa 5/5 ca hoàn và 19/19 ca mất chi tiết số tiền thất bại. Sửa kiểm tổng đơn lẫn dòng hàng trong giao dịch D1, chính sách P5, ghi sổ hoặc lùi toàn bộ, quyền tải và thư giao, giữ đơn chờ khi thiếu số tiền. `pnpm check` thoát 0, 379/379 ca, 32 trang, dry-run, Guardian 0 vi phạm, 9 ca hàng việc. Mô hình 79 ca gồm 3 lỗi dự kiến.
- **Liên thông Pay** `VERIFIED_CURRENT` cho bản thử cục bộ. [Chạy lại](verify_net_pay.py) bằng `python3 verify_net_pay.py /path/to/Tranhatam.net /path/to/pay.iai.one` với Node 24 trên PATH và dependencies của hai repo đã cài. Trình chạy trích xuất hai git archive, kiểm hash và chiều ngược từng patch, đóng gói ZIP, chạy [19 ca](net_pay_cases.ts) với mã hai ứng dụng. Cổng ở nền `fb039094` kèm PAY_RECONCILIATION, khác main. Đủ 7 ZIP, 408 mục khớp CRC và hash T2. 19/19 đơn mô phỏng, 35 quyền, 28 lượt tải kit khớp SHA và 1 F3, 33 dòng thư thử, 10 ca ghi hoàn nội bộ. Thử chữ ký sai rồi đúng, gửi trùng, mất chi tiết tiền, khôi phục, cân sổ, khóa quyền. Chưa chứng minh SMTP thật, cung cấp dịch vụ P1/P5, hóa đơn hay hoàn ngân hàng.
- **Chốt Cọc** `VERIFIED_CURRENT` trên git archive của main + [bản vá gộp](CHOTCOC_MAIN_SEPAY_2026-12-14.patch) gồm sửa QR ở `e4690c3` và bản sửa webhook. Chỉ dùng bản này nếu xuất phát từ `029206817124f6e924e5422688f04295034905ec`. Không áp dụng chồng với bản cũ. So byte 8 tệp khớp. 19/19 webhook, 453 phép kiểm gồm 164 mã VietQR trên 41 ngân hàng, 11 kiểm tra P0. Blob và SePay mô phỏng.
- **Chrome** `VERIFIED_CURRENT` trên archive cục bộ. Gói Việc 21/21, Bàn Giao 21/21, Chốt Việc 23/23, không bỏ qua ca nào. [Bản vá Chốt Việc](IAI_CHOT_VIEC_LOCAL_E2E_2026-12-14.patch) chỉ đổi hai tệp test. AUTH-E2E-13 từng nhận văn bản 503 từ proxy Wrangler. Đợi lâu hơn vẫn lỗi. Dùng [Miniflare](https://developers.cloudflare.com/workers/testing/miniflare/get-started/) đi thẳng vào workerd cho pha không có MAILER, giữ D1 và bản dựng. 90/90 phản hồi đúng JSON 503, giữ các kiểm tra tắt thư, tắt Google và logout. Không lặp POST. Dùng Miniflare đi kèm Wrangler 4.92.0.

### Pháp lý, bảo mật và bàn giao

Bốn trang [người bán](https://tranhatam.net/phap-ly/nguoi-ban/), [điều khoản](https://tranhatam.net/phap-ly/dieu-khoan/), [hoàn tiền](https://tranhatam.net/phap-ly/hoan-tien/), [bảo mật](https://tranhatam.net/phap-ly/bao-mat/) trả 200. Người bán là Công ty TNHH Đầu tư Thương mại Thành Tâm Phát, MST 0312788139 theo trang và hồ sơ `content/legal/nguoi-ban.json`. D36 yêu cầu đối chiếu chủ tài khoản, dùng chung với .com và tách sổ. Hoàn do Founder chuyển thủ công. Đối chiếu thông tin công bố chưa thay được phê duyệt pháp lý hoặc sao kê. Tham chiếu bí mật theo tên binding trong JSON. Không chép khóa hay số tài khoản vào repo.

Khi được duyệt triển khai đúng ứng viên, lưu bản đang chạy, thử trước ở môi trường kín, kiểm lại cờ và từng SHA đã nạp. Đơn thử phải khớp SePay, ledger, quyền, hộp thư, tệp, chứng từ và giao dịch hoàn trước khi mở rộng. Nếu lệch thu hoặc quyền, ngừng mở rộng, quay về phiên bản đã duyệt của đúng Worker, giữ nguyên sổ và lịch sử sự kiện. Không khôi phục đè dữ liệu tiền.

## 14/12/2026 · Team Pay · nạp gói và kiểm tra vận hành lúc 16h20 ICT

**HOLD**. [Biên nhận](PAY_OPERATIONS_2026-12-14.json) SHA-256 `a9ba981daab76a0193301d6f98300230c1b23ed5d3abbd0b0488e98bfdeff628` ghi trạng thái trước mọi lượt nạp. Không có giao dịch hay lệnh phát lại.

- `VERIFIED_CURRENT` Nhánh web thật Tranhatam.net là `cb52bce2`, nhánh dev là `fac66c9c`. Git chỉ khác ba báo cáo. Worker `22a1b8fd`, 27 tên migration khớp D1. Chưa có vật thể trong R2 hay metadata trong D1. Đã kiểm CRC và SHA của bảy tệp tại `dist/kits` và `dist/f3`.
- `VERIFIED_WORKTREE_ONLY` [Công cụ nạp gói](verify_net_packages.py) và [9 phép thử mô phỏng](test_net_packages.py). Chạy `PACK_ROOT=/path/to/Tranhatam.net python3 -B test_net_packages.py` và `python3 -B verify_net_packages.py /path/to/Tranhatam.net --offline`. Khi có phiên Access, bỏ `--offline` để chỉ đọc. Chỉ dùng `--upload` cho đúng bảy gói khi đã duyệt, một người vận hành. API không có ghi có điều kiện. Công cụ kiểm trước và ngay sát từng lần ghi, bỏ qua gói đã khớp, dừng khi xung đột hoặc kết quả không rõ, không tự gửi lại POST. Xác nhận tiếp tên vật thể, kích thước, metadata D1 và SHA trong phiên tải. Không thay cơ chế Access để nạp.
- `BLOCKED` Access quản trị áp dụng allow theo email, chưa có Service Auth trong policy của ứng dụng. Dùng [đăng nhập Cloudflare qua CLI](https://developers.cloudflare.com/cloudflare-one/access-controls/authenticate-agents/) do chủ tài khoản xác thực. Tên biến ACCESS_AUD và ACCESS_TEAM_DOMAIN có trong Worker. Không ghi bí mật vào hồ sơ.
- `VERIFIED_CURRENT` Shop, Chốt Cọc và Sách vẫn trả 402 cho cả sáu GET. Dashboard Vercel xác nhận hóa đơn 25/11 còn mở 21,24 USD. SePay ghi 6 lỗi 402 duy nhất cùng giao dịch ngày 11/12, không có lỗi mới trong khoảng 12–14/12 tại lần kiểm. 9/11 webhook có thể gửi. Chưa thanh toán hóa đơn.
- `VERIFIED_CURRENT` SHA tệp Drive KASAN trùng §61.1 trong bản cục bộ OMCODE/audit-records-20261116, tệp báo cáo chưa commit. Tên và MST 0315521422 đã có trong hồ sơ. Theo §66 số trên giấy không phải hotline. API tài khoản SePay của kết nối đang dùng trả về một MBBank đuôi 5586, thiếu trường chủ tài khoản. Chưa xác minh tài khoản nhận VND, PayPal Business hoặc tư cách bán của KASAN bằng dữ liệu đó.

## 14/12/2026 21:37 ICT · Đối chiếu lần cuối trước khi gửi duyệt

**HOLD phát hành mới.** `tranhatam.net` đã hiển thị chín form mua. Không chuyển tiền thêm để thử. Hai lỗi ở bản gốc được tái hiện cục bộ, gồm việc ghi đã trả khi mất số tiền và từ chối tạo đơn P11 mua riêng. Cần kiểm ứng viên ở môi trường kín, xử lý các khoản thử còn treo và duyệt phát hành trước khi mở rộng tiếp thị. Không thay đổi sản phẩm đang chạy, tài khoản nhận, khóa, DNS hoặc sổ tiền trong đợt kiểm này.

- [Dữ liệu nguồn, SePay, D1, R2, HTTP và Chrome](PAY_REVIEW_2026-12-14_2134.json) · SHA-256 `1918d07ecf50a0af0f64917039957e760dfb922045e69a63d41ad8da78a061b6`. Thời điểm đọc riêng theo hệ thống. Bản này còn dùng 38 ca.
- [Biên nhận ứng viên cuối và 40 ca chi tiết](PAY_CANDIDATE_2026-12-14.json) · SHA-256 `61eefcae2e0d12023ea08696e664c039bc036c0cebc4308a68fbaf50b987dc3f`. Thay phần kiểm thử cục bộ 38 ca ở trên. Bổ sung 2 ca P11 mua riêng. Không cộng kết quả giữa nhiều lần chạy.
- `VERIFIED_CURRENT` cho các phép đọc. `VERIFIED_WORKTREE_ONLY` cho bản vá và hồ sơ mới. `NOT_CHECKED` với thanh toán bằng ứng viên trên máy chủ, thu tiền ngoài nhóm thử, hóa đơn, thư đến hộp thật, quyền tải trong phiên khách thật và giao dịch hoàn ngân hàng.

### 1. Xử lý tiền đã nhận trước

| Phạm vi | Bằng chứng đã khớp | Việc tiếp theo và điều kiện đóng |
|---|---|---|
| K-25 · 08/12 | Mã nội bộ Pay khớp biên nhận tại `pay.iai.one` nhánh K-25 `f1add717`, file `docs/reports/receipts/PAYMENT_OPENING_RECEIPT_2026-12-08_fb039094.md`, dòng 155–159. MB vào **hai lần 10.000 ₫** lúc 11:16 và 15:57 ICT, cùng mã PIO trong nội dung. Một intent đã trả, một sự kiện SePay hợp lệ ở Pay ngày đó. Đây là ca trực tiếp phía cổng. | Kế toán và Pay kiểm riêng khoản 11:16 không vào sổ cổng, ghép khoản 15:57 với giao dịch đã ghi. Kiểm chứng từ trước khi quyết định khoản phải hoàn. Không phát lại để ép vào sổ hoặc cấp quyền. |
| F-05 · 11/12 | MB 20:27 ICT vào **10.000 ₫**, cùng mã PIO và số tiền với giao dịch đã thu tại Pay và đơn `test-10k` đã ghi hoàn tại site. Site có đúng một dòng thu và một dòng hoàn cùng `reconciled=0`. Một đơn thử khác đã hết hạn, không có giao dịch khớp. | T1 kiểm lượt 06:30 ICT sau khi bản vá được duyệt triển khai. Chỉ khớp thu khi số tiền và mã đúng, không ghi thêm thu, không mở lại quyền. Ba dòng `check_failed` cũ giữ nguyên. Kế toán đối chiếu tiền ra riêng. |
| Đối chiếu chéo | Tổng ba lượt thử **30.000 ₫**. Trong dữ liệu SePay MBBank 08–14/12, bộ lọc 10.000–30.000 ₫, không có lượt ra đúng 10.000, 20.000 hoặc 30.000 ₫. Hai settlement của .net đều `done`, không có hồ sơ trùng SePay trong tập D1 đã kiểm. | Không suy ra số tiền còn phải trả. Khoản chuyển gộp, tài khoản khác hoặc kênh ngoài SePay cần sao kê. Founder giữ quyền chuyển. Đính kèm tham chiếu chứng từ đã che và trạng thái sổ sau xử lý. |

Sáu lần gửi 402 trong nhật ký lỗi SePay 01–14/12 cùng một giao dịch F-05. Namtrieu10D bốn lần, hai webhook Chốt Cọc mỗi nơi một lần. Cổng chính đã xử lý tiền. **Không bấm gửi lại vào các site khác.** Kiểm riêng rule lọc mã sau khi dịch vụ phục hồi. 9/11 webhook có thể gửi theo trường `deliverable`.

### 2. Tranhatam.net · ứng viên ưu tiên

`VERIFIED_CURRENT` cho GitHub dev `fac66c9cc8cc1c7f552ac6841da62ba37618e22b`, nhánh phát hành `cb52bce2081c3a918f7ac5a132cd18a41b66dd89`. Bản đọc Cloudflare và /api/health trùng Worker `22a1b8fd-72d2-442d-a5ba-1f3d315cf676`. Liên hệ SHA với Worker dựa thêm vào hồ sơ 13/12 của site, API Worker không trả chứng thực SHA. Cổng [Pay](https://pay.iai.one/health) trả production `fb039094e4f1b809d0e88f9aecaa8e96d552d4f3` trên Worker `d757094b-d792-48e9-af47-dfabda42d037`. Bản main Pay khác nguồn này.

**Cập nhật thay trạng thái kho trống lúc 16h.** Worker gắn đúng `tranhatam-net-files`. Hai lần đọc trực tiếp R2 khớp SHA-256, kích thước và CRC của F3, K1–K5, P11, tổng 7 ZIP và 408 mục. Không nạp chồng. D1 chưa có `f3.package` hoặc `kit.*.package`. Tải file dùng R2, hai kiểu kho đều qua kiểm thử. T2 ghi nhận nguồn nạp và phục hồi metadata theo đường quản trị được duyệt. Không dùng ZIP cũ của checkout `a828ad7` vì F3 không khớp.

Chrome 390 px kiểm 9/9 nút tạo đơn, hai đồng ý bắt buộc, ba liên kết pháp lý mỗi form. Trang sản phẩm dẫn tới 8 nhóm, P1 dùng /x-ray/pro/. Bốn trang pháp lý trả 200. [Người bán](https://tranhatam.net/phap-ly/nguoi-ban/) có MST 0312788139, hồ sơ K-25 ghi Công ty TNHH Đầu tư Thương mại Thành Tâm Phát, MB đuôi 5586. Không dùng hồ sơ này cho KASAN. Chỉ kiểm GET, chặn POST và bên thứ ba. Chưa xác thực Turnstile hoặc nghiệm thu pháp lý. Khóa vận hành tham chiếu `PAY_IAI_ONE_API_KEY` tại Worker site và cấu hình SePay thuộc tenant `tranhatam` trên Pay. Không sao chép giá trị.

| Thứ tự xét duyệt | Phạm vi bản vá | Kết quả |
|---|---|---|
| 1 · [T1](TRANHATAM_NET_T1_REVIEW_2026-12-14.patch) | Tra đúng mã PIO, chỉ ghi tiền khi có số nguyên đồng khớp, xử lý hoàn và sổ trong giao dịch nguyên tử. | Typecheck, 377/377 khi chạy riêng. |
| 2 · [T2](TRANHATAM_NET_T2_REVIEW_2026-12-14.patch) | Chỉ giao và cho tải khi đơn đang paid, quyền đúng SKU còn hiệu lực. Khóa phần đã hoàn. | Typecheck, 364/364 khi chạy riêng. Ghép T1 + T2 đạt 379/379. |
| 3 · [T1 contract P11](TRANHATAM_NET_P11_CONTRACT_2026-12-14.patch) | Hồ sơ `content/products/p11/ho-so-8-diem.md:15` và form `apps/web/src/pages/kits/solo-legal.astro:71–72` cho mua riêng. Schema và bộ phân nhóm cũ cùng thiếu P11. Dùng giá máy chủ 990.000 ₫, giữ công tắc và quy tắc mua kèm. | T1 + T2 chưa có sửa này trả 400 ở 2/40 ca. Đủ ba bản vá đạt 382/382 trên 71 tệp, build 32 trang, Wrangler dry-run, Guardian 36 tệp không vi phạm, 9 kiểm tra hàng việc. |

**Mã kiểm của bộ 12 tệp** `5f4643755c984a8825a3dfd25e8b7367c8c81dd994525d1988a4994747a1690c`. Mỗi patch là một phần duyệt riêng, P11 gắn nhãn `contract`. Không áp dụng chồng với cặp F05 + REFUND cũ. Áp dụng thử trên bản trích sạch của dev, so 12 tệp, gỡ theo thứ tự ngược và kiểm đúng nguồn ban đầu. Chưa thử rollback Worker. Chưa có commit, push, PR hay phê duyệt triển khai mới.

Chạy lại bằng Node 24.22.1 và dependencies của hai checkout đã cài. `NET` và `PAY` là hai thư mục đã xác định trong `repo_status_before_receipt`. Lệnh baseline chủ đích trả 1, dừng tại hai loại lỗi đã nêu. Lệnh review phải trả 0.

```sh
python3 -B verify_net_pay.py "$NET" "$PAY" --baseline
python3 -B verify_net_pay.py "$NET" "$PAY" --review
PACK_ROOT="$BUILT_NET" python3 -B -m unittest test_net_packages.py
python3 -B verify_net_packages.py "$BUILT_NET" --r2-readback
```

`BUILT_NET` cần 7 tệp dựng lại bằng hai script kit-pack.ts và f3-pack.ts. Lệnh cuối chỉ đọc R2 qua Wrangler đã xác thực. 12/12 phép thử bộ kiểm kho đạt. Mã thử [liên thông](net_pay_cases.ts) chạy với SQLite, mô phỏng SePay và hàng đợi thư. Bản gốc 38 ca chuyển paid khi API chi tiết trả 503, 2 ca P11 trả 400. **40/40 ca trên bản sửa**, gồm 20 kiểu đơn với hai trạng thái kho, 58 lượt tải kit khớp hash, 2 lượt tải F3, 72 quyền, 70 dòng hàng đợi thư, 22 ca ghi hoàn nội bộ. Mỗi ca phân biệt chữ ký sai, gửi lại cùng sự kiện và lần chuyển thứ hai cùng mã, kiểm sổ chỉ thu một lần và một hồ sơ cần xem xét. Số lượng mô phỏng không cộng vào doanh số.

### 3. Thứ tự nghiệm thu và mở bán

1. **Tranhatam.net · T1, T2, Pay, Kế toán** xử lý lệch thử trước. Đề xuất K1 Offer 790.000 ₫ cho lượt riêng đầu tiên vì có tệp xác định và đã thử thu hồi toàn phần. Chỉ thử sau duyệt đúng candidate và đơn. Kiểm tải từ phiên khách, hash, thư thật, hóa đơn, chứng từ hoàn, khóa quyền và đối soát. P1/P5 phải kiểm thêm giao dịch vụ thật. Không quảng bá từ cờ bán.
2. **Gói Việc → Bàn Giao → Chốt Việc**. Mỗi DB có đúng một đơn paid 490.000 ₫ với một sự kiện khớp. SePay 18/11 khớp chính xác mã và số tiền cả ba. Gói Việc có mốc giao và một dòng sổ. Bàn Giao có khóa ngoại `entitlements.id → orders.id`, trùng người, sản phẩm, dự án, mode và còn hiệu lực. Điều này cập nhật nhận định trước về quan hệ khóa. Chốt Việc kiểm paid theo người và kit ở `app/api/downloads/kit/route.ts:6`. Ba trang đều trả 302 sang Access. Đội sản phẩm kiểm tải bằng phiên được phép, dấu vết hóa đơn, hoàn và phạm vi truy cập. Không tính là khách ngoài khi chưa xác minh nguồn.
3. **Shop → Chốt Cọc → Sách**. 21:32 ICT, cả trang chính và /api/webhooks/sepay trên ba tên miền đều trả HTTP 402 và header `DEPLOYMENT_DISABLED`. Chủ tài khoản xử lý [Vercel](https://vercel.com/tranhatam-6714s-projects/~/settings/invoices). Sau phục hồi, kiểm lại domain, webhook và tách mã THT của Sách với .com. Giữ 11 SKU theo đợt cho tới khi thử kín Đọc thành việc 99.000 ₫ thành công.
4. **Universe 5.1.1**. Dev giao bản vá Pages `dc336b19…`, QA độc lập kiểm lại 6/6, Team Pay kiểm 13 checksum. Đổi trạng thái 5 lỗi Pages ở ứng viên cục bộ. Chưa thay staging. SePay webhook hiển thị API Key. Vẫn cần Google thật, phê duyệt điều khoản, xác định người mua thử và mở pilot riêng trên bản được duyệt. Không hạ phiên bản hoặc bật chỉ bằng một khóa.
5. **Phần còn lại**. [Danh mục tiếp nhận](PORTFOLIO_PAYMENT_TRIAGE_2026-12-03.tsv) giữ nguyên phạm vi lịch sử. Cổng trả 12 site, gồm pay và probe. Hai tên miền tranhatam chung tenant có SePay và payOS active, member.vetuonglai.com có payOS active. Trạng thái tenant không chứng minh checkout site. nguyenlananh.com chờ xác minh payOS và pháp nhân KASAN. AI Accounting Loop đang inactive. Trạm Sài Gòn, Máy Tính AI, Muôn Nơi, Đường Sao Tỏa Sáng và Làm Việc Muôn Nơi chưa thấy dòng provider trong truy vấn tenant. lamviecmuonnoi.com còn trả NXDOMAIN trên DNS công khai lúc kiểm. Không tự gán tài khoản nhận, không bật USD, PayPal, Stripe hay suy ra GO cho dự án chưa kiểm. Các đầu việc P0 còn lại giữ owner theo [roadmap](ROADMAP.md).

## 14/12/2026 22:01 ICT · Gói kiểm duyệt T1, T2 và P11

**Kết luận kỹ thuật cục bộ.** Cả ba thay đổi đã qua kiểm tra riêng và khi kết hợp. **HOLD đưa lên GitHub và phát hành.** Bộ xét duyệt tự động chặn thao tác commit vì yêu cầu thay đổi lịch sử Git cần chỉ định rõ. Chưa có commit nhánh mới, push, PR, merge hay triển khai của lượt này. Không ghi tiền, không gửi lại giao dịch. Ba worktree tách biệt cùng bắt đầu từ dev `fac66c9cc8cc1c7f552ac6841da62ba37618e22b`. Mã của ba bản vá đang ở vùng chờ Git, không thay đổi nhánh dev.

[Bộ bàn giao có thể chạy lại](TEAM_PAY_REVIEW_2026-12-14.zip) · SHA-256 `58b90897841a0c39c2a25abde9bdfb245a48511541943962fea3d6c39b37dad6`. [Biên nhận ba nhánh](TEAM_PAY_REVIEW_2026-12-14.json) · SHA-256 `a03d3707217ebda134e6bdd3024640bd55ae3b075d5687b47e6f5ebc18686b7c`. Gói riêng tư gồm 21 mục. Sau giải nén, `shasum -a 256 -c SHA256SUMS` đạt 20/20, mục còn lại là chính danh sách băm. Chạy lại từ thư mục giải nén, `python3 -B verify_net_pay.py "$NET" "$PAY" --review` đạt 40/40 ca mô phỏng, `PACK_ROOT="$BUILT_NET" python3 -B -m unittest test_net_packages.py` đạt 12/12 ca. Hai lệnh đều thoát 0. Hash log lần lượt `81929134c42841086ad6e7672027de504dd519ad550bbc02f632ff64553f31d0` và `c32760875e84ee49309b5af59d5c34959bb9bc908ed72c5b4e1de71f73b7eb8b`.

| Nhánh cục bộ | Kết quả pnpm check trên bản trích sạch khớp tệp | Phạm vi |
|---|---|---|
| codex/t1-f05-reconcile-refund-20261214 | 377/377 | Hỏi đúng mã, chỉ ghi thu khi đủ số tiền, đối soát và hoàn |
| codex/t2-kit-refund-access-20261214 | 364/364 | Kiểm quyền tải và giao lại sau hoàn |
| codex/t1-p11-standalone-20261214 | 365/365 | Mua riêng P11, giữ quy tắc mua kèm và giá máy chủ |
| Cả ba | 382/382 | Cùng mã kiểm 12 tệp cho cả sáu thứ tự áp dụng trên bản trích |

Cả bốn lượt đều thoát 0, dựng 32 trang, đóng gói dry-run, kiểm Guardian và 9 ca hàng việc. Gitleaks trên từng diff staged và từng tệp bàn giao trước khi đóng ZIP trả 0. Chưa có kiểm tra Workers Builds của ba nhánh mới. PR [#136](https://github.com/tranhatam-collab/Tranhatam.net/pull/136) chỉ đề xuất thẻ việc. Đối chiếu T1-20 khi duyệt bản sửa đối soát. Riêng đơn nội bộ có thể ghi kết quả khớp ở bảng đối soát nhưng vẫn giữ cờ dòng thu chưa đối soát để không cộng vào doanh thu công khai. Việc xác định thời hạn theo lúc khách yêu cầu hoàn (T1-21) và cảnh báo thiếu kit kèm giao diện nạp (T2-26) không có trong bộ này.

Lượt GET công khai 22:00 ICT vẫn ghi nhận bản site `22a1b8fd`, Pay `fb039094` và form P11. Cả ba đích webhook Shop, Chốt Cọc, Sách trả 402. Chưa có phép thử đặt hàng qua production, thu hoặc hoàn mới.


## 15/12/2026 07:43 ICT · Phụ lục reviewer độc lập T1/T2/P11

**Verdict: candidate local kết hợp đạt; production và mở bán HOLD.** Reviewer khác người viết đã đọc patch, khóa base `fac66c9`, đối chiếu ba worktree staged với ba patch trong ZIP: từng patch áp sạch, 13/13 file staged khớp byte; 12/12 file kết hợp khớp manifest `5f464375…`, ZIP 20/20 checksum. Chênh hash raw `git diff` T1/P11 chỉ do thứ tự/ngữ cảnh hunk, không phải drift file.

Từ ZIP giải nén riêng, đối chứng base cũ **40/40 đỏ** (38 ca ghi `paid` khi tra số tiền 503, 2 ca P11 bị 400); bản ba patch với Node 24 **40/40 đạt**. Trên archive sạch, `pnpm install --offline --frozen-lockfile` và `pnpm check` thoát 0: **382/382**, 71 tệp test, 32 trang, Worker dry-run, Guardian 36/0 và 9 ca hàng việc. Log reviewer ở repo Tranhatam.net: `plan/ops/reports/2026-12-15/TEAM_PAY_INDEPENDENT_CHECK.log`, SHA-256 `2d93891786a9f5bb7887d350d34eecebcd1d6095ebb227298bf19769f325d692`. Báo cáo độc lập: `plan/ops/reports/2026-12-15/TEAM_PAY_INDEPENDENT_REVIEW.md` trong worktree `/Users/tranhatam/Documents/Devnewproject/_worktrees/tranhatam-net-audit-t2`. Đây là file local chưa commit, không phải link GitHub.

**Giới hạn:** reviewer không tái chạy riêng 377/377, 364/364, 365/365 hoặc kiểm kho 12/12; ZIP chỉ kèm trích đoạn log của các lượt đó. 40 ca là tích hợp mô phỏng SQLite/SePay/HMAC/R2/email, chưa phải giao dịch provider thật. Ba nhánh mới chưa có ref remote hoặc Workers Builds. GET 15/12 cho thấy Tranhatam.net và Pay health 200, ba webhook Shop/Chốt Cọc/Sách vẫn 402. Hai PR T1 và P11 cùng sửa `orders.ts`; sau mỗi lần tích hợp phải khóa lại base và chạy gate trên SHA cuối. Ba nhánh `codex/...` cần gắn đúng thẻ/owner của hàng đợi repo trước khi giao writer/PR để tránh trùng việc. Team T1/T2/Pay, QA, Ops và Finance còn phải nộp flow staging/provider, sổ, quyền, inbox, hoàn ngân hàng và đối soát trên cùng candidate. Reviewer này không cấp quyền commit, push, PR, merge, deploy hay tiền thật.


## 15/12/2026 07:54 ICT · Tranhatam.net · Ba PR nháp vào dev

**Đã thực hiện đúng phần Founder duyệt ngày 15/12 gồm commit, push và mở ba PR nháp. Mở bán vẫn HOLD.** Cập nhật riêng trạng thái Git và Workers Builds của phụ lục 07:43. Không thay đổi kết luận của reviewer về thanh toán thật.

| PR vào dev | Phạm vi | SHA | Vitest cục bộ | Workers Builds và ID Cloudflare |
|---|---|---|---:|---|
| [#137](https://github.com/tranhatam-collab/Tranhatam.net/pull/137) | T1 · đối soát và hoàn tiền | `dbed3220771f` | 377/377 | [success](https://github.com/tranhatam-collab/Tranhatam.net/runs/152161356521) · `b0432737-2409-44b0-b0a1-1a936f5e5fca` |
| [#138](https://github.com/tranhatam-collab/Tranhatam.net/pull/138) | T2 · quyền tải sau hoàn | `4e1aa078d688` | 364/364 | [success](https://github.com/tranhatam-collab/Tranhatam.net/runs/152161415409) · `d4c224f6-4d7e-4b4b-8eb3-9e9063e61232` |
| [#139](https://github.com/tranhatam-collab/Tranhatam.net/pull/139) | T1 · P11 mua riêng, nhãn `contract` | `cbd4c727a635` | 365/365 | [success](https://github.com/tranhatam-collab/Tranhatam.net/runs/152161265658) · `9169c2ab-e722-4568-aeb1-58bb3e1542db` |

**VERIFIED_CURRENT.** Mỗi PR có một commit, đúng danh sách tệp và biên nhận của bản vá. SHA trùng giữa worktree sạch, nhánh GitHub, PR, check run và Cloudflare. Cả ba PR đều mở ở dạng nháp. Mỗi build chạy `pnpm check`, bước triển khai không thực hiện thay đổi. Nhánh `dev` vẫn ở `fac66c9cc8cc1c7f552ac6841da62ba37618e22b`. Nhánh web thật `claude/sync-website-repo-OPLV5` vẫn ở `cb52bce2081c3a918f7ac5a132cd18a41b66dd89` tại lần đọc GitHub 07:51:26 ICT. Chưa gộp, chưa phát hành.

**Kiểm lại trên bản trích từ commit.** Hai thứ tự ghép T1 → T2 → P11 và P11 → T1 → T2 bằng `git merge-tree` cho cùng cây Git `e2af3b5c883d31c29409d93dce355a89802b3fd3`, gồm 12 tệp khớp manifest và 3 biên nhận. Cây này chỉ dùng để kiểm trên máy. Bốn lần `pnpm check` đều thoát 0 bằng Node 24.22.1, mỗi lần dựng 32 trang, kiểm Worker dry-run, Guardian và 9 ca hàng việc. Bản ghép đạt 382/382 ca Vitest. Dùng cây ghép thay cho việc áp lại patch trong bộ kiểm Team Pay với gateway `fb039094e4f1b809d0e88f9aecaa8e96d552d4f3`, đạt 40/40 ca mô phỏng. Đã đối chiếu 7 ZIP và chạy 12/12 ca kiểm kho giả lập. Không cộng dồn các bộ.

[Biên nhận GitHub, Cloudflare và kiểm thử](TEAM_PAY_PR_137_139_2026-12-15.json) · SHA-256 `36a94728cb7feb78aa5f742994fb84380ecaa54133bfcd93a3b3bf4fe3807761`. [Gói 6 log đầy đủ và biên nhận](TEAM_PAY_PR_137_139_2026-12-15.zip) · SHA-256 `e801cd7aa989db438ac2b14c01af41f94e131a72d0250e6a09d1789318126805`. Đã đọc lại ZIP, kiểm 7/7 mã SHA-256 trong `SHA256SUMS`. Hai tệp được lưu cục bộ trong hồ sơ Team Pay.

**Bàn giao tiếp.** T1 và T2 giữ quyền duyệt mã theo hàng việc của repo. Khi được phép gộp, chạy lại `pnpm check` và tích hợp trên từng nền mới vì #137 và #139 cùng sửa `orders.ts`. Trên SHA cuối, Pay và QA đối chiếu đơn, callback, sổ, quyền tải và thư trong hộp nhận. Kế toán đối chiếu hóa đơn, chứng từ hoàn ngân hàng và quyền sau hoàn. Các bước staging và provider thật trên ba SHA này là NOT_CHECKED.
