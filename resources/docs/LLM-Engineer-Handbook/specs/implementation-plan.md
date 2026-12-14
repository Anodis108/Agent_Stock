# KẾ HOẠCH TRIỂN KHAI (IMPLEMENTATION PLAN)

Kế hoạch chia thành các giai đoạn và từng batch nhỏ để đảm bảo kiểm soát chất lượng kỹ lưỡng, tránh lỗi context hay xung đột dữ liệu.

---

## Giai đoạn 1: Chuẩn bị & Trích xuất nội dung nguồn
- [x] Tạo thư mục `specs/` và bộ tài liệu Spec chuẩn: `product-spec.md`, `implementation-plan.md`, `test-plan.md`, `change-log.md`.
- [x] Thiết lập script trích xuất text từ slide PDF (`pypdf`) và PPTX (`python-pptx`) theo từng bài học để đối chiếu diff với Handbook (đã xuất ra `specs/extracted_slides/` từ Lesson 1 đến Lesson 23).
- [x] Lập bản sao lưu (backup) trước khi thực hiện chỉnh sửa các file handbook (lưu trữ tại `bak/`).

---

## Giai đoạn 2: Cập nhật Module I (`module-1-llm-prompt-rag-vectordb.md`)
- [x] **Task 1.1**: Bài 1 (Lesson1 - LLM APIs Hands-on)
  - Trích xuất `Lesson1/LLM Engineer Class 1.pdf`.
  - Phân tích diff kiến thức và bổ sung vào Bài 1.
- [x] **Task 1.2**: Bài 2 (Lesson2 - Local LLMs & Serving)
  - Trích xuất `Lesson2/LLM Engineer Class 2 - Architecture and Serving.pdf`.
  - Phân tích diff kiến thức và bổ sung vào Bài 2.
- [x] **Task 1.3**: Bài 3 (Lesson3 - Fine-tuning với LoRA/QLoRA)
  - Trích xuất `Lesson3/Class 3 - LLM Finetuning LoRA-QLoRA.pdf`.
  - Cập nhật kiến thức thực hành LoRA/QLoRA vào Bài 3.
- [x] **Task 1.4**: Bài 4 (Lesson4 - Embeddings & Vector Databases)
  - Trích xuất `Lesson4/Class 4 - Embeddings-Vector-Databases.pdf`.
  - Cập nhật vào Bài 4.
- [x] **Task 1.5**: Bài 5 (Lesson5 - RAG Pipeline)
  - Trích xuất `Lesson5/Class 5 - RAG Pipeline.pdf`.
  - Cập nhật vào Bài 5.
- [x] **Task 1.6**: Bài 6 (Lesson6 - Agentic RAG)
  - Trích xuất `Lesson6/Class 6 - Agentic RAG.pdf`.
  - Cập nhật vào Bài 6.
- [x] **Task 1.7**: Bài 7 (Lesson7 - LLM Evaluation & Guardrails)
  - Trích xuất `Lesson7/Class 7 - LLM Evaluation and Guardrails.pdf`.
  - Cập nhật vào Bài 7.
- [x] **Task 1.8**: Bài 8 (Lesson8 - Production Optimization)
  - Trích xuất `Lesson8/Class 8 - Production Optimization.pdf`.
  - Cập nhật vào Bài 8.
- [x] **Task 1.9**: Bài 9 (Capstone Project - Vietnamese Legal Assistant)
  - Rà soát và bảo toàn nguyên vẹn mã nguồn Capstone Module I.

---

## Giai đoạn 3: Cập nhật Module II (`module-2-ai-agent.md`)
- [x] **Task 2.1**: Bài 1 (Lesson9 - What Is an AI Agent?)
  - Trích xuất `Lesson9/Class 9 - What Is AI Agent.pdf`.
  - Cập nhật vào Bài 1 (Spectrum of Agency, Missing Component Matrix, 6 tầng System Prompt, Paradigms).
- [x] **Task 2.2**: Bài 2 (Lesson10 - Building Agents với LangGraph)
  - Trích xuất `Lesson10/Class 10 - Building Agents LangGraph.pdf`.
  - Cập nhật vào Bài 2 (StateGraph, ReAct loop, 5 termination strategies, HITL, Checkpointer).
