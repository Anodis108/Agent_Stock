# Chủ đề cần học — Master LLM Engineer (5 trụ cột)

> Danh mục theo infographic *Learn these to master* — mỗi trụ 9 chủ đề.  
> Kiến thức **rải rác** trong [`llm-engineer-handbook-full.md`](llm-engineer-handbook-full.md): mỗi đầu mục dưới đây gom **nhiều link** (nhãn **M1/M2/M3** = module). Click `#L…` trong Cursor/VS Code để nhảy tới đoạn.

## Phụ lục — Mục lục nhanh (45 chủ đề)

| # | Trụ cột | Nhảy tới trụ | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
|---:|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1** | LLMs | [§1](#L28) | [Tok](#L32) | [Emb](#L41) | [Trf](#L50) | [T/top-p](#L59) | [Prm](#L68) | [SO](#L77) | [Tool](#L85) | [Ctx](#L94) | [Cost](#L103) |
| **2** | RAG | [§2](#L114) | [Ing](#L118) | [Chk](#L127) | [E/VDB](#L135) | [Hyb](#L144) | [Rnk](#L152) | [QRW](#L160) | [Grd](#L167) | [Eval](#L176) | [AgRAG](#L185) |
| **3** | Agents | [§3](#L196) | [Loop](#L200) | [TD](#L209) | [Wf](#L218) | [ReAct](#L226) | [Fail](#L234) | [St](#L242) | [HITL](#L250) | [Multi](#L257) | [MCP](#L265) |
| **4** | Eval/Sec | [§4](#L275) | [Data](#L279) | [Judge](#L288) | [Cal](#L296) | [Obs](#L304) | [CI](#L313) | [Inj](#L322) | [Tri](#L330) | [Gd](#L340) | [Red](#L349) |
| **5** | Production | [§5](#L359) | [API](#L363) | [Str](#L372) | [Ten](#L381) | [CICD](#L389) | [Cloud](#L398) | [LoRA](#L406) | [Quant](#L415) | [KV](#L423) | [Host](#L432) |

**Chú thích cột 01–09**

| 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
|---|---|---|---|---|---|---|---|---|
| Tokenization | Embeddings | Transformers | Temperature & top-p | Prompting | Structured output | Tool calling | Context engineering | Cost & latency |
| Document ingestion | Chunking | Embeddings & vector DBs | Hybrid search | Reranking | Query rewriting | Grounding & citations | RAG evaluation | GraphRAG & agentic RAG |
| The agent loop | Tool design | Workflows vs agents | ReAct & plan-and-execute | Agent failure modes | State & checkpoints | Human-in-the-loop | Multi-agent systems | MCP |
| Eval datasets | LLM-as-judge | Judge calibration | Tracing & observability | Evals in CI | Prompt injection | The lethal trifecta | Guardrails | Red teaming |
| Backend & APIs | Streaming | Multi-tenancy | CI/CD & deployment | Cloud platforms | Fine-tuning & LoRA | Quantization | KV cache & inference | Self-host vs API |

---

## 1. LLMs

*Learn these to master LLMs*

### 1. Tokenization

*Handbook không có phần lý thuyết về tokenizer (BPE, vocab); chỉ có code `AutoTokenizer` và `tiktoken`. Các link dưới đây chủ yếu về sinh token và chi phí.*

- [M1·Bài1 — vòng sinh token autoregressive](llm-engineer-handbook-full.md#L87)
- [M1·Bài1 — `max_completion_tokens`, `finish_reason`](llm-engineer-handbook-full.md#L114)
- [M1·Bài2 — mục tiêu pre-train: Next-Token Prediction](llm-engineer-handbook-full.md#L643)
- [M1·Bài2 — chi phí O(n²) attention & KV-cache](llm-engineer-handbook-full.md#L554)
- [M1·Bài3 — load tokenizer (fine-tune pipeline)](llm-engineer-handbook-full.md#L1199)
- [M3·Bài3 — Token Economics (input vs output)](llm-engineer-handbook-full.md#L6843)

### 2. Embeddings

- [M1·Bài4 — khái niệm & sentence-transformers](llm-engineer-handbook-full.md#L1347)
- [M1·Bài4 — OpenAI Embeddings & BGE-M3 (VN)](llm-engineer-handbook-full.md#L1370)
- [M1·Bài4 — cosine / dot product](llm-engineer-handbook-full.md#L1404)
- [M1·Bài8 — Embedding Similarity Routing](llm-engineer-handbook-full.md#L2667)
- [M2·Bài3 — Vector Memory (RAG cho ký ức agent)](llm-engineer-handbook-full.md#L4097)
- [M3·Bài3 — Semantic Cache (embedding query)](llm-engineer-handbook-full.md#L2573)

### 3. Transformers

- [M1·Bài2 — Attention mechanism](llm-engineer-handbook-full.md#L484)
- [M1·Bài2 — Multi-Head & Causal (masked) attention](llm-engineer-handbook-full.md#L521)
- [M1·Bài2 — Transformer Block (LN, FFN, SwiGLU)](llm-engineer-handbook-full.md#L555)
- [M1·Bài2 — Pre-training & scaling laws](llm-engineer-handbook-full.md#L640)
- [M1·Bài2 — Post-training: SFT, RLHF, DPO](llm-engineer-handbook-full.md#L683)
- [M1·Bài2 — Knowledge Distillation](llm-engineer-handbook-full.md#L752)
- [M1·Bài2 — mock interview kiến trúc](llm-engineer-handbook-full.md#L1019)

### 4. Temperature & top-p

- [M1·Bài1 — Temperature](llm-engineer-handbook-full.md#L104)
- [M1·Bài1 — top_p (Nucleus Sampling)](llm-engineer-handbook-full.md#L132)
- [M1·Bài1 — minh họa trong pipeline sinh text](llm-engineer-handbook-full.md#L87)
- [M1·Bài1 — `frequency_penalty` / tham số khác](llm-engineer-handbook-full.md#L148)
- [M1·Bài1 — mock interview temperature](llm-engineer-handbook-full.md#L473)
- [M3·Bài2 — khóa Temperature=0 trong eval CI](llm-engineer-handbook-full.md#L6578)

### 5. Prompting

- [M1·Bài1 — Zero-shot / Few-shot / CoT / Role](llm-engineer-handbook-full.md#L248)
- [M1·Bài3 — khi nào Prompt vs RAG vs Fine-tune](llm-engineer-handbook-full.md#L1046)
- [M2·Bài1 — lắp ráp system prompt 6 tầng](llm-engineer-handbook-full.md#L3253)
- [M2·Bài1 — AGENTS.md vs SOUL.md](llm-engineer-handbook-full.md#L3293)
- [M3·Bài1 — Prompt Registry & version](llm-engineer-handbook-full.md#L5786)
- [M3·Bài6 — Prompt Lint trên PR](llm-engineer-handbook-full.md#L8320)

### 6. Structured output

- [M1·Bài1 — Structured Outputs + Pydantic](llm-engineer-handbook-full.md#L308)
- [M1·Bài1 — Pydantic Validators](llm-engineer-handbook-full.md#L340)
- [M1·Bài7 — output guardrails / JSON schema](llm-engineer-handbook-full.md#L2425)
- [M2·Bài4 — validation tham số tool (Pydantic)](llm-engineer-handbook-full.md#L4443)
- [M3·Bài7 — guardrail kiểm tra format đầu ra](llm-engineer-handbook-full.md#L9206)

### 7. Tool calling

- [M1·Bài1 — Function Calling](llm-engineer-handbook-full.md#L357)
- [M1·Bài1 — Parallel Function Calling](llm-engineer-handbook-full.md#L427)
- [M2·Bài1 — Function Calling đứng sau Tools](llm-engineer-handbook-full.md#L3232)
- [M2·Bài2 — ToolNode & vòng lặp thực thi](llm-engineer-handbook-full.md#L3597)
- [M2·Bài4 — atomic vs composite tools](llm-engineer-handbook-full.md#L4398)
- [M2·Bài5 — unit test tool calling](llm-engineer-handbook-full.md#L4793)

### 8. Context engineering

- [M2·Bài3 — tổng quan Memory & Context](llm-engineer-handbook-full.md#L3982)
- [M2·Bài3 — 5 loại memory → LangGraph state](llm-engineer-handbook-full.md#L3991)
- [M2·Bài3 — sliding window / summarization / vector memory](llm-engineer-handbook-full.md#L4039)
- [M2·Bài3 — nén tool output & Context Rot](llm-engineer-handbook-full.md#L4116)
- [M2·Bài3 — nguyên tắc 40–60% & context budget](llm-engineer-handbook-full.md#L4189)
- [M3·Bài3 — context trimming giảm cost RAG](llm-engineer-handbook-full.md#L7122)

### 9. Cost & latency

- [M1·Bài8 — bức tranh chi phí & độ trễ](llm-engineer-handbook-full.md#L2503)
- [M1·Bài8 — Prompt Caching](llm-engineer-handbook-full.md#L2519)
- [M1·Bài8 — Semantic Caching & Model Routing](llm-engineer-handbook-full.md#L2573)
- [M1·Bài1 — streaming & first-token latency](llm-engineer-handbook-full.md#L154)
- [M3·Bài3 — Token Economics & budget per user](llm-engineer-handbook-full.md#L6843)
- [M3·Bài7 — phân rã latency theo Span](llm-engineer-handbook-full.md#L8860)

---

## 2. RAG

*Learn these to master RAG*

### 1. Document ingestion

- [M1·Bài5 — Ingestion Pipeline](llm-engineer-handbook-full.md#L1661)
- [M1·Bài5 — Document Loading (PDF/DOCX/thư mục)](llm-engineer-handbook-full.md#L1662)
- [M1·Bài5 — Metadata enrichment](llm-engineer-handbook-full.md#L1724)
- [M1·Bài5 — indexing](llm-engineer-handbook-full.md#L1741)
- [M1·Capstone — ingestion pháp lý](llm-engineer-handbook-full.md#L2808)
- [M3·Bài4 — mount weights/index ngoài Docker image](llm-engineer-handbook-full.md#L7455)

### 2. Chunking

- [M1·Bài5 — Chunking Strategies](llm-engineer-handbook-full.md#L1691)
- [M1·Bài5 — quyết định chunk size (tóm tắt)](llm-engineer-handbook-full.md#L1904)
- [M1·Bài5 — mock interview chunking](llm-engineer-handbook-full.md#L1920)
- [M3·Bài3 — chunk trimming giảm context](llm-engineer-handbook-full.md#L7275)
- [M3·Bài7 — phình context sau đổi index](llm-engineer-handbook-full.md#L9018)

### 3. Embeddings & vector DBs

- [M1·Bài4 — toàn bài Embeddings & Vector DB](llm-engineer-handbook-full.md#L1345)
- [M1·Bài4 — ANN: HNSW vs IVF](llm-engineer-handbook-full.md#L1440)
- [M1·Bài4 — Chroma / FAISS / Qdrant / pgvector](llm-engineer-handbook-full.md#L1467)
- [M1·Bài5 — embedding trong pipeline RAG](llm-engineer-handbook-full.md#L1909)
- [M2·M1 phụ thuộc — RAG là tool của agent](llm-engineer-handbook-full.md#L3146)
- [M1·mock — metadata `tenant_id` trên vector DB](llm-engineer-handbook-full.md#L1635)

### 4. Hybrid search

- [M1·Bài5 — Hybrid Search](llm-engineer-handbook-full.md#L1782)
- [M1·Bài5 — Basic Semantic Search](llm-engineer-handbook-full.md#L1758)
- [M1·Bài4 — ANN algorithms (nền tảng retrieval)](llm-engineer-handbook-full.md#L1440)
- [M2·Bài4 — Tool Retrieval (RAG cho tools)](llm-engineer-handbook-full.md#L4539)
- [M3·Bài7 — span Hybrid Retrieval trong trace](llm-engineer-handbook-full.md#L8870)

### 5. Reranking

- [M1·Bài5 — Re-ranking](llm-engineer-handbook-full.md#L1801)
- [M1·Bài5 — bảng quyết định khi nào cần rerank](llm-engineer-handbook-full.md#L1911)
- [M1·Bài5 — mock interview retrieval](llm-engineer-handbook-full.md#L1926)
- [M3·Bài3 — Cross-Encoder rerank Top-3 (giảm context)](llm-engineer-handbook-full.md#L7275)
- [M3·Bài7 — rerank là điểm nghẽn latency](llm-engineer-handbook-full.md#L8878)

### 6. Query rewriting

- [M1·Bài5 — Query Rewriting](llm-engineer-handbook-full.md#L1763)
- [M1·Bài6 — query decomposition & multi-hop](llm-engineer-handbook-full.md#L2087)
- [M3·Bài7 — span Rewrite Query trong latency breakdown](llm-engineer-handbook-full.md#L8869)
- [M1·Capstone — routing CRAG agent](llm-engineer-handbook-full.md#L2975)

### 7. Grounding & citations

- [M1·Bài5 — Grounding](llm-engineer-handbook-full.md#L1818)
- [M1·Bài5 — Citations](llm-engineer-handbook-full.md#L1832)
- [M1·Bài7 — groundedness trong LLM-as-judge](llm-engineer-handbook-full.md#L2249)
- [M1·Bài7 — RAGAS faithfulness](llm-engineer-handbook-full.md#L2280)
- [M1·Capstone — guardrails + legal assistant](llm-engineer-handbook-full.md#L2998)
- [M3·Bài7 — hallucination spike playbook](llm-engineer-handbook-full.md#L9014)

### 8. RAG evaluation

- [M1·Bài7 — RAG Evaluation với RAGAS](llm-engineer-handbook-full.md#L2280)
- [M1·Bài7 — tạo test dataset tự động](llm-engineer-handbook-full.md#L2330)
- [M1·Capstone — RAGAS take-home](llm-engineer-handbook-full.md#L3079)
- [M3·Bài2 — Golden Dataset & regression gate](llm-engineer-handbook-full.md#L6258)
- [M3·Bài2 — 4 tầng scorer (rule / RAGAS / judge)](llm-engineer-handbook-full.md#L6358)
- [M3·Bài7 — faithfulness widget production](llm-engineer-handbook-full.md#L8923)

### 9. GraphRAG & agentic RAG

- [M1·Bài6 — giới hạn RAG truyền thống](llm-engineer-handbook-full.md#L1938)
- [M1·Bài6 — Self-RAG](llm-engineer-handbook-full.md#L1945)
- [M1·Bài6 — Corrective RAG (CRAG)](llm-engineer-handbook-full.md#L1977)
- [M1·Bài6 — LangGraph basics & retry loop](llm-engineer-handbook-full.md#L2129)
- [M1·Capstone — CRAG agent LangGraph](llm-engineer-handbook-full.md#L2871)
- [M2·Bài1 — Agentic RAG trên phổ Agent vs Pipeline](llm-engineer-handbook-full.md#L3488)

---

## 3. AI Agents

*Learn these to master AI Agents*

### 1. The agent loop

- [M2·Bài1 — 4 core components & planning loop](llm-engineer-handbook-full.md#L3200)
- [M2·Bài2 — State, Nodes, Edges](llm-engineer-handbook-full.md#L3509)
- [M2·Bài2 — Tool Execution Loop / ReAct](llm-engineer-handbook-full.md#L3597)
- [M2·Bài2 — loop termination & error recovery](llm-engineer-handbook-full.md#L3682)
- [M2·Bài2 — streaming quan sát agent](llm-engineer-handbook-full.md#L3656)
- [M3·Bài7 — phát hiện agent runaway loop (cost)](llm-engineer-handbook-full.md#L7254)

### 2. Tool design

- [M2·Bài4 — Tool Design Principles](llm-engineer-handbook-full.md#L4396)
- [M2·Bài4 — error handling & idempotency](llm-engineer-handbook-full.md#L4443)
- [M2·Bài4 — tool sprawl & 5-tool rule](llm-engineer-handbook-full.md#L4499)
- [M2·Bài4 — sandboxing & audit log](llm-engineer-handbook-full.md#L4598)
- [M2·Capstone — tools researcher/writer](llm-engineer-handbook-full.md#L5354)
- [M3·Bài6 — unit test tools trong CI](llm-engineer-handbook-full.md#L8385)

### 3. Workflows vs agents

- [M2·tổng quan — khi nào cần agent?](llm-engineer-handbook-full.md#L3131)
- [M2·Bài1 — Agent vs RAG pipeline](llm-engineer-handbook-full.md#L3486)
- [M2·Bài1 — khi KHÔNG dùng agent](llm-engineer-handbook-full.md#L3423)
- [M1·Bài6 — pipeline cố định vs decision points](llm-engineer-handbook-full.md#L1938)
- [M3·Bài1 — LLMOps vs pipeline tĩnh](llm-engineer-handbook-full.md#L6204)

### 4. ReAct & plan-and-execute

- [M2·Bài1 — ReAct paradigm](llm-engineer-handbook-full.md#L3361)
- [M2·Bài1 — Planning Agent](llm-engineer-handbook-full.md#L3344)
- [M2·Bài1 — so sánh 3 paradigms](llm-engineer-handbook-full.md#L3413)
- [M2·Bài2 — Plan/Act separation](llm-engineer-handbook-full.md#L3761)
- [M2·Capstone — Supervisor / planner node](llm-engineer-handbook-full.md#L5417)

### 5. Agent failure modes

- [M2·Bài1 — Agent Failure Modes](llm-engineer-handbook-full.md#L3433)
- [M2·Bài2 — repetition detection / infinite loop](llm-engineer-handbook-full.md#L3733)
- [M2·Bài2 — error recovery trả lỗi cho model](llm-engineer-handbook-full.md#L3712)
- [M2·Bài3 — Context Rot & agent drift](llm-engineer-handbook-full.md#L4164)
- [M3·Bài7 — cost spike do agent loop](llm-engineer-handbook-full.md#L8922)

### 6. State & checkpoints

- [M2·Bài2 — State: trái tim graph](llm-engineer-handbook-full.md#L3531)
- [M2·Bài2 — Checkpointer multi-turn](llm-engineer-handbook-full.md#L3812)
- [M2·Bài3 — hands-on vector memory + checkpointer](llm-engineer-handbook-full.md#L4244)
- [M2·Capstone — compile với checkpointer](llm-engineer-handbook-full.md#L5472)
- [M1·Bài6 — LangGraph state trong CRAG](llm-engineer-handbook-full.md#L1998)

### 7. Human-in-the-loop

- [M2·Bài2 — Human-in-the-Loop (HITL)](llm-engineer-handbook-full.md#L3846)
- [M2·Bài1 — tool có side-effect cần HITL](llm-engineer-handbook-full.md#L3221)
- [M2·Capstone — checkpointer + HITL](llm-engineer-handbook-full.md#L5472)
- [M2·Capstone tổng quan — HITL phê duyệt báo cáo](llm-engineer-handbook-full.md#L5263)

### 8. Multi-agent systems

- [M2·Bài6 — khi nào bắt buộc multi-agent](llm-engineer-handbook-full.md#L4992)
- [M2·Bài6 — 4 coordination patterns](llm-engineer-handbook-full.md#L5006)
- [M2·Bài6 — hands-on Supervisor (LangGraph)](llm-engineer-handbook-full.md#L5085)
- [M2·Bài6 — overhead & shared state](llm-engineer-handbook-full.md#L5217)
- [M2·Capstone — Vietnamese Research Assistant](llm-engineer-handbook-full.md#L5256)
- [M2·Bài8 — Workshop & Mock Interview thực chiến](llm-engineer-handbook-full.md#L5495)

### 9. MCP

- [M2·Bài1 — MCP & A2A overview](llm-engineer-handbook-full.md#L3454)
- [M2·Bài4 — MCP primitives & FastMCP server](llm-engineer-handbook-full.md#L4652)
- [M2·Bài4 — MCP client từ LangGraph](llm-engineer-handbook-full.md#L4698)
- [M2·Capstone — custom MCP server (news)](llm-engineer-handbook-full.md#L4674)
- [M2·mock — bảo mật MCP architecture](llm-engineer-handbook-full.md#L4743)

---

## 4. AI Evals & Security

*Learn these to master AI Evals & Security*

### 1. Eval datasets

- [M1·Bài7 — chuẩn bị test dataset RAG](llm-engineer-handbook-full.md#L2298)
- [M3·Bài2 — Golden Dataset (4 nguồn)](llm-engineer-handbook-full.md#L6258)
- [M3·Bài2 — cấu trúc YAML & slice](llm-engineer-handbook-full.md#L6296)
- [M3·Bài2 — anti-leakage & quản trị](llm-engineer-handbook-full.md#L6327)
- [M2·Bài5 — phân bổ 100-case test agent](llm-engineer-handbook-full.md#L4951)
- [M3·Bài7 — bổ sung case sau sự cố](llm-engineer-handbook-full.md#L8994)

### 2. LLM-as-judge

- [M1·Bài7 — LLM-as-Judge](llm-engineer-handbook-full.md#L2231)
- [M1·Bài7 — 6 loại bias judge](llm-engineer-handbook-full.md#L2264)
- [M2·Bài5 — E2E eval bằng LLM judge](llm-engineer-handbook-full.md#L4820)
- [M3·Bài2 — judge rubric tuyệt đối (`judge.py`)](llm-engineer-handbook-full.md#L6403)
- [M3·Bài2 — mock: xếp tầng 4 phương pháp eval](llm-engineer-handbook-full.md#L6740)

### 3. Judge calibration

- [M1·Bài7 — Calibration Drift & pin version](llm-engineer-handbook-full.md#L2271)
- [M1·Bài7 — cách giảm thiểu bias judge](llm-engineer-handbook-full.md#L2273)
- [M3·Bài2 — `JUDGE_MODEL` cố định](llm-engineer-handbook-full.md#L6412)
- [M3·Bài2 — `drop_tolerance` & near-boundary retry](llm-engineer-handbook-full.md#L6578)
- [M2·Bài5 — verbosity bias trong trajectory eval](llm-engineer-handbook-full.md#L4883)

### 4. Tracing & observability

- [M1·Bài7 — LangSmith setup](llm-engineer-handbook-full.md#L2441)
- [M1·Bài7 — LangFuse (self-hosted)](llm-engineer-handbook-full.md#L2449)
- [M2·Bài5 — Observability production](llm-engineer-handbook-full.md#L4889)
- [M2·Bài5 — trace cây vs trace phẳng](llm-engineer-handbook-full.md#L4906)
- [M3·Bài7 — 3 tầng Trace / Metric / Log](llm-engineer-handbook-full.md#L8714)
- [M3·Bài7 — Tail Sampling](llm-engineer-handbook-full.md#L8747)

### 5. Evals in CI

- [M2·Bài5 — CI/CD đa tầng cho agent](llm-engineer-handbook-full.md#L4957)
- [M3·Bài2 — PR Gate vs Nightly full eval](llm-engineer-handbook-full.md#L6585)
- [M3·Bài2 — workflow `eval-gate.yml`](llm-engineer-handbook-full.md#L6603)
- [M3·Bài6 — CI/CD cho LLM app (khác SW truyền thống)](llm-engineer-handbook-full.md#L8256)
- [M3·Bài6 — eval gate trên pull request](llm-engineer-handbook-full.md#L8407)
- [M3·Bài1 — smoke eval subset trên PR](llm-engineer-handbook-full.md#L6105)

### 6. Prompt injection

- [M1·Bài7 — Prompt Injection Defense](llm-engineer-handbook-full.md#L2350)
- [M1·Bài7 — mock: direct vs indirect injection](llm-engineer-handbook-full.md#L2497)
- [M3·Bài2 — slice `type: injection` trong Golden Set](llm-engineer-handbook-full.md#L6317)
- [M3·Bài2 — gate CI khi slice injection tụt điểm](llm-engineer-handbook-full.md#L6785)
- [M3·Bài7 — Playbook Jailbreak/Injection](llm-engineer-handbook-full.md#L9028)

### 7. The lethal trifecta

*Handbook không gọi đúng tên infographic; bộ ba thực tế: **untrusted input + retrieval/tools + quyền hành động**.*

- [M1·Bài7 — indirect injection qua RAG/tool](llm-engineer-handbook-full.md#L2497)
- [M2·Bài1 — tool side-effect & guardrail](llm-engineer-handbook-full.md#L3221)
- [M2·Bài4 — bề mặt tấn công khi LLM có quyền hành động](llm-engineer-handbook-full.md#L4598)
- [M2·Bài5 — adversarial case lừa gọi tool xóa data](llm-engineer-handbook-full.md#L4955)
- [M1·Capstone — guardrails integration](llm-engineer-handbook-full.md#L2998)

### 8. Guardrails

- [M1·Bài7 — Guardrails (input/output/PII)](llm-engineer-handbook-full.md#L2349)
- [M1·Capstone — guardrails trong legal assistant](llm-engineer-handbook-full.md#L2998)
- [M3·Bài1 — guardrail metrics trong LLMOps](llm-engineer-handbook-full.md#L6014)
- [M3·Bài7 — Guardrails at Scale / SPOF](llm-engineer-handbook-full.md#L8946)
- [M3·Bài7 — Fail-Open vs Fail-Closed](llm-engineer-handbook-full.md#L8972)
- [M3·Capstone — guardrail trong production system](llm-engineer-handbook-full.md#L9443)

### 9. Red teaming

- [M3·Bài2 — 10% câu tấn công trong Golden Set thiết kế](llm-engineer-handbook-full.md#L6715)
- [M3·Bài2 — slice injection trong dataset MVP](llm-engineer-handbook-full.md#L6734)
- [M3·Bài7 — Playbook 3: Jailbreak / Injection](llm-engineer-handbook-full.md#L9028)
- [M3·Bài7 — sau sự cố: Red-Teaming nội bộ](llm-engineer-handbook-full.md#L9040)
- [M3·Bài6 — smoke test có case nghiệp vụ thật](llm-engineer-handbook-full.md#L8505)

---

## 5. AI Production

*Learn these to master AI Production*

### 1. Backend & APIs

- [M1·Bài1 — Chat Completions](llm-engineer-handbook-full.md#L61)
- [M1·Bài1 — rate limits & API key rotation](llm-engineer-handbook-full.md#L168)
- [M1·Bài2 — Ollama REST & OpenAI-compatible](llm-engineer-handbook-full.md#L915)
- [M3·Bài4 — FastAPI patterns](llm-engineer-handbook-full.md#L7626)
- [M3·Bài4 — concurrency semaphore / backoff](llm-engineer-handbook-full.md#L7696)
- [M3·Bài5 — reverse proxy Nginx + HTTPS](llm-engineer-handbook-full.md#L7997)

### 2. Streaming

- [M1·Bài1 — Streaming API completions](llm-engineer-handbook-full.md#L154)
- [M2·Bài2 — stream LangGraph (`stream_mode`)](llm-engineer-handbook-full.md#L3656)
- [M3·Bài4 — SSE FastAPI](llm-engineer-handbook-full.md#L7628)
- [M3·Bài4 — hands-on RAG streaming + Docker](llm-engineer-handbook-full.md#L7743)
- [M3·Bài5 — Nginx `proxy_buffering off` cho SSE](llm-engineer-handbook-full.md#L7997)
- [M3·Bài7 — SSE giảm cảm nhận latency](llm-engineer-handbook-full.md#L8879)

### 3. Multi-tenancy

- [M1·Bài4 — metadata `tenant_id` trên vector search](llm-engineer-handbook-full.md#L1635)
- [M3·Bài3 — Hard Limit per User/Tenant](llm-engineer-handbook-full.md#L7192)
- [M3·Bài3 — mock Q3: budget vs hard limit](llm-engineer-handbook-full.md#L7339)
- [M3·Bài3 — Top Users/Tenants dashboard](llm-engineer-handbook-full.md#L7273)
- [M3·Bài7 — metric tag `user_tier`](llm-engineer-handbook-full.md#L8895)

### 4. CI/CD & deployment

- [M3·Bài6 — CI/CD for LLM Apps](llm-engineer-handbook-full.md#L8243)
- [M3·Bài6 — prompt lint + unit test + eval gate](llm-engineer-handbook-full.md#L8290)
- [M3·Bài6 — CD workflow & auto rollback](llm-engineer-handbook-full.md#L8541)
- [M3·Bài2 — eval gate tích hợp PR](llm-engineer-handbook-full.md#L6585)
- [M2·Bài5 — eval CI cho agent](llm-engineer-handbook-full.md#L4957)
- [M1·Capstone — deploy HF Spaces](llm-engineer-handbook-full.md#L3056)
- [M3·Bài4 — Containerisation & LLM Serving](llm-engineer-handbook-full.md#L7380)

### 5. Cloud platforms

- [M3·Bài5 — Cloud Landscape (GCE/Run/GKE/Vertex)](llm-engineer-handbook-full.md#L7872)
- [M3·Bài5 — Compute Engine hands-on](llm-engineer-handbook-full.md#L7906)
- [M3·Bài5 — Secret Manager + IAM](llm-engineer-handbook-full.md#L8117)
- [M3·Bài5 — firewall & SSL](llm-engineer-handbook-full.md#L8073)
- [M3·Bài5 — mock: GCE vs Cloud Run](llm-engineer-handbook-full.md#L8220)

### 6. Fine-tuning & LoRA

- [M1·Bài3 — Fine-tuning LoRA/QLoRA](llm-engineer-handbook-full.md#L1041)
- [M1·Bài3 — LoRA nguyên lý & hyperparams](llm-engineer-handbook-full.md#L1093)
- [M1·Bài3 — QLoRA & TRL SFTTrainer](llm-engineer-handbook-full.md#L1134)
- [M1·Bài3 — merge adapter & push Hub](llm-engineer-handbook-full.md#L1266)
- [M3·Bài1 — CT với model LoRA trong LLMOps](llm-engineer-handbook-full.md#L6087)
- [M3·Capstone — vị trí LoRA trong production arc](llm-engineer-handbook-full.md#L9317)

### 7. Quantization

- [M1·Bài2 — Quantization (GGUF/AWQ/GPTQ)](llm-engineer-handbook-full.md#L827)
- [M1·Bài2 — chọn setup local + quantization](llm-engineer-handbook-full.md#L999)
- [M1·Bài3 — BitsAndBytes trong QLoRA](llm-engineer-handbook-full.md#L1204)
- [M3·Bài4 — CUDA runtime image cho serving](llm-engineer-handbook-full.md#L7468)
- [M1·mock interview quantization](llm-engineer-handbook-full.md#L1035)

### 8. KV cache & inference

- [M1·Bài2 — KV-cache & FlashAttention (attention cost)](llm-engineer-handbook-full.md#L554)
- [M3·Bài4 — PagedAttention & KV-Cache](llm-engineer-handbook-full.md#L7505)
- [M3·Bài4 — Continuous Batching](llm-engineer-handbook-full.md#L7537)
- [M3·Bài4 — tham số throughput vs latency vLLM](llm-engineer-handbook-full.md#L7589)
- [M3·Bài3 — Prompt Caching = KV ở provider](llm-engineer-handbook-full.md#L7285)
- [M3·Bài3 — prefill vs decoding (bandwidth-bound)](llm-engineer-handbook-full.md#L7243)

### 9. Self-host vs API

- [M1·Bài2 — tóm tắt: Ollama vs vLLM/TGI](llm-engineer-handbook-full.md#L999)
- [M1·Bài2 — Ollama cho dev local](llm-engineer-handbook-full.md#L901)
- [M3·Bài4 — ma trận Serving Stack](llm-engineer-handbook-full.md#L7600)
- [M3·Bài4 — chạy vLLM OpenAI-compatible](llm-engineer-handbook-full.md#L7557)
- [M3·Bài4 — mock: khi nào self-host vLLM](llm-engineer-handbook-full.md#L7816)
- [M3·Bài7 — provider fallback khi outage](llm-engineer-handbook-full.md#L9044)