# -*- coding: utf-8 -*-
import os

changelog_path = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\specs\change-log.md"

with open(changelog_path, "r", encoding="utf-8") as f:
    text = f.read()

# Locate corrupted section if present
idx_corrupt = text.find("## [Ho")
if idx_corrupt != -1:
    before_corrupt = text[:idx_corrupt]
else:
    before_corrupt = text

clean_module1_entry = """## [Hoàn tất Module 1 - Bài 1 đến Bài 8] - 2026-11-19
- **Đích cập nhật**: [module-1-llm-prompt-rag-vectordb.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-1-llm-prompt-rag-vectordb.md).
- **Nguồn trích xuất**: `Lesson1.txt` đến `Lesson8.txt` trong `specs/extracted_slides/`.
- **Nội dung hoàn thành**:
  - Bài 1 (LLM APIs): Bổ sung quy trình sinh token autoregressive, ma trận logits / Softmax / top_p, thay thế `max_tokens` bằng `max_completion_tokens`, cơ chế `RotatingKeyPool` kèm cooldown 60s, và 9 câu hỏi phỏng vấn Mock Interview chuẩn.
  - Bài 2 (Local LLMs): Bổ sung kiến trúc Attention scaling $\\sqrt{d_k}$, Pre-LN vs Post-LN, GQA, SwiGLU, phân biệt SFT/RLHF/DPO, bảng chọn hardware profile (Ollama, vLLM, RTX 4090), và bộ câu hỏi phỏng vấn Transformer & Quantization.
  - Bài 3 (Fine-tuning): Bổ sung công thức khởi tạo LoRA $B=0$, target_modules toàn diện, NF4 & Double Quantization, giải thích dung lượng merge model FP16, và bộ câu hỏi phỏng vấn QLoRA.
  - Bài 4 (Embeddings & Vector DB): Bổ sung phân tích L2-norm Dot Product vs Cosine, HNSW graph complexity vs IVF memory footprint, single-stage payload filtering và bộ câu hỏi phỏng vấn.
  - Bài 5 (RAG Pipeline): Bổ sung so sánh Bi-encoder vs Cross-encoder, Hybrid Search weights (0.4 Dense + 0.6 Sparse), nguyên nhân hallucination grounding và bộ câu hỏi phỏng vấn Ingestion/Retrieval.
  - Bài 6 (Agentic RAG): Bổ sung phân tích 4 giới hạn của Basic RAG, so sánh Self-RAG reflection tokens vs CRAG graded routing, kỹ thuật Query Decomposition cho multi-hop và bộ câu hỏi phỏng vấn Agentic RAG.
  - Bài 7 (Evaluation & Guardrails): Bổ sung 3 loại bias nguy hiểm của LLM-as-a-judge, giải mã nghịch lý Faithfulness vs Relevancy trong RAGAS, 3 lớp phòng thủ Prompt Injection (Input, Context, Output), và bộ câu hỏi phỏng vấn.
  - Bài 8 (Production Optimization): Bổ sung quy tắc "Tĩnh trước, Động sau" cho Prompt Caching, phân tích điểm rơi kinh tế của Model Cascade (khi escalation > 80%), và bộ câu hỏi phỏng vấn tối ưu hóa production.
"""

qa_review_entry = """## [QA, Review & Đồng bộ Toàn diện] - 2026-11-19
- **Phụ trách**: QA & Synchronization Lead.
- **Tài liệu đặc tả & kiểm thử đối chiếu**: [product-spec.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/specs/product-spec.md) và [test-plan.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/specs/test-plan.md).
- **Phạm vi giám sát & review**:
  - [module-1-llm-prompt-rag-vectordb.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-1-llm-prompt-rag-vectordb.md) (Toàn bộ Bài 1 -> Bài 8).
  - [module-2-ai-agent.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-2-ai-agent.md) (Bài 1 -> Bài 5).
  - [module-3-production-llmops.md](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-3-production-llmops.md) (Bài 1 -> Bài 2).
- **Kết quả kiểm thử tự động & xử lý vi phạm**:
  - **Cú pháp Markdown & Code Fences**: 
    - Đã thiết lập công cụ kiểm thử tự động [qa_verifier.py](file:///D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/specs/qa_verifier.py) xác thực cân bằng mở/đóng code block.
    - Phát hiện và xử lý triệt để các lỗi chèn phân mảnh code block và duplicate nội dung cũ tại Module 2 (Bài 2 và Bài 4), đưa số lượng lỗi code fence về **0**.
  - **Bảng biểu (Markdown Tables)**:
    - Phát hiện lỗi lệch số cột (column mismatch 3/4 cột) tại bảng phân loại 3 dạng Agent thực tế trong Module 2 (Bài 1).
    - Đã chuẩn hóa và bổ sung cột so sánh hoàn chỉnh, xác nhận 100% bảng biểu render đúng chuẩn Markdown.
  - **Sơ đồ Mermaid Charts**:
    - Quét và kiểm tra tính hợp lệ của toàn bộ **63 Mermaid blocks** trên cả 3 module.
    - Phát hiện và bổ sung dấu ngoặc kép `["..."]` cho các node chứa nhãn đặc biệt hoặc dấu ngoặc đơn `(<br/>...)` tại Module 2 (Bài 4 & Bài 5), loại bỏ hoàn toàn lỗi parser syntax.
  - **Tính toàn vẹn (Integrity vs bak/)**:
    - Đối chiếu diff với thư mục `bak/`. Xác nhận 100% code mẫu thực hành và cấu trúc logic cốt lõi được bảo toàn nguyên vẹn, không xảy ra hiện tượng ghi đè thô bạo.
    - Toàn bộ nội dung bổ sung từ slide bài giảng đã được tích hợp đúng vị trí học phần, có hệ thống phân cấp rõ ràng và bổ sung các chuyên mục Mock Interview giá trị.

---

"""

header = """# NHẬT KÝ THAY ĐỔI (CHANGE LOG)

Tài liệu này theo dõi toàn bộ các cập nhật từng phần từ tài liệu slide bài giảng vào bộ tài liệu Handbook.

---

"""

# Extract all middle entries between header and corrupt/end
content_middle = before_corrupt.replace(header, "").strip()

final_content = header + qa_review_entry + content_middle + "\n\n---\n\n" + clean_module1_entry

with open(changelog_path, "w", encoding="utf-8") as f:
    f.write(final_content)

print("change-log.md successfully updated!")
