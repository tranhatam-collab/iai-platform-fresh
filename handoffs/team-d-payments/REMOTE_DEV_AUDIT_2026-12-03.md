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