- [x] **Task 2.3**: Bài 3 (Lesson11 - Agent Memory & Context Engineering)
  - Trích xuất `Lesson11/Class 11 - Agent Memory Context Engineering.pdf`.
  - Cập nhật vào Bài 3 (5 loại Memory, Context Rot, Proactive Compaction 40-60%, Re-injection).
- [x] **Task 2.4**: Bài 4 (Lesson12 - Agentic Tool Design & Integration)
  - Trích xuất `Lesson12/Class 12 - Agentic Tool Design.pdf`.
  - Cập nhật vào Bài 4 (Chống Tool Sprawl, 5-Tool Rule, FastMCP Server & Client, Sandboxing).
- [x] **Task 2.5**: Bài 5 (Lesson13 - Agent Evaluation & Observability)
  - Trích xuất `Lesson13/Class 13 - Agent Evaluation Observability.pdf`.
  - Cập nhật vào Bài 5 (Unit tests tool calling, Trajectory evaluation, LangSmith/OpenTelemetry).
- [x] **Task 2.6**: Bài 6 (Lesson14 - Multi-Agent Systems)
  - Trích xuất `Lesson14/Class 14 - Multi Agent Systems.pptx`.
  - Cập nhật vào Bài 6 (Sequential, Hierarchical Supervisor, Collaborative, Swarm).
- [x] **Task 2.7**: Bài 7 & 8 (Lesson15 - Capstone & Workshop)
  - Trích xuất `Lesson15/Class 15 - Capstone Project Ideas.pptx`.
  - Cập nhật vào Bài 7 (Capstone Multi-Agent Research Assistant hoàn chỉnh với StateGraph, RAG & MCP).
  - Cập nhật vào Bài 8 (Workshop Rubric, Vietnam Landscape 2026, 12 câu hỏi Mock Interview).

---

## Giai đoạn 4: Cập nhật Module III (`module-3-production-llmops.md`)
- [x] **Task 3.1**: Bài 1 (Lesson17 - LLMOps Overview & Prompt Management)
  - Trích xuất `Lesson17/LLMOps Prompt Management.pdf`.
  - Cập nhật vào Bài 1 (MLOps vs LLMOps, Git-based vs Hosted Registry, 2-tier Fallback Cache, A/B Sticky Assignment).
- [x] **Task 3.2**: Bài 2 (Lesson18 - LLM Evaluation Pipelines)
  - Trích xuất `Lesson18/Class 18 - LLM Evaluation Pipelines.pdf`.
  - Cập nhật vào Bài 2 (5 trục khác biệt ML/LLM, Silent Regression & By-slice Eval, Golden Dataset Anti-leakage, CI 2 tầng).
- [x] **Task 3.3**: Bài 3 (Lesson19 - Cost Optimization & Caching)
  - Trích xuất `Lesson19/Class 19 - Cost Optimization Caching.pdf`.
  - Cập nhật vào Bài 3 (Multi-tier Caching, Exact match vs Semantic cache, Model Cascading).
- [x] **Task 3.4**: Bài 4 & 5 (Lesson20_21 - Containerisation & Cloud Deployment)
  - Trích xuất `Lesson20_21/Containerisation Serving Cloud Deployment.pdf`.
  - Cập nhật vào Bài 4 & 5 (Docker, vLLM serving, GCP Compute Engine & Secret Manager).
- [x] **Task 3.5**: Bài 6 & 7 (Lesson22_23 - CI/CD & Observability at Scale)
  - Trích xuất `Lesson22_23/Class 22-23 - CICD and Observability.pdf`.
  - Cập nhật vào Bài 6 & 7 (GitHub Actions CI Eval Gate, OpenTelemetry, Prometheus & Grafana).
- [x] **Task 3.6**: Bài 8 (Lesson24 - Capstone Production System)
  - Đồng bộ kiến trúc tổng thể dự án production (`llm-engineer-dongpham`).

---

## Giai đoạn 5: Tổng hợp & Đồng bộ toàn bộ
- [x] Đồng bộ nội dung vào file gộp `llm-engineer-handbook-full.md` (9.852 dòng, hoàn tất hợp nhất trọn vẹn cả 3 module và Capstone).
- [x] Kiểm tra tính toàn vẹn cú pháp Markdown, link nội bộ, Mermaid chart bằng script tự động `specs/qa_verifier.py` (Đạt 100% Clean: 0 lỗi code fence, 0 lỗi table, 0 lỗi mermaid, 0 lỗi callout).
