# BÁO CÁO TIẾN ĐỘ TUẦN 4 (TỔNG KẾT & NGHIỆM THU)

**Đề tài:** A Serverless Form Backend with Anti-Spam
**Sinh viên thực hiện (Cá nhân):** Huỳnh Triệu Phú — MSSV: `24110046`
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
**Repository:** https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom
**AWS Environment:** AWS Academy Learner Lab | Account ID: `8517-2550-6606` | Region: `us-east-1`

---

## 1. Worklog & Link Commit Tuần 4 (Tổng: 8.5 giờ)

|  Mã CV  | Nội dung công việc                                                                                                                                                                                                  | Số giờ | Link Commit                                                                                 |
| :-----: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :----: | :------------------------------------------------------------------------------------------ | --- | ---- | ------------------------------------------------------------------------------------------- | ---- | --------------------------- |
| **CV1** | Export cấu hình AWS dạng JSON (`apigateway_prod_swagger.json`, `apigateway_usage_plans.json`, `cloudwatch_alarm.json`) + đánh dấu rõ đoạn code AI trong `lambda/admin/lambda_function.py` và `web/admin/index.html` |  2.0h  | [`cef55c0`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/cef55c0) |
| **CV2** | Viết script kiểm thử E2E (`scripts/test_e2e.ps1`), lưu output (`e2e_test_output.txt`) và dọn sạch 37 bản ghi test tạm trong DynamoDB `submissions` (`1_dynamodb_cleaned.png`)                                       |  2.5h  | [`d679e01`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/d679e01) |
| **CV3** | Cập nhật `README.md` (sơ đồ kiến trúc Mermaid, hướng dẫn vận hành, báo cáo chi phí `$0.03`), sửa lỗi DI & import trùng module trong unit tests (đạt **10/10 OK**)                                                   |  2.0h  | [`554881f`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/554881f) |
| **CV4** | Quay video demo hệ thống (4 phút 57 giây, ≤ 10 phút), hoàn thiện báo cáo tổng kết `docs/BAO_CAO_TUAN_4.md` và nộp bài                                                                                               |  2.0h  | [`0754236`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/0754236) |     | 2.0h | [`0754236`](https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom/commit/0754236) | 2.0h | `*(cập nhật sau khi push)*` |

---

## 2. Khắc phục góp ý từ Tuần 3 của Giảng viên

1. **Đánh dấu AI rõ trong mã nguồn:** Đã ghi rõ công cụ **Google Gemini (Gemini Pro)** và tách bạch phần AI tạo khung vs phần sinh viên tự sửa/debug ở đầu `lambda/admin/lambda_function.py` và `web/admin/index.html` (commit `cef55c0`).
2. **Bằng chứng AWS dạng file:** Đã export 3 file JSON trực tiếp từ CloudShell lưu trong `docs/evidence/week4/aws_exports/`.
3. **Kiểm thử tổng thể & Hoàn thiện:** Unit tests đạt **10/10 OK**, đã chạy E2E 4 kịch bản, cập nhật `README.md` với sơ đồ Mermaid và dọn sạch bảng DynamoDB `submissions` (`Items returned: 0`).

---

## 3. Báo cáo chi phí cuối đợt & Video Demo

- **Chi phí thực tế (AWS Learner Lab, tháng 12/2026):** **`$0.03`**.
- **Video Demo (4 phút 57 giây, ≤ 10 phút):** https://drive.google.com/drive/folders/1-WtMY4UIsqtFBKCuHG7lov5HgupKQP_G?usp=drive_link
