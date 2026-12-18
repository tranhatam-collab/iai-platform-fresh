# Audit dev từ xa — Team D thanh toán

Ngày kiểm tra `2026-12-03`, múi giờ ICT. Đây là receipt đối chiếu nhánh đã push, PR và source trên GitHub cho đội nhận.

## Verdict

**Bàn giao `PASS`. Dev `REQUEST_CHANGES`. Production payment `HOLD`.** Staging E2E toàn chuỗi và tiền thật `NOT_CHECKED`.

- Clone sạch nhánh `handoff/team-d-payments-2026-12-03` từ GitHub tại `f84f692fb075cecfa336884c2c484dc1687f019c`. API compare với `main` trả `ahead_by=1`, `behind_by=0`, đúng 4 tài liệu trong commit bàn giao. `git fsck --full --no-reflogs` và `git show --format= --check HEAD` cùng exit `0`.
- Tất cả **12/12** PR vẫn mở. SHA trong manifest khớp cả PR HEAD và Git ref của nhánh nguồn. **0/12** PR có `APPROVED` trong `latestReviews`.
- GitHub hiển thị **39 `SUCCESS`, 2 `SKIPPED`** trong status rollup gồm CI, Pages, preview và bot. Trong nhóm job GitHub Actions có URL, **23 `SUCCESS`, 1 `SKIPPED`**. Audit đọc kết quả sẵn có, chưa có lượt rerun toàn bộ cho base hiện tại.
- Endpoint rules theo branch trả active rules cho 5 repo, 7 repo trả rỗng. Phạm vi required checks và legacy branch protection chưa được xác minh đầy đủ. Không dùng số check xanh để ký duyệt merge hoặc phát hành.

## Trạng thái PR trên GitHub

