# Yêu Cầu Chi Tiết: Đối Chiếu & Cập Nhật Tăng Dần Kiến Thức Slide Vào Handbook

Tài liệu này đặc tả đầy đủ yêu cầu, nguyên tắc chỉnh sửa và quy trình thực hiện chuẩn để kiểm tra và đồng bộ kiến thức từ slide bài giảng gốc (`PDF` / `PPTX`) vào bộ tài liệu Markdown trong `LLM-Engineer-Handbook`.

---

## 1. Mục tiêu

1. Đảm bảo **100% kiến thức cốt lõi và chi tiết quan trọng** trong từng slide bài giảng (khái niệm, thông số, bảng so sánh, code demo, lưu ý thực chiến, project thực hành, câu hỏi phỏng vấn) đều có mặt **đầy đủ và chính xác** trong tài liệu Markdown.
2. Duy trì tính liên tục của tài liệu handbook hiện có: **không phá vỡ cấu trúc, văn phong và các phần mở rộng giá trị** đã biên soạn sẵn trong `.md`.
3. Đồng bộ nhất quán giữa **file tổng hợp đầy đủ** (`llm-engineer-handbook-full.md`) và **file từng module riêng lẻ** (`module-1-llm-prompt-rag-vectordb.md`, `module-2-ai-agent.md`, `module-3-production-llmops.md`).

---

## 2. Nguyên tắc bắt buộc khi chỉnh sửa (Core Rules)

> [!IMPORTANT]
> **Nguyên tắc vàng: Cập nhật tăng dần (Incremental / Surgical Update) — KHÔNG thay thế hoặc viết lại toàn bộ.**

1. **Giữ nguyên cấu trúc và văn phong gốc của file `.md`:**
   - Không tự ý sắp xếp lại thứ tự các mục lớn (`## 1.`, `## 2.`, ...) nếu file `.md` đã có bố cục rõ ràng.
   - Không viết lại toàn bộ bài bằng văn phong mới làm mất nội dung đang có.
   - Giữ lại các phần giá trị gia tăng vốn có của `.md` (ví dụ: sơ đồ Mermaid tổng kết, giải thích chi tiết trong gợi ý trả lời *Mock Interview*, callout định dạng GitHub).
2. **Chỉ bổ sung phần còn thiếu và sửa điểm sai lệch:**
   - **Thiếu kiến thức/code/bảng/ví dụ:** Chèn bổ sung đúng vào tiểu mục tương ứng bên trong bài học hiện có.
   - **Sai lệch thông số/thuật ngữ/API:** Cập nhật chính xác theo slide (ví dụ: khoảng giá trị tham số, tên tham số mới/deprecated, chú thích edge-case).
   - **Mục hoàn toàn mới (chỉ có trên slide):** Tạo thêm tiểu mục phù hợp (ví dụ: mục *Thực hành: Project Xuyên Suốt*) đặt đúng vị trí hợp lý trước *Mock Interview*, không làm xáo trộn các phần khác.
3. **Chuẩn hóa hiển thị tiếng Việt & định dạng Markdown:**
   - Có thể giữ dấu tiếng Việt chuẩn trong comment/string của code mẫu để đồng nhất với toàn bộ handbook, nhưng **tuyệt đối giữ nguyên** tên biến, tên hàm, tên class, tham số API và logic thực thi như trên slide.
   - Trình bày bảng biểu, code block (có language tag rõ ràng như `python`, `plain text`), và callout (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`) nhất quán với phần còn lại của file.
4. **Cập nhật đồng bộ hai nơi:**
   - Sau khi thống nhất phần chỉnh sửa trên `llm-engineer-handbook-full.md`, áp dụng chính xác cùng phần cập nhật đó vào file module tương ứng (`module-1-...md`, `module-2-...md`, hoặc `module-3-...md`).

---

## 3. Quy trình thực hiện 3 bước

### Bước 1: Kiểm toán & Đối chiếu (Audit & Gap Analysis)
Đọc toàn bộ từng trang của file slide gốc (không bỏ qua chữ nhỏ, bảng biểu, ghi chú ở chân trang, code snippet hay sơ đồ) và đối chiếu với bài tương ứng trong `.md`. Xuất báo cáo phân tích gồm 3 nhóm:

1. **Những phần đã có đầy đủ và chính xác** (kèm số trang slide ↔ dòng trong `.md`).
2. **Các điểm sai lệch / thiếu nhất quán cần đính chính:**
   - Sai khoảng giá trị hoặc giá trị mặc định.
   - Tham chiếu chéo bị hổng (ví dụ: Mock Interview nhắc một khái niệm/tham số nhưng phần lý thuyết phía trên chưa giải thích).
   - Lệch thứ tự bước giữa mô tả lý thuyết và comment trong code.
   - Xung đột định hướng công nghệ giữa slide buổi học và phần tổng hợp/capstone.
3. **Những kiến thức bị thiếu** (chia theo mức độ: thiếu cả mục/code/bảng lớn vs thiếu ý chi tiết/lưu ý).

### Bước 2: Cập nhật cục bộ có chọn lọc (Surgical Edit)
Thực hiện chỉnh sửa trực tiếp vào từng tiểu mục đang thiếu/lệch trong `llm-engineer-handbook-full.md`:
- Giữ nguyên tiêu đề, lời dẫn và các đoạn đã đúng.
- Chèn thêm bảng, bullet point, code snippet hoặc ghi chú còn thiếu vào đúng ngữ cảnh.
- Sau khi xác nhận ổn thỏa trên file full, đồng bộ phần tương ứng sang file module (`module-X-...md`).

### Bước 3: Xác minh sau chỉnh sửa (Verification)
Đọc lại toàn bộ bài vừa cập nhật (từ tiêu đề bài cho tới hết phần ranh giới với bài kế tiếp) để kiểm tra:
- Không làm mất hoặc hỏng nội dung bài trước/bài sau.
- Không lỗi cú pháp Markdown (bảng bị vỡ cột, thiếu đóng ` ``` `, thụt lề sai).
- Mọi thông số, code, bảng biểu, mục thực hành và câu hỏi phỏng vấn trong slide đều đã được phủ đầy đủ.

