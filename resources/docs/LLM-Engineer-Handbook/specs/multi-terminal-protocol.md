# HƯỚNG DẪN ĐIỀU PHỐI ĐA TERMINAL QUA ORCA (PARALLEL EXECUTION PROTOCOL)

Tài liệu này xác định cách chia việc cho 4 terminal `agy` đang mở trong cùng giao diện **Orca**.

---

## 1. Nguyên tắc cốt lõi: Tránh xung đột file (File-level Conflict Prevention)
Khi 4 agent chạy song song trên cùng một thư mục làm việc `D:\Hoc_Tap\YOURClass`, **tuyệt đối không để 2 agent cùng ghi đè (write) vào một file Markdown cùng lúc**.

Vì vậy, chúng ta chia theo 4 luồng hoàn toàn độc lập:

| Terminal | Vị trí màn hình | File đích phụ trách (Write Target) | Nguồn tài liệu tham khảo (Read Only) |
| :--- | :--- | :--- | :--- |
| **Terminal 1** | **Top-Left** (Điều phối & Module 1 phần đầu) | `module-1-llm-prompt-rag-vectordb.md` (Bài 1 -> Bài 4) | `Lesson1/`, `Lesson2/`, `Lesson3/`, `Lesson4/` |
| **Terminal 2** | **Top-Right** (Module 1 phần sau) | `module-1-llm-prompt-rag-vectordb.md` (Bài 5 -> Bài 8) | `Lesson5/`, `Lesson6/`, `Lesson7/`, `Lesson8/` |
| **Terminal 3** | **Bottom-Left** (Toàn bộ Module 2) | `module-2-ai-agent.md` (Bài 1 -> Bài 8) | `Lesson9/` đến `Lesson15/` (bao gồm cả PPTX) |
| **Terminal 4** | **Bottom-Right** (Toàn bộ Module 3) | `module-3-production-llmops.md` (Bài 1 -> Bài 8) | `Lesson17/` đến `Lesson24/` |

> [!NOTE]
> Để tránh xung đột trực tiếp giữa Terminal 1 và Terminal 2 trên cùng file `module-1`:
> - Terminal 1 sẽ làm Bài 1, 2, 3, 4 trước.
> - Terminal 2 có thể viết vào file tạm `specs/module-1-part2.md`, sau đó gộp lại. Hoặc Terminal 2 nhận phụ trách tổng hợp kiểm thử spec & script trích xuất dữ liệu slide tự động cho toàn bộ các bài.

---

## 2. Phân chia nhiệm vụ tối ưu nhất (Recommended Assignment)

### 🔹 Terminal 1 (Top-Left - Điều phối viên / Module 1):
- **Phụ trách:** Cập nhật **Module 1 (Bài 1 -> Bài 8)** vào [module-1-llm-prompt-rag-vectordb.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-1-llm-prompt-rag-vectordb.md).
- **Prompt dán vào Terminal 1:**
```text
Bạn đang phụ trách cập nhật Module 1. Hãy đọc D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\Agent.md và D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\product-spec.md.
Nhiệm vụ của bạn:
1. Đọc và trích xuất nội dung slide PDF trong các thư mục Lesson1, Lesson2, Lesson3, Lesson4, Lesson5, Lesson6, Lesson7, Lesson8.
2. Bổ sung các kiến thức thực chiến, lưu ý quan trọng, sơ đồ từ slide vào các bài học tương ứng trong D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\module-1-llm-prompt-rag-vectordb.md.
3. Không ghi đè làm mất code mẫu hiện có. Báo cáo tiến độ sau khi hoàn thành từng bài. Bắt đầu từ Bài 1.
```

---

