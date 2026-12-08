# Tài liệu Thiết kế Hệ thống - Tuần 1
**Đề tài:** A Serverless Form Backend with Anti-Spam (Phase 1)
**Sinh viên:** Huỳnh Triệu Phú - **MSSV:** 24110046
**Hạ tầng triển khai:** AWS Learner Lab (us-east-1, Account: 8517-2550-6606)

---

## 1. Kiến trúc tổng thể & Luồng xử lý
1. **Frontend (S3 Static Website):** Cung cấp form HTML tĩnh chứa trường bẫy ẩn (website_hp) và timestamp thời điểm tải trang (ormLoadedAt).
2. **API Gateway (REST API):** Tiếp nhận request POST /submit, kiểm tra x-api-key và áp dụng **Usage Plan** (Rate: 5 req/s, Burst: 10 req, Quota: 1.000 req/ngày) để chặn flood ở lớp ngoài cùng.
3. **Lambda submit & Module spam-filter:**
   - **Lớp 1 - Honeypot:** Kiểm tra trường website_hp != "" $\rightarrow$ Chặn ngay (eason: honeypot).
   - **Lớp 2 - Time-trap:** Kiểm tra submitTime - formLoadedAt < 3s $\rightarrow$ Chặn ngay (eason: time_trap).
   - **Lớp 3 - Rate Limiting:** Hash IP nguồn (SHA-256) kết hợp khung thời gian 60 giây, truy vấn bảng DynamoDB ate_limit. Nếu vượt quá 5 lần/phút $\rightarrow$ Trả mã 429 (eason: rate_limit).
   - **Lớp 4 - Content Scoring:** Chấm điểm nội dung (ngưỡng chặn $\ge 50$ điểm): chứa URL (+25đ/link), từ khóa cấm (+40đ), tỷ lệ chữ IN HOA > 60% (+20đ), độ dài bất thường < 5 hoặc > 2.000 ký tự (+20đ), domain email rác (+30đ).
4. **Lưu trữ & Thông báo:**
   - Toàn bộ lượt gửi (alid và spam) được ghi vào bảng DynamoDB submissions để phục vụ thống kê và đánh giá hiệu quả chống bot.
   - Các lượt gửi alid kích hoạt **SNS Topic (FormNotificationTopic)** gửi email thông báo tới quản trị viên.
5. **Trang quản trị (Admin):** Website tĩnh trên S3 gọi GET /admin/submissions và GET /admin/export (bảo vệ bằng API Key/Token riêng) qua Lambda dmin để xem danh sách, lọc lý do spam và xuất file CSV.

---

## 2. Thiết kế Schema DynamoDB
- **Bảng submissions:**
  - PK: ormId (String) — *Thiết kế sẵn cho Phase 2 đa form động.*
  - SK: createdAt#id (String) — *Định dạng ISO-8601 + UUID.*
  - Attributes: 
ame, email, message (dữ liệu giả), status (alid | spam), eason, score (Number), ipHash, userAgent.
- **Bảng ate_limit:**
  - PK: ipHash#windowStart (String)
  - Attributes: count (Number), 	tl (Number — bật TTL tự động dọn dẹp sau 5 phút).