| GitHub | PR | Việc của đội nhận |
|---|---|---|
| `DIRTY`, API `mergeable=false` | [NguyenAI #15](https://github.com/tranhatam-collab/nguyenai.net/pull/15), [Nguyễn Lan Anh #13](https://github.com/tranhatam-collab/nguyenlananh.com/pull/13), [Trần Hà Tâm #9](https://github.com/tranhatam-collab/WEB-TRANHATAM.COM/pull/9), [DSTS #2](https://github.com/tranhatam-collab/duongsaotoasang-web/pull/2) | Giải quyết conflict trên base đã duyệt, giữ lịch sử review, rồi chạy lại CI cho SHA kết quả. NguyenAI #15 dùng nhánh RC provenance làm base, cần chốt thứ tự stack trước khi đồng bộ. |
| `BLOCKED / REVIEW_REQUIRED` | [Trạm Sài Gòn #1](https://github.com/tranhatam-collab/tramsaigon.com/pull/1), [Omdalat #29](https://github.com/tranhatam-collab/omdalat.com/pull/29) | Đóng các finding bên dưới và nộp review độc lập trên SHA mới. |
| `CLEAN` | [Gateway #1](https://github.com/tranhatam-collab/pay.iai.one/pull/1), [Nhà Chung #1](https://github.com/tranhatam-collab/nhachung-worker/pull/1), [MaytinhAI #1](https://github.com/tranhatam-collab/maytinh-os/pull/1), [Computer-AI #7](https://github.com/tranhatam-collab/Computer-AI/pull/7), [Về Tương Lai #1](https://github.com/tranhatam-collab/vetuonglai/pull/1), [AI.OMDALA #4](https://github.com/tranhatam-collab/AI.OMDALA.COM/pull/4) | Merge state đang sạch về xung đột. Giữ các gate về source, test, approval và rollout tại roadmap. |

Hai check skip quan sát được là DSTS `deploy` và Computer-AI `Supabase Preview`.

## Đối chiếu source tại SHA trên remote

| Priority | Finding hoặc hạng mục đã có | Hành động |
|---|---|---|
| P0 `D-PAY-01` | Trạm Sài Gòn còn gọi `markOrderPaid` từ webhook. Update `paid` đứng trước insert transaction và đường này chưa đối chiếu amount/currency với order trước khi đổi trạng thái. [Webhook](https://github.com/tranhatam-collab/tramsaigon.com/blob/b91a2dd2c029e6f7d10c1dae583633825018aa86/src/worker.js#L1431) · [Settlement](https://github.com/tranhatam-collab/tramsaigon.com/blob/b91a2dd2c029e6f7d10c1dae583633825018aa86/src/worker.js#L1222) | Khóa callback tuple và receipt cùng transaction hoặc có cơ chế phục hồi xác định với fulfillment. Kiểm qua Worker route trên D1 cô lập. |
| P0 `D-PAY-02` | Hai đường Stripe và PayOS của NguyenAI vẫn trả `processed: true` sau khi catch lỗi entitlement. [Stripe](https://github.com/tranhatam-collab/nguyenai.net/blob/d20d7c34f870b3eefe01a783cfa4ac7fe54430c6/apps/api/src/index.ts#L2256) · [PayOS](https://github.com/tranhatam-collab/nguyenai.net/blob/d20d7c34f870b3eefe01a783cfa4ac7fe54430c6/apps/api/src/index.ts#L2390) | Lưu effect có thể retry và chỉ đánh dấu processed sau khi đã xác nhận quyền. |
| P0 `D-PAY-03` / P1 `D-PAY-06` | Computer-AI đã claim receipt trong PostgreSQL nhưng vẫn khóa theo invoice trước khi kiểm những invoice khác cấp cùng quyền. Receipt email vẫn được gọi inline từ callback. [Refund](https://github.com/tranhatam-collab/Computer-AI/blob/963be5f4ea84904e50e8fb936196bce634fbde77/packages/database/src/models/users.ts#L291) · [Callback](https://github.com/tranhatam-collab/Computer-AI/blob/963be5f4ea84904e50e8fb936196bce634fbde77/apps/api/src/index.ts#L882) | Serialize theo quyền được cấp, kiểm thử refund đồng thời và hoàn thiện drainer phục hồi. |
| P0 `D-PAY-04` | MaytinhAI remote đã có reservation D1 và batch webhook. Route hiện chỉ cập nhật order khi `status='ready'`, nên cần test hành vi khi nhận lifecycle event muộn hoặc lệch thứ tự. [Reservation](https://github.com/tranhatam-collab/maytinh-os/blob/c22b7a757606264dc2342f8e3fa5a5e36f62d0f9/apps/marketing/functions/api/checkout/create.ts#L110) · [D1 webhook](https://github.com/tranhatam-collab/maytinh-os/blob/c22b7a757606264dc2342f8e3fa5a5e36f62d0f9/apps/marketing/functions/api/checkout/webhook.ts#L142) | Review policy chuyển trạng thái, xử lý phục hồi và đối soát các order KV cũ trước cutover. |
| P0 `D-PAY-05` | Gateway candidate có `/health/ready` và guard tenant/site + site-key cho `/v1/providers`. [Candidate Worker](https://github.com/tranhatam-collab/pay.iai.one/blob/55ebe0aff1bcda7e8cf28682ec0b3fe1eb949979/src/index.ts#L897) | Khóa deployment ID và thu evidence cho phục hồi từng effect. Audit hiện xác minh ở source. |
| P1 `D-PAY-07` | Omdalat còn gọi gửi mail trước khi CAS `receipt_message_id`. [Queue consumer](https://github.com/tranhatam-collab/omdalat.com/blob/59a931594ed708e4f51c861035e747115a71ade8/workers/api/src/lib/queue-consumer.ts#L246) | Claim durable intent trước send, kiểm tra redelivery và provider outcome mơ hồ. |
| P1 `D-PAY-08` | Nguyễn Lan Anh vẫn gọi tạo checkout của provider trước bước lưu local order và idempotency receipt. [Checkout](https://github.com/tranhatam-collab/nguyenlananh.com/blob/d55d38bf026609f1f78087bf5e3a5683607406e1/functions/_lib/payments.js#L2000) | Dùng local reservation và provider readback với cùng order identity. |
| P1 `D-PAY-09` | Trần Hà Tâm vẫn dùng `markQueueEvent` khi chuyển `processing` trong consumer. [Queue consumer](https://github.com/tranhatam-collab/WEB-TRANHATAM.COM/blob/8dbd89fb637eb27dec9e950af7daa5c2cce97759/workers/api/src/queue/consumer.ts#L464) | Kiểm và bổ sung claim có lease/fencing. Gắn unique delivery intent với provider event/purpose/recipient. |

Nguồn các PR còn lại và tiêu chí nghiệm thu nằm trong [roadmap](ROADMAP.md) và [manifest 12 PR](PR_BASELINE.tsv). Đối chiếu source ở trên chỉ bao phủ các đoạn liên quan đến finding được nêu, chưa bao phủ mọi thay đổi trong 12 PR.

## Input đội dev cần nhận

Từ bản clone GitHub, intake checker trả `ENOENT` và `EXT-PAY-04` Trạm Sài Gòn trả `BLOCKED_REAL_EVIDENCE_MISSING`, cả hai exit `1`. Board và bộ evidence này cần được cấp qua kho nội bộ có quyền phù hợp. Kết quả chỉ phản ánh input của clone. Dùng [checklist evidence](EVIDENCE_AND_RELEASE.md) để tái kiểm sau khi nhận bộ hồ sơ.

Thứ tự làm tiếp: chốt base bốn PR xung đột, xử lý các P0 song song theo repo, chạy CI ở SHA mới, lấy review độc lập và staging evidence, rồi gửi Team 1 xét gate. Các PR sản phẩm, deployment và giao dịch chưa thay đổi trong lượt audit này.

## Kiểm duyệt độc lập và lượt triển khai SePay đầu tiên · 03/12/2026 ICT

**Production payment HOLD.** Đã bắt đầu ở Flow, site có chương trình dùng thử và thiếu mục thanh toán trên trang chủ/cài đặt của bản nguồn được kiểm. Bản local bổ sung mục thanh toán và pháp lý. Gateway đã chạy được một giao dịch VND mô phỏng cho một site mới, từ tạo đơn đến ghi sổ. Việc cấp quyền ở chính Flow, hợp đồng người bán và nghiệm thu SePay phía nhà cung cấp vẫn còn mở.

### P0/P1 và phán quyết đối với bàn giao

| Mức | Phạm vi đã kiểm | Kết quả cần xử lý |
|---|---|---|
| P0 · Trạm Sài Gòn | PR #1, `b91a2dd2`, `src/worker.js` tại 1222 và 1431. `VERIFIED_HEAD_ONLY` | Handler còn gọi đường đánh dấu đơn paid trước khi ghi transaction. Đội Trạm + Pay phải chứng minh số tiền, tiền tệ, đơn, merchant và việc cấp quyền khớp trong một settlement bền vững. Bộ proof checkout, D1 và inbox cho 03/12 thiếu ở cả hai lần đọc. |
| P0 · NguyenAI | PR #15, `d20d7c34`, `apps/api/src/index.ts` tại 2256 và 2390. `VERIFIED_HEAD_ONLY` | Đường payOS và Stripe vẫn trả processed sau khi bắt lỗi cấp quyền. Đội NguyenAI cần chứng minh việc cấp bù, replay và refund ở cùng candidate. Stripe được hoãn mở mới. |
| P0 · Computer-AI và MaytinhAI | PR #7 `963be5f4`, `packages/database/src/models/users.ts` tại 291. PR #1 `c22b7a75`, `apps/marketing/functions/api/checkout/webhook.ts` tại 142. `VERIFIED_HEAD_ONLY` | Computer-AI khóa theo invoice trong khi quyền có thể do nhiều invoice cấp. MaytinhAI đổi trạng thái order có điều kiện `ready`. Cần kết quả PostgreSQL cho hai refund đồng thời, D1 cho event đến muộn và biên bản đối chiếu đơn KV cũ. Hậu quả thực tế ở production `NOT_CHECKED`. |
| P0 · Gateway | PR #1 `55ebe0af` và nhánh SePay `ac210953` là hai candidate riêng. Worker production khai tag `fb039094e4f1`. | Team Pay khóa candidate tích hợp rồi chạy lại theo từng merchant. Generic checkout có thể trả hướng dẫn chuyển khoản. Trang QR hosted đang kiểm chỉ xử lý tenant/site Trần Hà Tâm. Flow chưa có signed consumer callback, cấp quyền và refund được nghiệm thu. |
| P1 · Gateway / Finance | Suite local vẫn có một `it.fails` về cách ly dữ liệu giữa các merchant trong chức năng đối soát. Finance/Legal chưa ký trên các candidate. | Team Pay/Security cần đóng lỗi ở đúng SHA. Finance/Legal đối chiếu seller, tài khoản nhận, chứng từ, điều khoản bán và hoàn tiền trong cùng một hồ sơ. Điều khoản website Trần Hà Tâm tại bản công khai ghi tổ chức vận hành. Board lại có luồng thu tiền cá nhân. Cần bằng chứng gắn đúng người bán với sản phẩm cụ thể. |

- `VERIFIED_CURRENT` cho GitHub. Nhánh `handoff/team-d-payments-2026-12-03` ở `5fa0f73f73cf907b2df7338ab4b37f8e4f7274fc`. Cha trực tiếp `f84f692fb075cecfa336884c2c484dc1687f019c` thêm đúng bốn tài liệu. Roadmap có 15 ID duy nhất, năm P0 và mười P1. Manifest có 12 PR. 12 lần `gh pr view` trả SHA trùng manifest, 12 OPEN, 0 APPROVED trong latestReviews, bốn DIRTY, hai BLOCKED và sáu CLEAN. Branch protection và rerun CI `NOT_CHECKED` trong lượt bổ sung. [Commit bàn giao](https://github.com/tranhatam-collab/iai-platform-fresh/commit/f84f692fb075cecfa336884c2c484dc1687f019c) · [Ma trận từng PR](PR_BASELINE.tsv)
- `VERIFIED_CURRENT` cho claim clone thiếu board/evidence. `git fsck --full --no-reflogs` và `git show --format= --check f84f692` đều exit 0 trong clone đã lấy. Sáu checker ở checklist với `--date=2026-12-03 --no-write` đều exit 1 trong clone GitHub. `EXT-PAY-04=BLOCKED_REAL_EVIDENCE_MISSING`, `EXT-MAIL-01 ready: FAIL`, ba ảnh/email activation đều thiếu.
- `VERIFIED_WORKTREE_ONLY` cho bản board đọc lại từ checkout nội bộ `iai-platform-fresh/docs/`. Git bỏ qua board theo `.gitignore`. SHA-256 của board gốc là `9264df03db4004c9ed1d2c53ca2c7868d1b6e1bed260c4879ef59b35fab1ae60`, của form VN là `5147a513b069a52f303723aaa832dec94312ba557064f058a060a4e8c4431253` và của form quốc tế là `9a4ebb266d2e1530c0091f3830260689ecca0e1fa533293a68141be464ea6b9a`. Dùng đúng checker SHA `5fa0f73` với cwd trỏ về checkout nội bộ, intake exit 0, đọc 17/17 dòng, 11 FORM_IN_PROGRESS, 4 FORM_SELECTION_REQUIRED, 2 BLOCKED, verdict Team 1 ngày 03/12 là MISSING. Checker Trần Hà Tâm exit 0 nhờ fallback về evidence **13/05** và gate **12/05**. Bốn checker còn lại vẫn exit 1. Bản đọc được hiện nay cập nhật tình trạng truy xuất, còn mô tả dataless lúc bàn giao là lịch sử.
- `VERIFIED_CURRENT` cho metadata Cloudflare và các GET công khai. Gateway Worker `pay-iai-one`, account `f3f9…a192`, deployment `fac609e5-f5f0-4d53-98ac-3be81a8f9e3d`, version `03f780c3-3c7c-4e92-9085-ccde5270a536` phân bổ 100%, tag `fb039094e4f1`. Giữa commit tương ứng tag và `ac210953`, Git chỉ liệt kê một report thay đổi. Flow Pages `iai-flow-frontend`, account `9311…e3b3`, canonical deployment `0f24751c-72f6-42cc-9921-7b38283ad31d` ghi `ad_hoc`, cùng SHA `fbd3c36e` và `commit_dirty=true`. Chưa chứng minh byte bản live trùng Git. 17 trang chủ trả HTTP 200 sau redirect. Kết quả gồm title, canonical, đường dẫn thanh toán nhìn thấy trong HTML và hash body. [Biên nhận GET](PUBLIC_READBACK_2026-12-03.tsv)

### Hai bản vá local và cách kiểm

| Repo · nhánh local | Baseline đã khóa | Nội dung và bằng chứng |
|---|---|---|
| `tranhatam-collab/flow.iai.one` · `team-d/flow-payments-local-20261203` | `fbd3c36ec88bd2b5aeb8e9b3cb64c9f7da24ccb2`, khớp GitHub main | Trang chủ dẫn tới Cài đặt → Thanh toán. Người dùng xem trạng thái SePay VND, tiếp tục dùng thử và truy cập điều kiện thanh toán, quyền riêng tư, hỗ trợ bằng VI/EN cho phần mới. Điều kiện công bố các thông tin sẽ cần trước khi đặt mua. Các trang pháp lý cũ có nội dung riêng. [Bản vá Flow](FLOW_BILLING_LOCAL.patch) |
| `tranhatam-collab/pay.iai.one` · `team-d/sepay-legal-local-20261203` | `ac21095360a0d4847af6dec5511d96a1fac666c4`, khớp remote `claude/pay-prod-sepay-integration-20261113` | Trang VietQR đúng tenant Trần Hà Tâm hiển thị liên kết điều khoản website, quyền riêng tư, liên hệ về đơn/hoàn tiền trước QR. Cả ba đích công khai đã trả 200 và đúng trang. Bổ sung ca onboarding cho Flow bằng merchant, đơn hàng, giá và khóa hư cấu trong SQLite bộ nhớ. [Bản vá gateway](GATEWAY_SEPAY_LEGAL_LOCAL.patch) |

Checkout ban đầu của cả hai bản vá sạch. Hai bản vá ở hai repo riêng, đã kiểm `git apply --check` trên các bản sạch đúng SHA, đều exit 0. SHA-256 lần lượt là `cdaad18279b8c3580c7dd1fe4982ba430af02d25536599de7f04fc3c863bcc34` và `a72f250173aad5e6338a0fefc7ac6211b2f301377634d8343baf909cc876f38e`. Repo điều phối là `tranhatam-collab/iai-platform-fresh`, checkout tại `_worktrees/iai-platform-fresh-team-d-payments-20261203`. Clone cùng tên `iai.one-platform` có remote khác. Checkout cũ `iai-platform-fresh` có 40 đường dẫn thay đổi và đang ở `00beaa4f`.

| Phép kiểm | Receipt local ngày 03/12 |
|---|---|
| Flow trước/sau | Kiểm liên kết trang chủ trước sửa exit 1. Chromium với mạng bên ngoài bị chặn đã chạy 4/4 tổ hợp 390/1280 px × VI/EN. Từng ca đi từ trang chủ tới mục thanh toán, mở điều kiện thanh toán, quyền riêng tư, hỗ trợ, đổi ngôn ngữ, quan sát 0 request thanh toán. Đây là kiểm tra bản HTML/JS local. |
| Bộ từ điển Flow | `node scripts/check-i18n.js` exit 1 trên cả bản gốc và bản vá, cùng hash log `0faf0e375571a76e297d12909444ba526c702eaab412e69a0ced8c89275e1eab`. Mục mới đã qua kiểm tra trên trình duyệt. Gate từ điển toàn repo còn mở. |
| Gateway trước/sau | Test liên kết pháp lý qua Worker route thất bại đúng kỳ vọng trước sửa. Sau sửa, `node node_modules/vitest/vitest.mjs run` exit 0, 18 tệp, 1.015 ca, 1.014 đạt và một expected failure. Log tổng không tách riêng skipped/TODO. `npm run typecheck`, `check:nhachung-catalog`, `check:tenant-payos-routing` và `git diff --check` đều exit 0. Guard payOS báo 7/7. |
| Thu tiền giả lập cho site mới | Thiếu merchant → 503, số intent SePay bằng 0. Khi thêm merchant riêng vào fixture, checkout trả 201 và mã cho đơn VND. Hai lần gửi cùng thông báo HMAC hợp lệ chỉ tạo một provider event, một bút toán cân bằng gồm hai dòng và 0 callback sang Trần Hà Tâm. Không có request mạng. Chưa nối UI Flow với checkout, chưa kiểm SePay Test Mode, quyền, hóa đơn, inbox, refund hoặc settlement ngân hàng của Flow. |

### Thứ tự xử lý 17 site

Chỉ mở mới SePay cho gói VND và người bán phù hợp. Dùng payOS ở site đã chọn kênh này và kiểm chứng được mapping. PayPal USD và Stripe hoãn mở mới. Bảng là hàng chờ thực hiện do lượt audit đề xuất. Trạng thái của board ở trên là lịch sử theo từng dòng.

| Site | Việc của lượt tiếp theo và người phụ trách |
|---|---|
| flow.iai.one · 106 | **Đã bắt đầu local.** Product chọn sản phẩm và giá VND. Registry nội bộ `pay/payment-tenants.json` ghi merchant dự kiến `VCN_GD_CN_TRUYENTHONG_VN`, trạng thái chờ legal, hồ sơ ngành nghề, ngân hàng và hóa đơn. Finance/Legal xác thực rồi Team Pay mới gắn tenant/site thật, callback và quyền sử dụng. |
| tranhatam.com · 100 | Team Pay/Finance ưu tiên khép merchant cho sách, seller trên đơn, hoàn tiền, checkout → reader → inbox. Trang chủ đã có /store/. Có SePay trong source gateway và source merchant, đã sửa phần pháp lý local trên gateway. |
| nguyenlananh.com · 101 | Cả apex và www trả 200 tại `/api/payments/providers`, `vietqr enabled=true, mode=live`, PayPal và Stripe `enabled=false, mode=setup_required`. Owner xác nhận đúng SePay/merchant và E2E cho một SKU. Handoff ghi pháp nhân doanh nghiệp là Công Ty Cổ Phần Giáo dục Truyền thông Việt Can New. Checkout thật, capture, hoàn và chuyển tiền về tài khoản vẫn chưa kiểm. |
| tramsaigon.com · 112 | Đội Trạm + Pay/Mail đóng D-PAY-01 và EXT-PAY-04 trước pilot. Repo PR có trang membership và đường checkout. Legal kiểm lại phương án Thành Tâm Phát được ghi là tạm thời trong memo. |
| omdalat.com · 104 | Đội Omdalat + Finance xác minh đúng Thái Lâm với SKU và tài khoản. Có route checkout trong source. Khép proof order → callback → inbox và hoàn tiền cho đúng giai đoạn. |
| omdala.com · 102 | Team D + Product xác định SKU, collector VN và merchant rồi kiểm đường mua hiện hữu trên web. |
| app.omdala.com · 103 | Chủ app xác nhận nơi tạo đơn hoặc nơi chỉ đọc quyền sau mua. Chỉ đặt checkout ở nơi chịu trách nhiệm bán. |
| app.omdalat.com · 105 | GET tới trang đăng ký thành viên. Đội Omdalat khóa mô hình thu và bên nhận riêng cho app trước khi tạo entry point. |
| life.iai.one · 107 | Product tách membership miễn phí, quyền private và lane invest. Chỉ đề xuất thu cho sản phẩm có giá và giấy tờ riêng. |
| app.iai.one · 113 | Product + Team B đối chiếu control center trong source với app cộng đồng trên domain. Khóa checkout nào phục vụ đúng app rồi xét quyền thu. |
| noos.iai.one · 114 | Registry mô tả site thương hiệu. Product xác nhận gói bán/đích thu trước khi đặt thanh toán. |
| vc.vetuonglai.com · 108 | Team Về Tương Lai + Finance xác minh dịch vụ bán và pháp nhân theo giao dịch. Memo về operator và board về người nhận ghi các bên khác nhau, cần văn bản đại diện/ủy quyền. |
| life.vetuonglai.com · 110 | Team Về Tương Lai xác định bên bán và vai trò cấp quyền tại LIFE, tách khỏi VC và INVEST. |
| cios.iai.one · 115 | Trang chủ đã dẫn /pricing. Team C + Product xác nhận bán tự phục vụ hay báo giá doanh nghiệp, rồi chốt pháp nhân và loại hóa đơn. |
| lamviec.muonnoi.org · 116 | Team 1/Pay/Product xác minh chu kỳ thu và quy trình ngừng gia hạn. Hợp đồng VND một lần chưa đủ để chuyển thuê bao. |
| aiaccountingloop.com · 111 | Trang chủ có /pricing/, repo ứng viên có billing. Chủ sản phẩm và Legal chốt thị trường, pháp nhân và đối tác. Singapore/Stripe thuộc đợt sau. |
| invest.vetuonglai.com · 109 | Finance/Legal xác nhận tư cách nhà đầu tư, loại giao dịch, thẩm quyền tiếp nhận và các điều kiện riêng. Giữ luồng đầu tư ngoài checkout mua dịch vụ công khai. |

### Phạm vi rộng hơn và điều kiện xét mở

Đã đối chiếu 82 mã ứng viên của `Dev/portfolio-control-plane/state/PORTFOLIO_INTAKE_BACKLOG.jsonl` (SHA-256 `0474109f155a213e54793ced88dff4c68547f25c34422dc1d1b054550a315c1f`). 68 mã khớp checkout, remote và có cây Git HEAD đọc được. 14 mã còn vướng danh tính nguồn. Trong 68 mã, 26 có tên file gợi ý checkout, giá, thanh toán hoặc provider. 42 còn lại cần đọc hành trình sản phẩm để xác định có bán hàng hay chỉ cung cấp nội dung/công cụ. Mỗi mã có baseline, checkout, trạng thái và ví dụ đường dẫn khi tìm được. Có mã cùng sản phẩm hoặc checkout lịch sử, vì vậy chưa có mẫu số cho toàn bộ site thật sự thiếu thanh toán. Dùng bảng này để mở rộng sau 17 site, theo thứ tự sản phẩm có SKU và pháp nhân rõ. [Sổ sàng lọc 82 mã](PORTFOLIO_PAYMENT_TRIAGE_2026-12-03.tsv)

Đối với mỗi site Việt Nam, Legal/Finance cần điền người bán và tư cách đại diện, mã số và địa chỉ liên hệ phù hợp, giá/thuế/phí, giao hàng số và thời hạn cấp quyền, hủy/hoàn/khiếu nại, hóa đơn và xử lý dữ liệu ở merchant, SePay và dịch vụ email. Đối chiếu seller với người nhận đã xác minh và lưu phiên bản điều khoản áp dụng cho đơn. Đây là đầu vào xét duyệt cho từng mô hình bán hàng. Chưa có kết luận tuân thủ cho site nào từ riêng các liên kết website. [Luật Thương mại điện tử](https://vanban.chinhphu.vn/?docid=216503&pageid=27160) · [Nghị định 248/2026/NĐ-CP](https://vanban.chinhphu.vn/?docid=218747&pageid=27160&typegroupid=4) · [Luật Bảo vệ quyền lợi người tiêu dùng](https://vanban.chinhphu.vn/?classid=1&docid=208363&pageid=27160) · [Luật Bảo vệ dữ liệu cá nhân](https://vanban.chinhphu.vn/?docid=214590&pageid=27160&typegroupid=3)

Đối chiếu tài liệu nhà cung cấp ngày 03/12/2026 cho bài toán xác nhận tiền đến và giao quyền một lần. SePay mô tả HMAC trên nội dung gốc cùng timestamp và xử lý giao dịch trùng. Stripe mô tả fulfillment từ webhook, Adyen nêu xử lý event trùng, payOS tách webhook và return URL. Ca local trên gateway chỉ kiểm một phần các hành vi đó. Chưa chạy benchmark giữa nhà cung cấp, chưa đo phí, chất lượng đầu ra toàn site hay tỷ lệ thành công ngoài thực tế. [SePay](https://developer.sepay.vn/vi/sepay-webhooks/xac-thuc) · [Stripe Checkout](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page) · [Adyen](https://docs.adyen.com/development-resources/webhooks/handle-webhook-events) · [payOS](https://payos.vn/docs/)

Điều kiện đổi HOLD cho từng site là receipt gắn cùng merchant, SKU, rail, SHA và deployment: đơn → webhook hợp lệ → sổ cái → cấp quyền → email/inbox → hủy/hoàn và đối soát. Team 1/Founder duyệt theo từng candidate. Provider sandbox thực, backup/restore, rollback, monitoring cho candidate và phê duyệt pháp lý/production thuộc `NOT_CHECKED` hoặc còn thiếu trong lượt này.