### 🔹 Terminal 2 (Top-Right - Module 2 Agent):
- **Phụ trách:** Cập nhật toàn bộ **Module 2: AI Agent (Bài 1 -> Bài 8)** vào [module-2-ai-agent.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-2-ai-agent.md).
- **Nguồn:** `Lesson9`, `Lesson10`, `Lesson11`, `Lesson12`, `Lesson13` (PDF), `Lesson14` (Multi Agent PPTX), `Lesson15` (Capstone PPTX).
- **Prompt dán vào Terminal 2:**
```text
Bạn đang phụ trách cập nhật Module 2. Hãy đọc D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\Agent.md và D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\product-spec.md.
Nhiệm vụ của bạn:
1. Đọc và trích xuất nội dung slide từ Lesson9, Lesson10, Lesson11, Lesson12, Lesson13 (PDF) và Lesson14, Lesson15 (PPTX).
2. Bổ sung các kiến thức thực chiến, mẫu thiết kế Agent, LangGraph patterns, Memory và Multi-agent vào D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\module-2-ai-agent.md.
3. Giữ nguyên cấu trúc handbook, không làm mất code mẫu hiện có. Bắt đầu từ Bài 1 (What Is an AI Agent?).
```

---

### 🔹 Terminal 3 (Bottom-Left - Module 3 LLMOps):
- **Phụ trách:** Cập nhật toàn bộ **Module 3: Production LLMOps (Bài 1 -> Bài 8)** vào [module-3-production-llmops.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-3-production-llmops.md).
- **Nguồn:** `Lesson17` đến `Lesson23` (PDF) và `Lesson24` (Dự án production mẫu `llm-engineer-dongpham`).
- **Prompt dán vào Terminal 3:**
```text
Bạn đang phụ trách cập nhật Module 3. Hãy đọc D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\Agent.md và D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\product-spec.md.
Nhiệm vụ của bạn:
1. Đọc và trích xuất nội dung slide từ Lesson17, Lesson18, Lesson19, Lesson20_21, Lesson22_23 (PDF) và kiến trúc thực tế trong Lesson24.
2. Bổ sung các kiến thức thực chiến về LLMOps, Eval Pipelines, Cost Caching, Docker/vLLM, GCP Deployment, CI/CD và Observability vào D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\module-3-production-llmops.md.
3. Giữ nguyên code mẫu hiện có. Bắt đầu từ Bài 1 (LLMOps Overview & Prompt Management).
```

---

### 🔹 Terminal 4 (Bottom-Right - QA / Trích xuất dữ liệu & Đồng bộ Full):
- **Phụ trách:** 
  1. Viết script Python tự động trích xuất toàn bộ text/outline từ tất cả các file PDF & PPTX ra thư mục trung gian `specs/extracted_slides/` để cả 3 agent trên đọc nhanh mà không tốn token đọc trực tiếp PDF nhị phân.
  2. Đồng bộ các thay đổi từ 3 module vào file gộp [llm-engineer-handbook-full.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/llm-engineer-handbook-full.md) và cập nhật [change-log.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/specs/change-log.md).
- **Prompt dán vào Terminal 4:**
```text
Bạn đang phụ trách khâu Tooling & QA Data Extraction. Hãy đọc D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\Agent.md.
Nhiệm vụ của bạn:
1. Viết 1 script Python dùng pypdf và python-pptx để dump toàn bộ text từ tất cả các slide trong Lesson1 -> Lesson23 ra folder D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\extracted_slides\ theo từng bài.
2. Việc này giúp các terminal khác đọc dữ liệu slide dạng text cực nhanh và chính xác.
3. Sau khi hoàn thành trích xuất, hỗ trợ rà soát cú pháp Markdown và chuẩn bị đồng bộ vào llm-engineer-handbook-full.md.
```

---

## 3. Cách gửi lệnh tự động bằng CLI Orca (Nếu muốn tự động bấm)
Orca hỗ trợ lệnh gửi thẳng prompt vào từng terminal handle mà bạn không cần copy-paste bằng tay:
```bash
orca terminal send --terminal <terminal_handle> --text "prompt_here" --enter
```
