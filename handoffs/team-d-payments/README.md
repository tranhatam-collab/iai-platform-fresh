# Bàn giao Team D — Thanh toán

Ngày bàn giao: **2026-12-03 (ICT)**. Trạng thái: **`HANDOFF_FOR_DEV`**.

[Audit dev từ xa ngày 2026-12-03](REMOTE_DEV_AUDIT_2026-12-03.md) ghi trạng thái merge hiện tại, các conflict cần xử lý và phần source đã đối chiếu.

**Kế hoạch giữ `PRODUCTION_PAYMENT=HOLD` và `REAL_MONEY_E2E=NOT_CHECKED`.** Đội nhận có thể bắt đầu tiếp nhận source, sửa lỗi và chuẩn bị staging cô lập. Team 1 giữ quyền quyết định gate. Founder duyệt phát hành và pilot tiền thật theo đúng pháp nhân, rail và candidate.

## Bắt đầu ở đây

1. Đọc [kế hoạch triển khai](ROADMAP.md) để nhận việc theo ID và repo. Đọc [ma trận nguồn](PR_BASELINE.tsv) để lấy đúng PR, head branch và SHA.
2. Chỉ định một Builder theo repo, một người phụ trách Pay Gateway và một người gom evidence của Team D. Dùng checkout sạch từ PR đã xác minh. Cập nhật PR hiện hữu theo luồng bình thường và giữ lịch sử review.
3. Chạy những việc P0 trước. Team Mail và Finance/Ops xác nhận mailbox, merchant và môi trường song song. Đối với `tranhatam.com`, ưu tiên chốt các hồ sơ activation của Team D trước khi xin mở các site còn lại.
4. Dùng [checklist nghiệm thu và release](EVIDENCE_AND_RELEASE.md) để nộp receipt. Independent QA đối chiếu cùng SHA, deployment ID và transaction chain. Team 1 ghi quyết định cho từng site/rail.

## Phân công

| Chủ trì | Việc phải giao |
|---|---|
| Team D | Intake, phân công P0/P1, site activation packet, nghiệm thu checkout/callback/ledger/quyền/email/refund và cập nhật trạng thái theo evidence |
| Team Pay | Gateway, tenant/site authorization, provider account, routing, idempotency, signing, readback, retry và reconciliation |
| Team dev từng site | Entry point checkout, callback, schema, fulfillment/reversal, queue/outbox, CI và giao receipt của đúng candidate |
| Team Mail / DNS | Sender/workspace allowlist, DNS, alias và inbound routing, mail provider readback, inbox proof, trạng thái gửi không xác định |
| Finance/Ops, Legal và Security | Xác minh merchant, tài khoản thụ hưởng và hồ sơ, ký duyệt phạm vi được thu tiền, secret binding, phục hồi dữ liệu, đối soát và xử lý sự cố |
| Independent QA / Team 1 / Founder | QA tái lập proof. Team 1 đánh giá gate. Founder ký mở pilot và release khi đủ điều kiện |

## Trạng thái nguồn khi bàn giao

- Repo điều phối là `tranhatam-collab/iai-platform-fresh`. Hồ sơ tạo từ `origin/main` SHA `930c7af5c1ee4d00e717f1502697e403f6e6aa66`. Worker gateway có candidate PR trong repo riêng `tranhatam-collab/pay.iai.one`. Đội Pay phải khóa repo phát hành, Worker name, route và Cloudflare account trước khi đề xuất deploy.
- GitHub readback ngày 2026-12-03: 12/12 PR đang `OPEN`, 0/12 có `APPROVED` trong `latestReviews`, có check được `SKIPPED`. Ma trận lưu PR HEAD đã đọc. Required checks, branch protection, production artifact và chứng từ giao dịch cần được xác minh riêng.
- Audit 2026-09-07/08 đã xác nhận ở source ba bản sửa: callback Nhà Chung dùng Worker API, Omdalat `0029` giữ legacy order, và Computer-AI ghi receipt cùng transaction với fulfillment/reversal và outbox. Vẫn còn các mục phục hồi và kiểm thử liên repo trong kế hoạch.
- MaytinhAI PR #1 hiện ở `c22b7a757606264dc2342f8e3fa5a5e36f62d0f9`. Job `marketing-payment` và CodeRabbit báo `SUCCESS`. Việc cutover D1 và đối soát order KV cũ vẫn mở.
- Trạm Sài Gòn PR #1 vẫn ở `b91a2dd2c029e6f7d10c1dae583633825018aa86`. Lượt trước có báo cáo 8/8 tests cục bộ cho prototype schema/module và bước nối handler bị chặn ở auto-review. Prototype ở `/private/tmp` hiện không tìm thấy, cần dựng lại từ PR hiện hữu và tái nghiệm thu. Bản đề xuất refund/outbox của Computer-AI cũng chưa xuất hiện trên PR #7 ở snapshot này.
- Intake board gốc được checker tham chiếu nằm dưới `docs/`. Bản clone không có file tracked và bản đối chiếu local được đánh dấu `dataless`. Danh mục intake trong kế hoạch lấy từ checker tại baseline. Team D cần khôi phục bản board và chứng từ có thẩm quyền từ kho nội bộ trước khi chọn trạng thái live.
- Rerun đọc-only ở clone ngày bàn giao: intake checker thoát `1` vì `ENOENT` khi đọc board. Trạm Sài Gòn `EXT-PAY-04` trả `BLOCKED_REAL_EVIDENCE_MISSING`, `EXT-MAIL-01` trả `ready: FAIL`, cùng exit `1`. Kết quả giới hạn ở các input trong clone này. Đội nhận phải mount bộ evidence thật và chạy lại.

Tham chiếu lịch sử dùng để phân việc: `PAY_ECOSYSTEM_FIX_CLOSEOUT_2026-09-07.md`, `PAY_ECOSYSTEM_FIX_RECEIPTS_2026-09-07.json` và phán quyết độc lập ngày 2026-09-08. Các SHA hiện tại và tình trạng review được lấy lại từ GitHub ngày bàn giao. Các probe lịch sử chỉ được dùng làm điểm cần kiểm lại ở runtime.
