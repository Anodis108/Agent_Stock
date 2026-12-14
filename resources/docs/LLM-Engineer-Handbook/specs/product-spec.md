# ĐẶC TẢ SẢN PHẨM (PRODUCT SPEC): ĐỒNG BỘ NỘI DUNG SLIDE VÀO HANDBOOK

## 1. Mục tiêu (Objective)
- Chuẩn hoá, làm giàu và đồng bộ kiến thức thực chiến từ toàn bộ slide bài giảng (PDF & PPTX trong các thư mục `Lesson1` đến `Lesson24`) vào bộ tài liệu handbook markdown tương ứng:
  - `module-1-llm-prompt-rag-vectordb.md` (Tương ứng Lesson 1 -> Lesson 8, 9)
  - `module-2-ai-agent.md` (Tương ứng Lesson 9 -> Lesson 15)
  - `module-3-production-llmops.md` (Tương ứng Lesson 17 -> Lesson 24)
- Giữ nguyên cấu trúc logic, bảng biểu so sánh, code mẫu thực tế của handbook; bổ sung các sơ đồ trực quan, bullet point quan trọng, case study hoặc giải thích sâu sắc chỉ có trên slide bài giảng của giảng viên.

## 2. Phạm vi tài liệu & Ánh xạ bài học (Scope & Mapping)

### Module I: `module-1-llm-prompt-rag-vectordb.md`
- **Bài 1**: Lesson1 - `LLM Engineer Class 1.pdf` (LLM APIs Hands-on)
- **Bài 2**: Lesson2 - `LLM Engineer Class 2 - Architecture and Serving.pdf` (Local LLMs)
- **Bài 3**: Lesson3 - `Class 3 - LLM Finetuning LoRA-QLoRA.pdf` (Fine-tuning với LoRA/QLoRA)
- **Bài 4**: Lesson4 - `Class 4 - Embeddings-Vector-Databases.pdf` (Embeddings & Vector Databases)
- **Bài 5**: Lesson5 - `Class 5 - RAG Pipeline.pdf` (RAG Pipeline)
- **Bài 6**: Lesson6 - `Class 6 - Agentic RAG.pdf` (Agentic RAG)
- **Bài 7**: Lesson7 - `Class 7 - LLM Evaluation and Guardrails.pdf` (LLM Evaluation & Guardrails)
- **Bài 8**: Lesson8 - `Class 8 - Production Optimization.pdf` (Production Optimization — Latency & Cost)
- **Bài 9**: Capstone Module 1 (Vietnamese Legal Assistant)

### Module II: `module-2-ai-agent.md`
- **Bài 1**: Lesson9 - `Class 9 - What Is AI Agent.pdf` (What Is an AI Agent?)
- **Bài 2**: Lesson10 - `Class 10 - Building Agents LangGraph.pdf` (Building Agents với LangGraph)
- **Bài 3**: Lesson11 - `Class 11 - Agent Memory Context Engineering.pdf` (Agent Memory & Context Engineering)
- **Bài 4**: Lesson12 - `Class 12 - Agentic Tool Design.pdf` (Agentic Tool Design & Integration)
- **Bài 5**: Lesson13 - `Class 13 - Agent Evaluation Observability.pdf` (Agent Evaluation & Observability)
- **Bài 6**: Lesson14 - `Class 14 - Multi Agent Systems.pptx` (Multi-Agent Systems)
- **Bài 7 & 8**: Lesson15 - `Class 15 - Capstone Project Ideas.pptx` (Capstone & Workshop)

### Module III: `module-3-production-llmops.md`
- **Bài 1**: Lesson17 - `LLMOps Prompt Management.pdf` (LLMOps Overview & Prompt Management)
- **Bài 2**: Lesson18 - `Class 18 - LLM Evaluation Pipelines.pdf` (LLM Evaluation Pipelines)
- **Bài 3**: Lesson19 - `Class 19 - Cost Optimization Caching.pdf` (Cost Optimization & Caching)
- **Bài 4 & 5**: Lesson20_21 - `Containerisation Serving Cloud Deployment.pdf` (Containerisation, Serving & Cloud Deployment)
- **Bài 6 & 7**: Lesson22_23 - `Class 22-23 - CICD and Observability.pdf` (CI/CD, Observability & Guardrails at Scale)
- **Bài 8**: Lesson24 - Source code & kiến trúc dự án production capstone (`llm-engineer-dongpham`)

## 3. Tiêu chí nghiệm thu (Acceptance Criteria)
1. **Không làm mất mát nội dung hiện tại**: Các code block, giải thích chi tiết có sẵn trong handbook phải được giữ nguyên hoặc hoàn thiện thêm, không bị ghi đè thô bạo.
2. **Bổ sung chọn lọc**: Chỉ tích hợp các kiến thức mới, góc nhìn kinh nghiệm thực tế, quy tắc heuristics, bảng phân tích so sánh từ slide vào đúng vị trí tương ứng.
3. **Định dạng Markdown chuẩn**:
   - Sử dụng callout block chuẩn GitHub (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`).
   - Sử dụng Mermaid diagram để diễn họa luồng kiến trúc nếu slide có sơ đồ flow.
4. **Quy trình triển khai**: Thực hiện tuần tự từng bài (từng batch nhỏ), ghi nhật ký rõ ràng vào `change-log.md` và kiểm tra lại chất lượng.
