# BÁO CÁO TIẾN ĐỘ TUẦN 3 — SERVERLESS FORM BACKEND WITH ANTI-SPAM

- **Sinh viên thực hiện (Cá nhân):** Huỳnh Triệu Phú — MSSV: `24110046`
- **Môi trường triển khai:** AWS Academy Learner Lab | Region: `us-east-1` | Account ID: `8517-2550-6606`
- **Repository:** `https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom` (nhánh `master`)
- **Ngày hoàn thành:** 21/12/2026

---

## 1. Bảng công việc & Link Commit (Worklog cá nhân)

| Mã CV    | Nội dung công việc                                                                                                                                                                                            | Thời gian (giờ) | Link Commit                                                                                 | Trạng thái |
| :------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :-------------: | :------------------------------------------------------------------------------------------ | :--------: |
| **CV1**  | Xây dựng `lambda/admin/lambda_function.py` (liệt kê, lọc `all`/`valid`/`spam`, xuất CSV) và unit test `tests/test_lambda_admin.py`                                                                            |       2.0       | [`32b936e`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/32b936e) | Hoàn thành |
| **CV2**  | Triển khai `FormAdminFunction`, cấu hình API Gateway `/admin/submissions` & `/admin/export` bảo vệ bằng `FormAdminKey` + `FormAdminUsagePlan`, xây dựng và deploy S3 Admin Dashboard (`web/admin/index.html`) |       2.5       | [`64d4eb7`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/64d4eb7) | Hoàn thành |
| **CV3**  | Tạo CloudWatch Alarm `ServerlessForm-SubmitErrors-Alarm` gửi về `FormNotificationTopic`, kiểm thử và lưu log text thực tế `rate_limit_429_output.txt` (HTTP 200 -> 429) và `sns_email_sample.txt`             |       2.0       | [`f5d7bd5`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/f5d7bd5) | Hoàn thành |
| **CV4**  | Viết script tự động đóng gói `scripts/package_lambdas.ps1`, tổng hợp báo cáo Tuần 3, khai báo AI và lập kế hoạch Tuần 4                                                                                       |       1.0       | [`1269663`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/1269663) | Hoàn thành |
| **Tổng** |                                                                                                                                                                                                               |   **7.5 giờ**   |                                                                                             |            |

---

## 2. Minh chứng triển khai & Kiểm chứng thực tế (`docs/evidence/week3/`)

1. **API Gateway `/admin` Routes:** `2_apigateway_admin_routes.png` (`/admin/submissions` GET & `/admin/export` GET).
2. **Usage Plan & API Key Admin:** `3_apigateway_admin_usage_plan.png` (`FormAdminUsagePlan`: Rate 5 req/s, Burst 10, Quota 500/day, đã gắn `FormAdminKey`).
3. **S3 Admin Dashboard:** `4_admin_dashboard_s3.png` (hiển thị bảng dữ liệu thật từ DynamoDB, thống kê và xuất file CSV `serverless_form_submissions.csv`).
4. **CloudWatch Error Alarm:** `5_cloudwatch_alarm.png` (`ServerlessForm-SubmitErrors-Alarm`, ngưỡng `Errors >= 1` trong 5 phút).
5. **Log kiểm thử Rate Limit (HTTP 429):** `rate_limit_429_output.txt` (Request 1–5 trả `HTTP 200 accepted`, Request 6 trả `HTTP 429` với `reason: rate_limit(count=6)`).
6. **Bản mẫu Email SNS:** `sns_email_sample.txt` (lưu nguyên văn email từ `AWS Notifications <no-reply@sns.amazonaws.com>` gửi tới `24110046@student.hcmute.edu.vn`).

---

## 3. Khai báo sử dụng AI (AI Declaration)

- **Phần AI hỗ trợ:** Gợi ý khung mã nguồn ban đầu cho `lambda/admin/lambda_function.py`, giao diện HTML/CSS/JS của `web/admin/index.html`, cú pháp PowerShell test rate limit và cấu trúc báo cáo Markdown.
- **Phần sinh viên tự thực hiện & kiểm chứng:**
  - Chạy git, xử lý sự cố mạng/chuyển đổi terminal PowerShell và quản lý toàn bộ commit trên repo cá nhân.
  - Tự tạo, cấu hình `FormAdminFunction` (IAM `LabRole`, biến môi trường `SUBMISSIONS_TABLE`, Tags), cấu hình API Gateway `/admin`, `FormAdminKey`, `FormAdminUsagePlan` và CloudWatch Alarm trên AWS Console.
  - Tự phát hiện và sửa lỗi cú pháp JavaScript (`escapeHtml` gây lỗi `SyntaxError: missing ) after argument list` ở dòng 139 của `web/admin/index.html`), upload đè lên S3, xóa cache trình duyệt và kiểm thử xuất CSV thành công.
  - Tự debug lỗi `HTTP 400 time_trap` khi chạy script kiểm thử Rate Limit để thu được đúng kết quả `HTTP 200` → `HTTP 429` và trích xuất mẫu Email SNS thật từ Gmail.

---

## 4. Kế hoạch Tuần 4 (Hoàn thiện & Nghiệm thu)

1. Kiểm thử tổng thể End-to-End toàn bộ luồng (Submit Form → Chống spam Honeypot/Time-trap/Rate Limit → DynamoDB → SNS → Admin Dashboard lọc & xuất CSV).
2. Bổ sung tài liệu hướng dẫn cài đặt & vận hành (`README.md`) kèm sơ đồ kiến trúc cập nhật đầy đủ `FormAdminFunction`, `FormAdminKey` và `CloudWatch Alarm`.
3. Dọn dẹp các bản ghi test tạm trong DynamoDB, quay video demo ngắn và hoàn thiện báo cáo tổng kết cuối kỳ.
