# KẾ HOẠCH KIỂM THỬ & ĐÁNH GIÁ (TEST PLAN)

## 1. Phương pháp kiểm thử chất lượng nội dung
Sau mỗi bài học được cập nhật, tiến hành kiểm tra theo bộ tiêu chí sau:

| Tiêu chí | Mục đích | Cách kiểm tra |
|---|---|---|
| **Tính toàn vẹn (Integrity)** | Không làm mất code mẫu, giải thích hiện có | So sánh Git diff hoặc file diff |
| **Tính chính xác (Accuracy)** | Thông tin bổ sung từ slide phải khớp với logic bài giảng | Review nội dung so với text slide gốc |
| **Chuẩn Markdown & Mermaid** | Định dạng bảng biểu, code block, sơ đồ không bị lỗi render | Kiểm tra cú pháp Markdown, mermaid block syntax |
| **Tính nhất quán thuật ngữ** | Giữ văn phong kỹ thuật nhất quán (tiếng Việt kèm thuật ngữ tiếng Anh gốc) | Đọc soát từ vựng kỹ thuật |

## 2. Checklist kiểm tra sau mỗi Task
- [ ] So sánh diff nội dung trước và sau cập nhật.
- [ ] Đảm bảo code snippets không bị format sai ký tự hoặc thụt dòng.
- [ ] Ghi lại tóm tắt nội dung mới bổ sung vào `specs/change-log.md`.