---

## 4. Checklist kiểm tra chi tiết (Slide ↔ Handbook)

Khi đối chiếu bất kỳ buổi học nào, cần rà soát đủ 7 nhóm hạng mục sau:

- [ ] **1. Khái niệm & Đặc điểm nền tảng:** Định nghĩa, tính chất vận hành (ví dụ: *stateless*, chuẩn tương thích API, cơ chế bên trong, kích thước tham chiếu/vocabulary).
- [ ] **2. Sơ đồ & Pipeline từng bước:** Đủ số bước, đúng thứ tự, có bảng ánh xạ tác động của từng thành phần lên từng bước (nếu slide có).
- [ ] **3. Bảng Parameters / Cấu hình:** Đủ danh sách tham số (kể cả tham số phụ như `stop`, `n`, `seed`), giá trị mặc định, khoảng giá trị hợp lệ, lưu ý *deprecated* và phiên bản thay thế.
- [ ] **4. Code Demo & Edge Cases:** Đầy đủ đoạn code minh họa, comment giải thích quan trọng (ví dụ: xử lý `None`, xử lý vòng lặp multi-item/parallel, đọc key từ `.env`), các thông số/header trả về khi lỗi (như HTTP 429 headers, bảng tính backoff).
- [ ] **5. Kỹ thuật & Best Practices:** Bảng tiêu chí lựa chọn gồm cả **"Khi nào dùng"** và **"Không dùng khi"**, bảng so sánh các kỹ thuật dễ nhầm lẫn, giải thích *"Tại sao hiệu quả"*, ví dụ phản diện (*anti-pattern* / vấn đề gặp phải).
- [ ] **6. Phần Thực hành / Project xuyên suốt:** Nguyên tắc thiết kế, công nghệ sử dụng, lộ trình phát triển qua các buổi, cấu trúc cây thư mục dự án.
- [ ] **7. Mock Interview Questions:** Đủ số câu hỏi và phân cấp độ (Cơ bản / Áp dụng / Nâng cao), đảm bảo phần lý thuyết phía trên đã giải thích mọi khái niệm được hỏi ở phần phỏng vấn.

---

## 5. Áp dụng mẫu đã thực hiện (Ví dụ: Bài 1)

- **Slide nguồn:** `D:/Hoc_Tap/YOURClass/Lesson1/LLM Engineer Class 1.pdf` (52 trang)
- **File đích đã đồng bộ:**
  - `D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/llm-engineer-handbook-full.md` (Bài 1, dòng 59–680)
  - `D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-1-llm-prompt-rag-vectordb.md` (Bài 1, dòng 39–660)
- **Kết quả:** Giữ nguyên bố cục 7 mục + Tóm tắt + Mock Interview (cùng sơ đồ Mermaid và gợi ý trả lời chi tiết của bản gốc), đồng thời bổ sung đầy đủ các điểm thiếu từ slide (tính chất *stateless*, vocabulary size, bảng mặc định Parameters, `stop` & `n`, sửa range `0.0–2.0`, sơ đồ/phân tích chunk Streaming, 429 headers & bảng backoff, 5 nguyên tắc Few-shot & *recency bias*, lý do CoT hiệu quả, bảng so sánh Structured Output vs Function Calling, code Parallel Function Calling, và mục Thực hành `rag-legal-assistant/`).

---

## 6. Mẫu Prompt tái sử dụng cho các bài tiếp theo

```text
Hãy đối chiếu toàn bộ slide trong "<ĐƯỜNG_DẪN_FILE_SLIDE>" với Bài <SỐ_BÀI> trong:
1. "D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/llm-engineer-handbook-full.md"
2. "D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/<FILE_MODULE_TƯƠNG_ỨNG>.md"

Yêu cầu thực hiện theo đúng quy tắc trong "D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/specs/yeu-cau-chi-tiet-dong-bo-slide.md":
1. Báo cáo chi tiết các phần đã có đủ, các điểm sai lệch, và các kiến thức/code/bảng/thực hành đang bị thiếu so với slide.
2. Cập nhật tăng dần (KHÔNG thay thế/viết lại hoàn toàn) bằng cách giữ nguyên bố cục, văn phong và nội dung mở rộng có sẵn trong .md; chỉ bổ sung phần còn thiếu và sửa các điểm sai lệch cho khớp slide trên cả 2 file .md.
3. Đọc kiểm tra lại đoạn vừa sửa để xác nhận không lỗi định dạng và đủ 100% kiến thức từ slide.
```
