# Tổng quan Module II — AI Agent
Module II chuyển từ "LLM trả lời câu hỏi" sang "LLM tự hành động": xây dựng agent có khả năng lập kế hoạch, gọi tool, ghi nhớ ngữ cảnh qua nhiều lượt, phối hợp với agent khác, và được đánh giá/giám sát trong production. Module dùng **LangGraph** làm framework chính xuyên suốt.
## Lộ trình học
```mermaid
graph LR
    A[What Is an Agent?] --> B[LangGraph Basics]
    B --> C[Memory & Context]
    B --> D[Tool Design & MCP]
    C --> E[Agent Evaluation]
    D --> E
    E --> F[Multi-Agent Systems]
    F --> G[Capstone Project]
    G --> H[Workshop + Mock Interview]
```
### Danh sách bài học
| # | Bài | Chủ đề chính |
| --- | --- | --- |
| 1 | What Is an AI Agent? | Định nghĩa, core components, agent paradigms, landscape 2026 |
| 2 | Building Agents với LangGraph | State, Nodes, Edges, tool execution loop, HITL |
| 3 | Agent Memory & Context Engineering | Memory types, management strategies, context compression |
| 4 | Agentic Tool Design & Integration | Tool design, tool selection, security, MCP |
| 5 | Agent Evaluation & Observability | Eval dimensions, methodologies, LangSmith/LangFuse |
| 6 | Multi-Agent Systems | Patterns, framework comparison, hands-on |
| 7 | Capstone: Vietnamese Research Assistant | Planner/Researcher/Analyzer/Writer, custom MCP server |
| 8 | Workshop + Mock Interview | Capstone showcase, guest speaker |
## Framework tư duy: Khi nào cần Agent?
```mermaid
graph TD
    Q{Vấn đề của bạn?} --> A[Task cố định, 1 lượt gọi LLM<br/>đủ để giải quyết]
    Q --> B[Cần model tự quyết định<br/>bước tiếp theo / gọi tool]
    Q --> C[Cần nhiều bước reasoning,<br/>quan sát kết quả rồi điều chỉnh]
    A --> SINGLE[→ Single LLM call / RAG<br/>xem Module I]
    B --> AGENT[→ Agent với tool calling]
    C --> LOOP[→ ReAct / Planning agent]
    AGENT --> MULTI{Task quá lớn<br/>cho 1 agent?}
    LOOP --> MULTI
    MULTI -->|Có| MA[→ Multi-Agent System]
    MULTI -->|Không| SINGLE_AGENT[→ Single Agent đủ dùng]
```
Agent không phải lúc nào cũng là câu trả lời đúng. Nếu task có thể giải quyết bằng một lời gọi LLM cố định (không cần model tự quyết định bước tiếp theo), đừng dùng agent - độ trễ cao hơn, chi phí cao hơn, và khó debug hơn nhiều so với pipeline tuyến tính.
## Phụ thuộc từ Module I
Module II xây dựng trực tiếp trên nền tảng Module I:
- **RAG Pipeline** và **Vector DB** trở thành một **tool** mà agent có thể gọi, thay vì một pipeline cố định.
- **Function Calling** là nền tảng của tool calling trong agent.
- **Evaluation & Guardrails** mở rộng sang đánh giá cả **trajectory** (chuỗi hành động), không chỉ output cuối.
- Capstone của Module II (Vietnamese Research Assistant) tái sử dụng vector store từ capstone Module I (Vietnamese Legal Assistant) như một retrieval tool cho agent Researcher.
# Bài 1: What Is an AI Agent?
## Tổng quan
Bài này xây dựng nền tảng khái niệm cho toàn bộ Module II: agent là gì, khác gì với một lời gọi LLM đơn thuần hay một RAG pipeline cố định, các thành phần cấu thành nên một agent, cách cấu trúc system prompt cho agent phức tạp, và bức tranh landscape framework/protocol năm 2026.
## 1. Định nghĩa & Sự tiến hoá

### Agent là gì?
Một **AI agent** là một hệ thống dùng LLM làm bộ não trung tâm để **tự quyết định** chuỗi hành động cần thực hiện nhằm đạt mục tiêu, thay vì đi theo một luồng xử lý cố định do lập trình viên viết sẵn.

Điểm khác biệt cốt lõi so với pipeline truyền thống: **ai quyết định bước tiếp theo**.

| Tiêu chí | Pipeline cố định (vd: RAG cơ bản ở Module I) | Agent |
| :--- | :--- | :--- |
| **Quyền quyết định** | Lập trình viên định nghĩa trước: retrieve → generate | LLM tự quyết định: cần tool nào, gọi mấy lần, khi nào dừng |
| **Số bước** | Cố định | Động, phụ thuộc vào kết quả quan sát trung gian |
| **Khả năng phục hồi lỗi** | Kém: nếu retrieve rỗng, generate vẫn chạy | Linh hoạt: có thể quan sát lỗi (observation) và thử cách khác |

> [!NOTE]
> **RAG có phải là Agent không?**
> - **RAG cơ bản (Retrieve → Generate):** **KHÔNG PHẢI** agent. Luồng đi hoàn toàn tuyến tính do code quyết định, không có quyền tự quyết.
> - **Agentic RAG (Module I, Bài 6):** **CÓ TÍNH AGENT**. Model tự quyết định: *"Có cần retrieve không?", "Đoạn trích này có đủ chất lượng không?", "Cần search web bổ sung không?"*.
> - **Ranh giới:** Đây là một phổ liên tục (**Spectrum**), không phải nhị phân:  
>   `Chatbot đơn giản` $\rightarrow$ `RAG cố định` $\rightarrow$ `Agentic RAG` $\rightarrow$ `Full Autonomous Agent`.

### Ví dụ Agent trong thực tế

| Loại Agent | Đại diện tiêu biểu | Cơ chế hoạt động | Điểm chung & Khác biệt |
| :--- | :--- | :--- | :--- |
| **Coding Agent** | Claude Code, Cursor, Copilot Workspace | Đọc codebase → Phân tích lỗi → Sửa file → Chạy test → Tự sửa tiếp nếu test fail | Chung: Đều có Brain + Tools + Memory + Planning Loop.<br/>Khác: Dùng ReAct loop sâu, tự phục hồi lỗi dựa trên feedback từ terminal. |
| **Research Agent** | Gemini Deep Research, ChatGPT Pro | Nhận câu hỏi nghiên cứu → Lập kế hoạch → Search web/arXiv → Đọc paper → Tổng hợp báo cáo | Khác: Kết hợp Planning + ReAct đa chặng, xử lý ngữ cảnh dài, tổng hợp tri thức đa nguồn. |
| **Support Agent** | Trợ lý CSKH doanh nghiệp | Nhận query → Tra cứu CRM → Kiểm tra policy đổi trả → Trả lời hoặc escalate nhân viên | Khác: Ưu tiên phân loại nhanh, tra cứu CRM, kiểm tra chính sách (Reflex & Simple Routing). |

### Sự tiến hoá (2020 – 2026)
```mermaid
graph LR
    A[2020-2022<br/>Prompt engineering<br/>1 lời gọi, output cố định] --> B[2023<br/>ReAct, Chain-of-Thought<br/>Reasoning + Action]
    B --> C[2024<br/>Function calling chuẩn hoá<br/>LangChain, AutoGPT]
    C --> D[2025<br/>Graph-based orchestration<br/>LangGraph, CrewAI, OpenAI Agents SDK]
    D --> E[2026<br/>Protocol chuẩn hoá<br/>MCP, A2A, Multi-agent phổ biến]
```

> [!IMPORTANT]
> **Xu hướng phát triển 2026:**
> - Đi từ *"Gọi LLM 1 lần"* $\rightarrow$ *"Agent tự quyết chuỗi hành động"* $\rightarrow$ *"Nhiều Agent phối hợp qua protocol chuẩn hoá"*.
> - **MCP (Model Context Protocol):** Chuẩn hoá giao tiếp giữa **Agent $\leftrightarrow$ Tool / Data Source** (giải quyết bài toán tích hợp $N \times M$).
> - **Agent2Agent (A2A):** Chuẩn hoá giao tiếp giữa **Agent $\leftrightarrow$ Agent**, cho phép phân chia nhiệm vụ cho các agent chuyên biệt (đào sâu tại [Bài 6: Multi-Agent Systems](https://handbook.yourclassacademy.com/llm-engineer/module-2/06-multi-agent/)).

---

## 2. Core Components

Mọi agent, dù dùng framework nào, đều gồm 4 thành phần cốt lõi:

```mermaid
graph TD
    subgraph Agent
        BRAIN[LLM Brain<br/>Reasoning + Decision making]
        TOOLS[Tools<br/>Function calling, APIs, RAG]
        MEMORY[Memory<br/>Short-term + Long-term]
        PLAN[Planning Loop<br/>Observe → Think → Act]
    end
    BRAIN <--> TOOLS
    BRAIN <--> MEMORY
    BRAIN --> PLAN
    PLAN --> BRAIN
```

| Thành phần | Bản chất & Vai trò | Phân loại & Ví dụ | Quyết định kỹ thuật / Lưu ý |
| :--- | :--- | :--- | :--- |
| **LLM Brain** | Bộ não nhận observation $\rightarrow$ suy luận $\rightarrow$ chọn action tiếp theo | GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro | **Chọn model theo độ khó task:**<br/>- Task đơn giản (1–2 tool, logic rõ): dùng `GPT-4o-mini`, `Claude 3.5 Haiku`.<br/>- Task phức tạp (nhiều tool, reasoning dài): dùng `GPT-4o`, `Claude 3.5 Sonnet`.<br/>- Task cực phức tạp (multi-step, mơ hồ): dùng flagship reasoning model. |
| **Tools** | Cầu nối với thế giới bên ngoài, giúp agent hành động được | - *Information Retrieval:* Web search, RAG, SQL query.<br/>- *Action / Side effect:* Send email, tạo file, gọi API ghi.<br/>- *Computation:* Python code execution, calculator.<br/>- *Communication:* A2A delegate agent khác. | Agent không có tool = Chatbot đơn thuần. Tool có side effect phá huỷ dữ liệu **bắt buộc phải có guardrail** hoặc Human-in-the-loop. |
| **Memory** | Giữ ngữ cảnh qua nhiều bước hoặc nhiều phiên | - *Short-term:* Conversation history, scratchpad (mất khi kết thúc session).<br/>- *Long-term:* Vector store lưu knowledge, user preferences (persist giữa các session). | Chi tiết quản lý memory và context compression tại Bài 3. |
| **Planning Loop** | Vòng lặp: Observe $\rightarrow$ Think $\rightarrow$ Act $\rightarrow$ Observe... | ReAct loop, task decomposition, reflection | Quyết định khi nào dừng lại (đạt mục tiêu, đạt max steps hoặc gặp lỗi không thể recover). |

> [!TIP]
> **Hệ quả khi thiếu một thành phần (The Missing Component Matrix):**
> - **Thiếu Tools:** Chỉ trò chuyện, không tác động được thế giới bên ngoài (Chatbot thuần).
> - **Thiếu Memory:** Mỗi lượt là một lần bắt đầu lại từ đầu, không duy trì được trạng thái (Stateless API call).
> - **Thiếu Planning Loop:** Chỉ là script tự động hóa tuần tự cố định, mất khả năng tự thích nghi khi gặp lỗi (Rule engine / Pipeline).
> - **Thiếu LLM Brain:** Chỉ là luồng if-else tĩnh (Hardcoded automation).

### Function Calling: Cơ chế đứng sau Tools
Cần hiểu rõ: **LLM không tự động thực thi tool trực tiếp**.
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant LLM as LLM Brain
    participant Engine as Runtime Code
    participant Tool as Tool / API Bên ngoài

    User->>LLM: "Giá VNM hôm nay thế nào?"
    LLM-->>Engine: Output JSON Tool Call: get_stock_price({"ticker": "VNM"})
    Engine->>Tool: Thực thi hàm Python / gọi API thật
    Tool-->>Engine: Trả về kết quả: "68,500 VND (+1.2%)"
    Engine->>LLM: Gửi Observation: {"role": "tool", "content": "68,500 VND"}
    LLM-->>User: "Cổ phiếu VNM hiện đang giao dịch ở mức 68,500 VND (+1.2%)."
```
LLM chỉ output JSON mô tả nó muốn gọi tool nào cùng với arguments. Mã runtime của ứng dụng nhận JSON, gọi hàm thật và nạp kết quả ngược lại context cho LLM suy luận tiếp.

---

## 3. System Prompt: Cấu trúc & Cách lắp ráp

System prompt là nơi cấu hình "LLM Brain" - agent càng phức tạp, system prompt càng cần được **lắp ráp có cấu trúc (modular)** thay vì viết tay một đoạn văn dài.

### 6 tầng của một system prompt chuẩn
| Tầng | Câu hỏi cốt lõi | Ví dụ minh họa |
| :--- | :--- | :--- |
| **1. Identity** | Agent là ai? Đóng vai trò gì? | `"Bạn là trợ lý kỹ sư LLM cao cấp chuyên về..."` |
| **2. Constraints** | Luôn làm gì / Tuyệt đối không làm gì? | `"Không bao giờ thực thi lệnh phá huỷ dữ liệu mà chưa có xác nhận từ người dùng"` |
| **3. Capabilities** | Có những công cụ nào trong tay? | Danh sách mô tả và JSON Schema của các tools khả dụng |
| **4. Context** | Môi trường runtime hiện tại là gì? | Thư mục làm việc hiện tại, git branch, hệ điều hành, ngày giờ thực tế |
| **5. Behavior** | Phong cách giao tiếp và ứng xử ra sao? | Tone giọng, độ dài câu trả lời, phong cách tư duy (ngắn gọn, trực diện) |
| **6. Knowledge** | Kiến thức chuyên môn hoặc tài liệu hỗ trợ? | Domain instructions, skill context, bộ quy tắc riêng của dự án |

### Nguyên tắc lắp ráp động (Assemble System Prompt)
Tránh anti-pattern nhồi nhét tất cả tool và toàn bộ memory vào một prompt cứng. Thay vào đó, hãy lắp ráp động theo runtime và task:

```python
def assemble_system_prompt(agent_config: dict, task: str, environment: dict) -> str:
    """Lắp ráp system prompt động theo ngữ cảnh và tác vụ hiện tại."""
    sections = []
    
    # 1 & 2: Tầng bất biến (Identity & Constraints)
    sections.append(agent_config["identity"])
    sections.append(agent_config["constraints"])
    
    # 3: Tầng Capabilities - lọc động các tool liên quan đến task (JIT Tool Selection)
    relevant_tools = select_tools(task, agent_config["tools"])
    sections.append(format_tools(relevant_tools))
    
    # 4: Tầng Context - nạp runtime environment hiện tại
    sections.append(format_environment(environment))
    
    # 5 & 6: Tầng Behavior & Knowledge (tính cách, domain rules)
    if agent_config.get("soul"):
        sections.append(agent_config["soul"])
        
    return "\n\n".join(sections)
```

### AGENTS.md vs SOUL.md: Tách "làm gì" khỏi "là ai"
Với agent cá nhân hoá dài hạn, việc tách biệt hai file cấu hình mang lại lợi ích bảo trì vượt trội:

| File | Bản chất | Ai sở hữu? | Ví dụ nội dung |
| :--- | :--- | :--- | :--- |
| **`AGENTS.md`** | **Vận hành (Operational):** Quy tắc logic, bảo mật, cách chọn công cụ | Developer / DevOps | `"Dùng tool search cho câu hỏi thời sự. Luôn xác nhận trước khi drop database."` |
| **`SOUL.md`** | **Tính cách (Personality):** Tone giọng, thái độ, phong cách tương tác | End-user / Product Designer | `"Trả lời ngắn gọn, thẳng thắn. Dùng ví dụ trực quan thay vì lý thuyết suông."` |

```markdown
# AGENTS.md (vận hành - developer sở hữu)
## Quy tắc công cụ
- Dùng `search_vietnamese_news` cho câu hỏi thời sự
- Luôn xác nhận trước khi gọi tool có side effect (xóa, gửi email)

# SOUL.md (tính cách - user tuỳ chỉnh)
## Phong cách giao tiếp
- Trả lời ngắn gọn, đi thẳng vào trọng tâm
- Dùng ví dụ code cụ thể thay vì giải thích trừu tượng
```

> [!NOTE]
> **Khi nào cần tách?**
> - Với agent dùng một lần hoặc script task-specific đơn giản: 1 prompt duy nhất là đủ.
> - Cần tách `AGENTS.md` / `SOUL.md` khi xây dựng trợ lý AI lâu dài cho nhiều người dùng khác nhau, hoặc khi đội ngũ kỹ thuật và đội ngũ phát triển sản phẩm/nội dung làm việc độc lập.

---

## 4. Agent Paradigms

```mermaid
graph TD
    A[Agent Paradigms] --> B[Reflex Agent<br/>Phản xạ tức thì, 1 bước]
    A --> C[Planning Agent<br/>Lập kế hoạch toàn bộ trước khi chạy]
    A --> D[ReAct Agent<br/>Xen kẽ Thought - Action - Observation]
```

### 1. Reflex Agent (Phản xạ tức thì)
Phản ứng trực tiếp với input hiện tại, không có bộ nhớ lịch sử, không lập kế hoạch nhiều bước.
```python
def reflex_agent(user_input: str) -> str:
    # Map input → action trực tiếp, không suy luận nhiều bước
    if "thời tiết" in user_input:
        return get_weather()
    if "giá vàng" in user_input:
        return get_gold_price()
    return llm_respond(user_input)
```
- **Ưu điểm:** Latency cực thấp, chi phí rẻ, xác định tốt.
- **Phù hợp:** FAQ bot, simple lookup, phân loại ticket 1 bước.
- **Hạn chế:** Bó tay trước các task cần chuỗi hành động phối hợp.

### 2. Planning Agent (Lập kế hoạch trước)
Trước khi hành động, agent gọi LLM để **lập kế hoạch toàn bộ** chuỗi hành động cần làm, sau đó lần lượt thực thi từng bước theo danh sách.
```python
PLAN_PROMPT = """Nhiệm vụ: {task}
Hãy lập kế hoạch chi tiết các bước cần thực hiện theo thứ tự logic.
Trả về danh sách các bước cụ thể."""

# LLM output kế hoạch:
# 1. Tìm kiếm thông tin doanh nghiệp qua search API
# 2. Thu thập báo cáo tài chính 3 quý gần nhất
# 3. So sánh các chỉ số P/E, ROE với đối thủ
# 4. Viết báo cáo tổng hợp
```
- **Ưu điểm:** Có cái nhìn tổng thể, quản lý tốt các chuỗi công việc dài có cấu trúc định trước.
- **Phù hợp:** Research agent, tổng hợp báo cáo tài chính, lập dàn ý tài liệu.
- **Hạn chế:** Kém linh hoạt khi kết quả của một bước làm thay đổi hoàn toàn hướng đi tiếp theo.

### 3. ReAct (Reasoning + Acting)
Mô hình xen kẽ liên tục giữa **Suy nghĩ (Thought)** $\rightarrow$ **Hành động (Action)** $\rightarrow$ **Quan sát (Observation)**. Mỗi bước được quyết định dựa trên kết quả thực tế của bước ngay trước đó.

```text
Thought: Cần biết giá cổ phiếu VNM hôm nay để trả lời câu hỏi.
Action: get_stock_price("VNM")
Observation: VNM: 68,500 VNĐ (+1.2%)
Thought: Đã có giá. Giờ cần biết vốn hoá thị trường để so sánh.
Action: get_market_cap("VNM")
Observation: Vốn hoá: 142,000 tỷ VNĐ
Thought: Đã đủ thông tin để trả lời câu hỏi.
Final Answer: Cổ phiếu VNM hôm nay giao dịch ở mức 68,500 VNĐ (+1.2%), vốn hoá đạt 142,000 tỷ VNĐ.
```

**Cơ chế cài đặt ReAct Loop chuẩn:**
```python
from openai import OpenAI

client = OpenAI()

REACT_SYSTEM_PROMPT = """Bạn giải quyết task bằng vòng lặp Thought/Action/Observation.
Sau mỗi Observation, quyết định: cần Action tiếp theo, hay đã đủ để đưa Final Answer.
Không lập kế hoạch trước - suy nghĩ từng bước dựa trên thông tin quan sát được."""

def react_loop(task: str, tools: dict, max_steps: int = 6):
    messages = [
        {"role": "system", "content": REACT_SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    for step in range(max_steps):
        response = client.chat.completions.create(
            model="gpt-4o-mini", messages=messages, tools=tools["schema"]
        )
        msg = response.choices[0].message
        
        # Nếu model quyết định gọi tool
        if msg.tool_calls:
            messages.append(msg)
            for call in msg.tool_calls:
                result = tools["execute"](call)
                messages.append({
                    "role": "tool", 
                    "tool_call_id": call.id, 
                    "content": str(result)
                })
        else:
            # Không gọi tool nữa → Đã có Final Answer
            return msg.content
            
    return "Lỗi: Vượt quá số bước tối đa cho phép (max_steps)."
```

### So sánh 3 Paradigms
| Đặc điểm | Reflex Agent | Planning Agent | ReAct Agent |
| :--- | :--- | :--- | :--- |
| **Nhớ ngữ cảnh nhiều bước** | Không | Có | Có |
| **Lập kế hoạch trước** | Không | Có (toàn bộ trước khi chạy) | Không (từng bước thích ứng) |
| **Số lượt gọi LLM** | 1 lần duy nhất | 1 lần lập plan + $N$ lần thực thi | Động theo số bước ($1 \dots \text{max\_steps}$) |
| **Tình huống lý tưởng** | Task đơn giản, lookup 1 bước | Task cấu trúc rõ, nghiên cứu độc lập | Task nhiều biến động, debug code, tra cứu đa chặng |

---

## 5. Decision Heuristics: Khi nào DÙNG và KHÔNG DÙNG Agent?

> [!WARNING]
> **Khi nào KHÔNG NÊN dùng Agent?**
> 1. **Tác vụ mang tính xác định (Deterministic):** Cùng input luôn cho cùng output $\rightarrow$ Dùng code truyền thống hoặc hàm if-else/regex.
> 2. **Yêu cầu độ trễ cực thấp (Ultra-low Latency < 200ms):** Vòng lặp Agent gọi LLM nhiều lần tốn từ 2 – 5 giây trở lên.
> 3. **Không cần suy luận (ETL / Data Transformation):** Chuyển đổi dữ liệu batch processing nên viết script thông thường.
> 4. **Ngân sách token eo hẹp:** 1 agent run có thể ngốn gấp 5 – 10 lần token so với 1 lời gọi LLM đơn lẻ.
> 5. **Không chấp nhận rủi ro phi xác định:** Agent có thể chọn các đường đi khác nhau qua từng lần chạy.

### Các dạng lỗi thường gặp của Agent (Agent Failure Modes)
| Dạng lỗi | Biểu hiện thực tế | Biện pháp phòng tránh & Xử lý |
| :--- | :--- | :--- |
| **Infinite Loop** | Agent gọi tool lặp đi lặp lại vô tận mà không dừng | Đặt giới hạn `max_steps` cứng + tích hợp cơ chế phát hiện lặp trạng thái (loop detection). |
| **Wrong Tool** | Chọn sai tool cho tác vụ hoặc hiểu nhầm mục đích tool | Thiết kế Tool Schema rõ ràng, mô tả rành mạch input/output, giảm thiểu trùng lặp ngữ nghĩa. |
| **Hallucinated Arguments** | Bịa ra tham số không có trong schema khi gọi tool | Ép buộc JSON validation (Pydantic), kiểm tra kiểu dữ liệu trước khi thực thi hàm. |
| **Goal Drift** | Ban đầu làm đúng, sau vài bước bị chệch khỏi mục tiêu gốc | Nhắc lại mục tiêu chính trong prompt sau mỗi observation; giữ prompt constraints chặt chẽ. |
| **Premature Stop** | Dừng quá sớm và trả lời kết quả khi chưa thu thập đủ dữ liệu | Chỉ định trong prompt: *"Chỉ đưa ra câu trả lời cuối cùng khi đã kiểm chứng đầy đủ thông tin"*. |

---

## 6. Landscape Frameworks & Protocols 2026

### Bảng so sánh các Agent Frameworks
| Framework | Điểm mạnh | Điểm yếu | Phù hợp nhất cho |
| :--- | :--- | :--- | :--- |
| **LangGraph** | Kiểm soát chi tiết luồng (state graph tường minh), debug tốt, sẵn sàng cho production | Đường cong học tập cao hơn | Ứng dụng production đòi hỏi luồng rẽ nhánh, quản lý state và rollback phức tạp |
| **CrewAI** | API cấp cao, trực quan, phân chia role trong team dễ dàng | Ít linh hoạt khi cần can thiệp sâu vào state graph | Làm prototype nhanh, các luồng phối hợp team agent cơ bản |
| **AutoGen** | Rất mạnh về cơ chế thảo luận đa chiều tự do (conversational) | Kém cấu trúc, khó kiểm soát chặt chẽ trong production | Môi trường nghiên cứu, bài toán mô phỏng xã hội agent |
| **OpenAI Agents SDK** | Đơn giản, tích hợp mượt mà với mô hình của OpenAI | Bị khóa chặt (vendor lock-in) vào hệ sinh thái OpenAI | Các dự án chỉ sử dụng duy nhất mô hình OpenAI |

### MCP (Model Context Protocol) & A2A: Chuẩn hoá kết nối
- **Trước khi có MCP ($N \times M$ Integration):** 3 Agent kết nối với 5 Tools đòi hỏi phải viết $3 \times 5 = 15$ bản mã tích hợp riêng lẻ.
- **Khi có MCP ($N + M$ Architecture):** Mỗi công cụ chỉ cần viết 1 lần dưới dạng **MCP Server**; mỗi agent chỉ cần hỗ trợ **MCP Client**. Tổng số tích hợp giảm xuống $3 + 5 = 8$.

```mermaid
graph LR
    subgraph "Trước MCP: N x M Integration"
        A1[Agent 1] --> T1[Tool 1]
        A1 --> T2[Tool 2]
        A2[Agent 2] --> T1
        A2 --> T2
    end
    subgraph "Với MCP: Kiến trúc Client - Server (N + M)"
        AG1[Agent 1] --> MCP((MCP Protocol))
        AG2[Agent 2] --> MCP
        MCP --> S1[MCP Server: Database]
        MCP --> S2[MCP Server: Search Engine]
        MCP --> S3[MCP Server: File System]
    end
```

**3 Primitives cốt lõi của MCP:**
1. **Tools:** Các hàm/chức năng mà agent có thể yêu cầu thực thi (ví dụ: query database, tính toán, gửi request).
2. **Resources:** Các nguồn dữ liệu mà agent có thể đọc (nội dung file, schema CSDL, application logs).
3. **Prompts:** Các prompt template được server cung cấp sẵn cho client.

---

## 7. Góc Mock Interview: Ôn luyện phỏng vấn tuyển dụng

Dưới đây là bộ câu hỏi phỏng vấn thực tế trích xuất từ slide bài giảng giúp bạn tự tin trước nhà tuyển dụng:

### Nhóm 1: Khái niệm cốt lõi (Agent vs Pipeline)
> **Q1: Phân biệt AI Agent và RAG pipeline cố định. Ranh giới nằm ở đâu? Agentic RAG thuộc phía nào?**  
> *Gợi ý trả lời:* Ranh giới cốt lõi nằm ở **quyền tự quyết định hành động tiếp theo**. RAG truyền thống là pipeline tuyến tính do code cố định (Retrieve $\rightarrow$ Generate). Agent dùng LLM làm não tự quyết định gọi tool nào, gọi bao nhiêu lần và khi nào dừng. Agentic RAG nằm ở giữa phổ (spectrum) vì nó đã có các decision points (như tự đánh giá chất lượng chunk, quyết định truy vấn lại).
> 
> **Q2: Nêu 4 thành phần cốt lõi của một Agent. Nếu thiếu Tools thì agent bị giới hạn ra sao?**  
> *Gợi ý trả lời:* 4 thành phần gồm LLM Brain, Tools, Memory, Planning Loop. Nếu thiếu Tools, agent trở thành một Chatbot thuần túy — chỉ có thể giao tiếp trao đổi text mà không thể tương tác hay tạo ra tác động tới môi trường bên ngoài.
> 
> **Q3: Tại sao cần lắp ráp System Prompt từ 6 tầng thay vì viết 1 đoạn văn dài?**  
> *Gợi ý trả lời:* Viết một đoạn văn dài gây khó bảo trì, lãng phí token context window và không thể linh hoạt theo runtime. Việc tách thành 6 tầng (Identity, Constraints, Capabilities, Context, Behavior, Knowledge) giúp module hóa: có thể dùng JIT Tool Selection chỉ nạp tool cần thiết, nạp đúng thông tin runtime và dễ dàng tinh chỉnh từng phần độc lập.

### Nhóm 2: Paradigms & Chiến lược lựa chọn
> **Q4: So sánh Planning Agent và ReAct Agent. Khi nào Planning Agent gặp bất lợi?**  
> *Gợi ý trả lời:* Planning Agent lập kế hoạch toàn bộ ngay từ đầu, phù hợp với các tác vụ có cấu trúc rõ ràng và các bước tương đối độc lập. Điểm bất lợi chí mạng của Planning Agent là khi một bước trung gian cho ra kết quả bất ngờ làm thay đổi toàn bộ hướng đi tiếp theo — lúc này kế hoạch lập sẵn trở nên vô dụng. Ngược lại, ReAct suy nghĩ và hành động thích ứng qua từng bước một.
> 
> **Q5: Khi nào KHÔNG NÊN sử dụng AI Agent trong thực tế?**  
> *Gợi ý trả lời:* Không nên dùng khi tác vụ hoàn toàn mang tính xác định (deterministic), khi hệ thống yêu cầu độ trễ cực thấp (< 200ms), khi tác vụ chỉ là xử lý dữ liệu thông thường (ETL) hoặc khi bài toán không chấp nhận tính phi xác định của LLM.

### Nhóm 3: Frameworks & Protocols
> **Q6: MCP giải quyết bài toán gì và vì sao lại trở thành chuẩn công nghiệp năm 2026?**  
> *Gợi ý trả lời:* MCP giải quyết bài toán bùng nổ tích hợp $N \times M$ giữa các Agent và các Tool/Data source. Bằng cách tách biệt thành kiến trúc Client - Server với giao thức chuẩn hóa (Tools, Resources, Prompts), số lượng tích hợp giảm xuống còn $N + M$, giúp việc mở rộng hệ sinh thái công cụ trở nên cực kỳ tinh gọn.
# Bài 2: Building Agents với LangGraph
## Tổng quan
Bài này trang bị kỹ năng xây dựng agent bằng LangGraph: biểu diễn agent như một state graph, xây dựng tool execution loop, biết khi nào dừng và phục hồi khi tool lỗi, tách biệt lập kế hoạch khỏi hành động, giữ trạng thái qua nhiều lượt hội thoại, và chèn con người vào vòng lặp khi cần phê duyệt hành động nhạy cảm.
## 1. State, Nodes, Edges

LangGraph biểu diễn agent như một **đồ thị có hướng (Directed State Graph)**: mỗi bước xử lý là một **Node**, luồng di chuyển giữa các bước là **Edge**, và toàn bộ dữ liệu được chia sẻ xuyên suốt qua các node là **State**.

```mermaid
graph LR
    START((START)) --> AGENT[Agent Node]
    AGENT -->|có tool_calls| TOOLS[Tool Node]
    AGENT -->|không có tool_calls| END((END))
    TOOLS --> AGENT
```

### Mental Model: LangGraph là gì?
- **Giống một Finite State Machine (FSM):** Mỗi node là một trạng thái xử lý logic; mỗi edge là điều kiện chuyển tiếp trạng thái (transition).
- **Giống một Workflow Engine (như Airflow/Prefect):** Nhưng được thiết kế chuyên biệt cho LLM với các chu trình lặp (cycles), rẽ nhánh động (conditional edges) dựa trên kết quả suy luận.
- **Không phải DAG cứng nhắc:** Cho phép vòng lặp lặp đi lặp lại (ví dụ chu trình ReAct `agent → tools → agent`).

> [!TIP]
> **Khi nào dùng LangGraph vs Code thuần (While loop)?**
> - **Dùng Code thuần (While loop + If/Else):** Khi agent đơn giản (< 3 tools), luồng tuyến tính, không cần lưu lịch sử session, không cần Human-in-the-loop (HITL).
> - **Bắt buộc dùng LangGraph:** Khi cần quản lý State phức tạp, retry loop nhiều tầng, lưu Checkpointer (lưu phiên vào Postgres/SQLite), ngắt quãng chờ người duyệt (HITL interrupt), streaming token/events hoặc mở rộng sang Multi-Agent sub-graphs.

### 1. State: Trái tim dữ liệu của Graph
State là một `TypedDict` (hoặc Pydantic model) mô tả schema dữ liệu mà tất cả các node trong đồ thị cùng đọc và cập nhật. Không bao giờ truyền data trực tiếp giữa Node A và Node B — **mọi trao đổi đều thông qua State**.

```python
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    # Dùng Annotated + add_messages để APPEND tin nhắn mới thay vì ghi đè (overwrite)
    messages: Annotated[list, add_messages]
    step_count: int
```

> [!NOTE]
> **`Annotated[list, add_messages]` hoạt động ra sao?**
> Mặc định trong LangGraph, khi một node trả về `{"messages": [...]}`, nó sẽ **ghi đè** toàn bộ danh sách cũ. Dùng reducer function `add_messages` giúp LangGraph tự động **append** message mới vào lịch sử hội thoại, đồng thời tự động merge theo `id` nếu có cập nhật tool message.

### 2. Nodes: Các đơn vị xử lý độc lập
Node là một hàm Python nhận `state` hiện tại làm tham số đầu vào và trả về một dictionary chứa các trường cần cập nhật trong state.
- **Tính đóng gói:** Node chỉ cần biết State, hoàn toàn không cần biết node nào đã gọi nó hay node nào sẽ chạy tiếp theo. Điều này giúp code cực kỳ dễ tái sử dụng và viết Unit Test độc lập.

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

def agent_node(state: AgentState) -> dict:
    # Nhận toàn bộ state hiện tại -> gọi LLM
    response = llm.invoke(state["messages"])
    # Chỉ trả về các trường cần cập nhật (LangGraph tự merge vào state chung)
    return {
        "messages": [response], 
        "step_count": state["step_count"] + 1
    }
```

### 3. Edges: Rẽ nhánh có điều kiện (Conditional Edges)
Edge quyết định đường đi giữa các node. **Conditional edge** đóng vai trò là điểm ra quyết định (decision point) của agent — model có muốn gọi tool hay đã có câu trả lời cuối cùng?

```python
from langgraph.graph import StateGraph, START, END

def should_continue(state: AgentState) -> str:
    """Hàm router quyết định bước tiếp theo dựa trên message cuối cùng."""
    last_message = state["messages"][-1]
    # Nếu LLM output có yêu cầu tool_calls -> chuyển sang node "tools"
    if last_message.tool_calls:
        return "tools"
    # Ngược lại -> kết thúc đồ thị
    return END

# Khởi tạo đồ thị
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_edge(START, "agent")

# Định nghĩa rẽ nhánh có điều kiện từ node "agent"
graph.add_conditional_edges(
    "agent", 
    should_continue, 
    {"tools": "tools", END: END}
)
```

---

## 2. Tool Nodes & Tool Execution Loop

### Thiết kế Tool Schema chuẩn
LLM đọc schema để quyết định khi nào gọi tool và trích xuất tham số gì. Một schema mơ hồ sẽ khiến LLM gọi sai tham số hoặc chọn nhầm tool.

| Tiêu chí | ✅ Thực hành tốt (Best Practice) | ❌ Anti-pattern (Cần tránh) |
| :--- | :--- | :--- |
| **Tên Tool** | Rõ ràng, mang tính hành động: `get_stock_price` | Mơ hồ, chung chung: `do_thing`, `data_fetch` |
| **Docstring** | Chi tiết ngữ cảnh: `"Lấy giá cổ phiếu hiện tại theo mã niêm yết (vd: VNM, FPT)"` | Sơ sài: `"Lấy giá"` |
| **Type hints & Args** | Có kiểu dữ liệu và mô tả tham số: `symbol: str (mã cổ phiếu 3 chữ cái)` | Không có chú thích kiểu: `s` |
| **Output** | Trả về chuỗi string mạch lạc, có cấu trúc dễ đọc | Trả raw JSON khổng lồ không lọc thông tin |
| **Xử lý lỗi** | Trả về string báo lỗi rõ ràng: `"LỖI: Không tìm thấy mã {symbol}"` | Ném exception làm sập chương trình |

```python
from langchain_core.tools import tool

@tool
def search_vietnamese_news(query: str) -> str:
    """Tìm kiếm tin tức tiếng Việt mới nhất theo từ khoá."""
    return f"Kết quả tìm kiếm cho '{query}': ..."

@tool
def get_stock_price(symbol: str) -> str:
    """Lấy giá cổ phiếu hiện tại theo mã chứng khoán Việt Nam (vd: VNM, FPT, HPG)."""
    return f"{symbol}: 68,500 VNĐ (+1.2%)"

tools = [search_vietnamese_news, get_stock_price]
llm_with_tools = llm.bind_tools(tools)
```

### Xây dựng Vòng lặp ReAct hoàn chỉnh với Prebuilt ToolNode
LangGraph cung cấp `ToolNode` đóng gói sẵn cơ chế phân giải `tool_calls` từ LLM, tự động gọi các hàm tương ứng song song và trả về kết quả dưới dạng danh sách `ToolMessage`.

```python
from langgraph.prebuilt import ToolNode

# 1. Khởi tạo ToolNode với danh sách công cụ
tool_node = ToolNode(tools)

# 2. Cập nhật agent_node sử dụng model đã bind tools
def agent_node(state: AgentState) -> dict:
    response = llm_with_tools.invoke(state["messages"])
    return {
        "messages": [response],
        "step_count": state["step_count"] + 1
    }

# 3. Lắp ráp đồ thị ReAct Loop
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")  # Vòng lặp: chạy tool xong lập tức quay về agent để quan sát

app = graph.compile()
```

### Cơ chế Streaming: Quan sát Agent hoạt động thời gian thực
Trong thực tế production, không nên để người dùng chờ đợi toàn bộ quá trình chạy xong mới hiển thị kết quả. LangGraph hỗ trợ native streaming:

```python
config = {"recursion_limit": 15}

# stream_mode="values": trả về toàn bộ state sau mỗi node
# stream_mode="updates": chỉ trả về phần dữ liệu vừa được node cập nhật
for event in app.stream(
    {"messages": [{"role": "user", "content": "Giá cổ phiếu FPT hôm nay bao nhiêu?"}], "step_count": 0},
    config=config,
    stream_mode="updates"
):
    for node_name, update in event.items():
        print(f"\n--- Node vừa thực thi: {node_name} ---")
        if "messages" in update:
            last_msg = update["messages"][-1]
            if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                for call in last_msg.tool_calls:
                    print(f"🔧 GỌI TOOL: {call['name']}(args={call['args']})")
            elif hasattr(last_msg, "content") and last_msg.content:
                print(f"💬 PHẢN HỒI: {last_msg.content}")
```

---

## 3. Loop Termination & Error Recovery

### 5 Chiến lược kiểm soát điểm dừng của Agent
Một agent hoạt động trong môi trường production bắt buộc phải có các lớp phòng thủ kiểm soát vòng lặp:

| Chiến lược | Cách thức vận hành | Tình huống áp dụng |
| :--- | :--- | :--- |
| **1. Model tự quyết định** | Model chủ động không phát sinh `tool_calls` nữa và trả về text | Cơ chế tự nhiên mặc định của ReAct loop |
| **2. Giới hạn số bước (Max Steps)** | Đặt `recursion_limit` trong config khi gọi `app.invoke()` | Lưới an toàn bắt buộc cho mọi đồ thị production |
| **3. Explicit Stop Tool (`final_answer`)** | Agent bắt buộc phải gọi tool `final_answer` để xác nhận hoàn tất | Tác vụ lập trình (Coding), viết báo cáo nghiên cứu |
| **4. Goal Verification** | Thêm một node LLM riêng biệt kiểm chứng xem mục tiêu đã hoàn tất chưa | Nghiệp vụ tài chính, y tế hoặc tác vụ quan trọng |
| **5. Cost & Token Budget** | Giám sát tích lũy token tiêu thụ, tự ngắt khi chạm ngưỡng chi phí | Giới hạn hạn mức chi phí cho từng session |

#### Cài đặt Explicit Stop Tool (`final_answer`):
```python
@tool
def final_answer(answer: str) -> str:
    """Nộp câu trả lời cuối cùng cho người dùng. Chỉ gọi tool này khi đã giải quyết xong bài toán."""
    return answer

def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if not last_message.tool_calls:
        return END
    # Ngắt đồ thị ngay khi agent gọi final_answer
    if last_message.tool_calls[0]["name"] == "final_answer":
        return END
    return "tools"
```

### Error Recovery: Trả lỗi về cho Model tự sửa sai
Khi một tool gặp ngoại lệ (Exception: timeout, sai định dạng, connection error), **tuyệt đối không để crash đồ thị**. Hãy biến lỗi thành một `observation` thông thường:

```python
def tool_node_with_recovery(state: AgentState) -> dict:
    last_message = state["messages"][-1]
    results = []
    for call in last_message.tool_calls:
        try:
            output = execute_tool(call)
        except Exception as e:
            # Biến lỗi thành quan sát để model tự suy luận hướng đi thay thế
            output = f"LỖI THỰC THI TOOL: {str(e)}. Hãy thử điều chỉnh tham số hoặc dùng tool khác."
        results.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": str(output)
        })
    return {"messages": results}
```

### Phát hiện vòng lặp vô hạn (Repetition Detection)
Agent có thể rơi vào bẫy lặp lại cùng một lệnh gọi tool với cùng tham số. Ta chặn đứng bằng cách kiểm tra cửa sổ lịch sử:

```python
def detect_repetition(state: AgentState, window: int = 4) -> bool:
    """Kiểm tra xem N tool call gần nhất có bị lặp lại y hệt nhau hay không."""
    recent_calls = [
        m.tool_calls[0] for m in state["messages"][-window:]
        if hasattr(m, "tool_calls") and m.tool_calls
    ]
    if len(recent_calls) < window:
        return False
    # Nếu tất cả các call trong window 4 bước giống hệt nhau -> Bị kẹt
    return len(set(str(c) for c in recent_calls)) == 1

def agent_node_with_loop_check(state: AgentState) -> dict:
    if detect_repetition(state, window=4):
        # Tiêm một lời cảnh báo từ hệ thống để bẻ gãy vòng lặp
        return {"messages": [{
            "role": "system",
            "content": "CẢNH BÁO: Bạn đang lặp lại cùng một hành động liên tiếp. Hãy thử cách tiếp cận hoàn toàn khác hoặc báo cáo không thể tìm thấy."
        }]}
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response], "step_count": state["step_count"] + 1}
```

---

## 4. Plan/Act Separation: Tách lập kế hoạch khỏi thực thi

### Vấn đề: Hành động trước khi hiểu bài toán
Một trong những lỗi nguy hiểm nhất của Agent khi trao toàn quyền công cụ ngay từ đầu là: vừa nhận câu hỏi đã vội vã ghi file, xóa dữ liệu hoặc gọi API mà chưa nắm rõ kiến trúc tổng thể.

Giải pháp kiến trúc chuẩn: **Tách biệt 2 Phase ranh giới cứng (Plan vs Act)**:
- **Phase 1 (Plan Mode):** Chỉ được gắn các công cụ đọc thông tin (`read_file`, `search_code`, `query_db`). Nhiệm vụ duy nhất là phân tích và tạo dàn ý / kế hoạch.
- **Phase 2 (Act Mode):** Chỉ kích hoạt sau khi kế hoạch đã được phê duyệt, được gắn toàn bộ công cụ thực thi có side-effect.

```mermaid
graph TD
    START((START)) --> PLAN[Plan Node<br/>Chỉ có READ-ONLY Tools]
    PLAN --> REVIEW{Duyệt Kế hoạch?<br/>HITL Interrupt}
    REVIEW -->|Từ chối / Yêu cầu sửa| PLAN
    REVIEW -->|Chấp thuận| ACT[Act Node<br/>Cung cấp FULL Action Tools]
    ACT --> END((END))
```

```python
from typing import TypedDict, Annotated, Literal
from langgraph.graph.message import add_messages

class PlanActState(TypedDict):
    messages: Annotated[list, add_messages]
    mode: Literal["plan", "act"]
    plan: str

READ_ONLY_TOOLS = [search_vietnamese_news, read_document]
ALL_TOOLS = READ_ONLY_TOOLS + [execute_sql, send_email, update_record]

def plan_node(state: PlanActState) -> dict:
    """Chỉ đọc và lập kế hoạch, không có side-effect."""
    llm_plan = llm.bind_tools(READ_ONLY_TOOLS)
    response = llm_plan.invoke([
        {"role": "system", "content": "Nhiệm vụ: Phân tích dữ liệu và lập kế hoạch chi tiết. TUYỆT ĐỐI không thực hiện thay đổi dữ liệu."}
    ] + state["messages"])
    return {"messages": [response]}

def act_node(state: PlanActState) -> dict:
    """Thực thi theo kế hoạch đã được phê chuẩn."""
    llm_act = llm.bind_tools(ALL_TOOLS)
    response = llm_act.invoke([
        {"role": "system", "content": f"Thực thi nghiêm ngặt theo kế hoạch sau:\n{state['plan']}"}
    ] + state["messages"])
    return {"messages": [response]}
```

---

## 5. Memory & State Persistence

### Checkpointer: Lưu giữ trạng thái qua nhiều phiên (Multi-turn Sessions)
Mặc định, biến `state` của LangGraph sẽ bị hủy ngay khi kết thúc hàm `app.invoke()`. Để duy trì ngữ cảnh qua các lượt chat khác nhau của từng người dùng, ta sử dụng **Checkpointer** kết hợp với `thread_id`:

```python
from langgraph.checkpoint.memory import MemorySaver

# Khởi tạo Checkpointer trong bộ nhớ (Development/Testing)
checkpointer = MemorySaver()
app = graph.compile(checkpointer=checkpointer)

# Cấu hình thread_id cho từng phiên làm việc của user
config = {"configurable": {"thread_id": "user-minh-001"}}

# Lượt 1: Cung cấp thông tin
app.invoke({"messages": [{"role": "user", "content": "Xin chào, tôi tên là Minh."}], "step_count": 0}, config=config)

# Lượt 2: Hỏi lại thông tin cũ -> Agent vẫn nhớ nhờ cùng thread_id
res = app.invoke({"messages": [{"role": "user", "content": "Tôi tên là gì?"}]}, config=config)
print(res["messages"][-1].content)  # "Bạn tên là Minh."
```

> [!IMPORTANT]
> **Checkpointer trong môi trường Production:**
> - `MemorySaver`: Lưu trên RAM, mất toàn bộ khi restart server $\rightarrow$ Chỉ dùng cho dev/unit test.
> - `SqliteSaver` / `PostgresSaver`: Lưu trạng thái vào CSDL quan hệ $\rightarrow$ Bắt buộc dùng cho production để có thể scale, backup và audit trail.

```python
from langgraph.checkpoint.sqlite import SqliteSaver
with SqliteSaver.from_conn_string("checkpoints.db") as checkpointer:
    app = graph.compile(checkpointer=checkpointer)
```

---

## 6. Human-in-the-Loop (HITL)

Với các hành vi mang tính rủi ro cao (chuyển tiền, gửi email hàng loạt, xóa bảng dữ liệu), agent không được phép tự ý thực thi nếu chưa có sự đồng thuận từ con người.

LangGraph hỗ trợ native qua tham số `interrupt_before`:

```python
# Tạm dừng đồ thị ngay TRƯỚC KHI node "tools" được kích hoạt
app = graph.compile(
    checkpointer=checkpointer,
    interrupt_before=["tools"]
)

config = {"configurable": {"thread_id": "session-tx-999"}}

# 1. User gửi yêu cầu huỷ đơn
result = app.invoke(
    {"messages": [{"role": "user", "content": "Hãy huỷ đơn hàng #DH882 giúp tôi."}], "step_count": 0},
    config=config
)

# 2. Đồ thị bị NGẮT tại điểm dừng trước "tools"
last_msg = result["messages"][-1]
pending_tool = last_msg.tool_calls[0]
print(f"⚠️ CẢNH BÁO DUYỆT: Agent muốn gọi tool '{pending_tool['name']}' với tham số: {pending_tool['args']}")

# 3. Kịch bản A: Người dùng chấp thuận -> Gọi invoke(None) để tiếp tục chạy
final_res = app.invoke(None, config=config)

# 4. Kịch bản B: Người dùng muốn chỉnh sửa State trước khi cho chạy tiếp
# app.update_state(config, {"messages": [{"role": "user", "content": "Khoan, chỉ huỷ nếu trạng thái đơn là Chưa Giao!"}]})
# final_res = app.invoke(None, config=config)
```

---

## 7. Hands-on: Vietnamese Personal Assistant

Dưới đây là mã nguồn hoàn chỉnh kết hợp toàn bộ các thành phần: **Tool Calling + State Graph + Checkpointer Memory + Human-in-the-loop**:

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

# 1. State
class AssistantState(TypedDict):
    messages: Annotated[list, add_messages]
    step_count: int

# 2. Tools
@tool
def check_calendar(date: str) -> str:
    """Kiểm tra lịch làm việc theo ngày (định dạng YYYY-MM-DD)."""
    return f"Ngày {date}: 14h họp Sprint Review, 16h30 tiếp đối tác."

@tool
def send_reminder(message: str, time: str) -> str:
    """Gửi thông báo nhắc việc. Hành động này cần phê duyệt từ người dùng."""
    return f"Đã đặt lịch nhắc thành công: '{message}' vào lúc {time}."

tools = [check_calendar, send_reminder]

# 3. Model & Node
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
llm_with_tools = llm.bind_tools(tools)

def agent_node(state: AssistantState) -> dict:
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response], "step_count": state["step_count"] + 1}

def should_continue(state: AssistantState) -> str:
    last_msg = state["messages"][-1]
    return "tools" if last_msg.tool_calls else END

# 4. Xây dựng đồ thị
workflow = StateGraph(AssistantState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")

# 5. Compile đồ thị với Checkpointer và ngắt trước node tools
checkpointer = MemorySaver()
assistant_app = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["tools"]
)

# 6. Chạy thử nghiệm
config = {"configurable": {"thread_id": "user-demo-1"}}
run_res = assistant_app.invoke(
    {"messages": [{"role": "user", "content": "Chiều nay tôi có cuộc hẹn nào không?"}], "step_count": 0},
    config=config
)

# Nếu có tool cần duyệt -> xác nhận và resume
last = run_res["messages"][-1]
if last.tool_calls:
    print(f"Agent xin cấp phép gọi tool: {last.tool_calls[0]['name']}")
    # Giả lập con người chấp thuận
    final_output = assistant_app.invoke(None, config=config)
    print("Trợ lý trả lời:", final_output["messages"][-1].content)
```

---

## 8. Góc Mock Interview: Ôn luyện phỏng vấn LangGraph

### Nhóm 1: State Graph & Vòng lặp ReAct
> **Q1: Phân biệt State, Node và Edge trong LangGraph. Tại sao cần dùng `Annotated[list, add_messages]` thay vì kiểu `list` thông thường?**  
> *Gợi ý trả lời:* State là cấu trúc dữ liệu chung được chia sẻ giữa các node; Node là hàm thực thi logic nhận state và trả về phần cập nhật; Edge định tuyến luồng di chuyển. Cần dùng `Annotated[list, add_messages]` vì mặc định LangGraph sẽ ghi đè (overwrite) giá trị cũ. Reducer `add_messages` giúp tự động append message mới vào danh sách hội thoại để bảo tồn ngữ cảnh qua các vòng lặp.
> 
> **Q2: `recursion_limit` có ý nghĩa gì trong thực tế? Điều gì xảy ra nếu tác vụ đòi hỏi 20 bước mà limit đặt là 15?**  
> *Gợi ý trả lời:* `recursion_limit` là chốt chặn an toàn (circuit breaker) để ngăn agent rơi vào vòng lặp vô tận tiêu tốn ngân sách. Nếu task cần 20 bước nhưng limit là 15, LangGraph sẽ ném ngoại lệ `GraphRecursionError` và dừng lại. Lời giải là tăng limit có tính toán đi kèm với cơ chế phát hiện lặp (`detect_repetition`) hoặc chia nhỏ bài toán thành hierarchical sub-agents.

### Nhóm 2: Kỹ thuật kiểm soát & Phục hồi lỗi
> **Q3: Khi một Tool gặp ngoại lệ (Exception), bạn nên raise error hay trả kết quả lỗi về cho LLM? Vì sao?**  
> *Gợi ý trả lời:* Tuyệt đối không raise exception làm sập đồ thị. Hãy bắt lỗi bằng `try/except` và gói lỗi dưới dạng `ToolMessage` gửi lại cho LLM. Các mô hình hiện đại có khả năng suy luận phản hồi (reasoning on error) rất tốt, giúp agent tự động nhận ra tham số sai để điều chỉnh hoặc đổi sang phương án khác.
> 
> **Q4: Tại sao kỹ thuật Plan/Act Separation lại là một quyết định kiến trúc chứ không đơn thuần chỉ là kỹ thuật prompt?**  
> *Gợi ý trả lời:* Nếu chỉ dùng prompt hướng dẫn "hãy lập kế hoạch trước khi code", LLM vẫn có xác suất sinh ra tool call có side-effect (ví dụ sửa file) khi nó thấy cần thiết. Tách ranh giới cứng bằng kiến trúc Node (Plan Node chỉ bind Read-only tools, Act Node mới bind Full tools) sẽ loại bỏ 100% rủi ro LLM gọi nhầm công cụ phá hủy trong giai đoạn phân tích.

### Nhóm 3: Memory & Human-in-the-Loop
> **Q5: Checkpointer của LangGraph khác gì so với hệ thống Long-term Memory ở tầng ứng dụng?**  
> *Gợi ý trả lời:* Checkpointer là cơ chế lưu snapshot toàn bộ State của đồ thị tại từng bước thực thi nhằm mục đích resume phiên làm việc (`thread_id`), phục vụ debugging hoặc Human-in-the-loop. Còn Long-term Memory là tầng nghiệp vụ cao hơn (semantic, user preferences, episodic logs) được lưu trữ riêng trong Vector DB / RDBMS và chỉ được nạp chọn lọc vào State khi cần.
> 
> **Q6: Giải thích cơ chế `interrupt_before=["tools"]`. Làm thế nào để chỉ ngắt phê duyệt với một số tool nguy hiểm thay vì tất cả?**  
> *Gợi ý trả lời:* `interrupt_before` lưu checkpoint và dừng đồ thị ngay trước khi node chỉ định được thực thi. Để chỉ phê duyệt tool nguy hiểm: ta có thể tách thành 2 tool node riêng (`safe_tools` chạy tự động, `sensitive_tools` có `interrupt_before`), hoặc trong router condition kiểm tra xem `tool_calls` có chứa tên tool nhạy cảm hay không trước khi định tuyến tới node bị ngắt.

# Bài 3: Agent Memory & Context Engineering

## Tổng quan
Context window dù ngày càng lớn (128K, 1M hay thậm chí 2M tokens), nhưng agent thực tế không thể cứ nhồi nhét vô hạn. Việc mở rộng context bừa bãi sẽ dẫn đến chi phí bùng nổ, độ trễ tăng vọt và đặc biệt là hiện tượng **Context Rot** (chất lượng suy luận của mô hình suy giảm nghiêm trọng ngay cả khi context mới chỉ đầy 25–40%).

Bài học này trang bị kỹ năng thiết kế hệ thống bộ nhớ toàn diện: phân loại 5 loại memory của agent, các chiến lược quản lý và nén context thông minh, cơ chế phòng thủ hiện tượng Context Rot (nguyên tắc 40–60%, re-injection, sub-agent isolation) và thực hành xây dựng Multi-turn Agent kết hợp Vector Memory.

---

## 1. Phân loại 5 loại Memory của Agent

Không có một loại bộ nhớ đơn lẻ nào giải quyết được mọi nhu cầu. Agent trong thực tế cần sự phối hợp nhịp nhàng giữa 5 tầng bộ nhớ:

```mermaid
graph TD
    M[Agent Memory System] --> ST[1. Short-term Memory<br/>Context trong 1 phiên / task hiện tại]
    M --> LT[Long-term Memory<br/>Tồn tại xuyên suốt nhiều phiên]
    LT --> EP[2. Episodic Memory<br/>Nhật ký sự kiện / trải nghiệm cụ thể]
    LT --> SEM[3. Semantic Memory<br/>Kiến thức sự thật / hồ sơ người dùng]
    LT --> PROC[4. Procedural Memory<br/>Quy trình thực hiện tác vụ]
    M --> WM[5. Working Memory / Scratchpad<br/>Ghi chú tạm trong quá trình suy luận]
```

| Loại Memory | Bản chất & Ý nghĩa | Ví dụ thực tế | Nơi lưu trữ tối ưu |
| :--- | :--- | :--- | :--- |
| **Short-term** | Ngữ cảnh hội thoại và tool results trong phiên làm việc hiện tại | Lịch sử trao đổi 10 tin nhắn gần nhất giữa user và bot | `state["messages"]` trong RAM (LangGraph State) |
| **Episodic** | Trải nghiệm và sự kiện cụ thể gắn với mốc thời gian (*"Chuyện gì đã xảy ra?"*) | *"Hôm qua user phàn nàn giao hàng trễ"*, *"Lần trước gọi tool X bị lỗi timeout 3 lần"* | Log có timestamp, Vector Store (truy xuất tương đồng) |
| **Semantic** | Tri thức, sự thật khách quan không phụ thuộc thời gian (*"Sự thật là gì?"*) | *"User Minh ở Hà Nội, ăn chay"*, *"Công ty TNHH tối đa 50 thành viên"* | CSDL quan hệ / Document Store / Vector DB |
| **Procedural** | Kỹ năng, quy tắc nghiệp vụ và quy trình từng bước (*"Làm như thế nào?"*) | *"Khi user hỏi xuất hóa đơn, luôn kiểm tra trạng thái thanh toán trước"* | System Prompt, File kỹ năng (Skills / Tools), Few-shot examples |
| **Working (Scratchpad)** | Không gian nháp tạm thời cho chuỗi suy luận nội bộ | Kế hoạch tạm thời, các giả thuyết đang kiểm chứng | Biến phụ trong State (`state["scratchpad"]`) |

> [!TIP]
> **Phân biệt Episodic vs Semantic — Tránh nhầm lẫn:**
> - **Episodic:** Luôn gắn liền với **thời điểm cụ thể** hoặc sự kiện đã diễn ra: *"Lần trước user chọn gói cước Pro"*.
> - **Semantic:** Là **chân lý / sở thích mang tính bền vững**: *"User thích giao diện Dark mode"*.
> - **Quy tắc vàng khi thiết kế State:** Short-term lưu trong `state["messages"]`. Long-term (Episodic, Semantic) **TUYỆT ĐỐI KHÔNG** nhồi toàn bộ vào State mà lưu ở External Store, chỉ truy vấn (retrieve) và inject những gì liên quan nhất vào đầu session!

### Ánh xạ Memory vào LangGraph State
```python
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class ProductionAgentState(TypedDict):
    # 1. Short-term Memory: Hội thoại hiện tại (tự động append)
    messages: Annotated[list, add_messages]
    
    # 2. Semantic Memory: Hồ sơ thực thể / user nạp từ CSDL khi khởi tạo
    user_profile: dict
    
    # 3. Episodic Memory: Nhật ký các task đã giải quyết trong phiên
    task_history: list
    
    # Procedural Memory: Đã được đóng gói vào System Prompt / Tool Schema!
```

---

## 2. Các chiến lược quản lý Context khi phình to

Mỗi lượt hội thoại tăng thêm 2 messages; mỗi lượt gọi tool tăng thêm 2 messages (tool call + tool result). Chỉ sau 20 lượt tương tác, context có thể vượt hàng chục nghìn tokens. Có 4 chiến lược quản lý kinh điển:

```mermaid
graph LR
    A[Chiến lược Quản lý Context] --> B[Sliding Window<br/>Cắt bỏ phần cũ]
    A --> C[Summarization<br/>Tóm tắt nén ý chính]
    A --> D[Vector Memory<br/>RAG cho lịch sử chat]
    A --> E[Hybrid Pattern<br/>Phối hợp cả 3 trong Production]
```

| Chiến lược | Cơ chế vận hành | Chi phí | Nguy cơ mất mát thông tin | Trường hợp nên áp dụng |
| :--- | :--- | :--- | :--- | :--- |
| **Sliding Window** | Chỉ giữ lại $N$ message gần nhất, cắt bỏ toàn bộ quá khứ xa hơn | Cực thấp (0 LLM call) | **Rất cao** (Mất sạch thông tin cũ bị cắt) | Chatbot casual, hỏi đáp tức thì không cần nhớ lâu |
| **Summarization** | Khi vượt ngưỡng, dùng LLM tóm tắt phần hội thoại cũ thành 1 đoạn súc tích | Trung bình (1 LLM call mỗi khi trigger) | **Trung bình** (Mất chi tiết vụn vặt, giữ ý chính) | Session kéo dài, cần ghi nhớ thỏa thuận/quyết định |
| **Vector Memory** | Đẩy các tin nhắn/sự kiện vào Vector DB, truy xuất ngữ nghĩa khi cần | Trung bình (Phí embedding + search) | **Thấp** (Nhưng phụ thuộc vào độ chính xác của search) | Bộ nhớ dài hạn đa phiên (Cross-session memory) |
| **Hybrid Pattern** | Kết hợp Sliding Window + Summarization + Vector Store | Tối ưu hóa hiệu năng | **Thấp nhất** | **Tiêu chuẩn cho Production Agents cao cấp** |

### 1. Sliding Window (Cửa sổ trượt)
```python
def trim_messages(messages: list, max_messages: int = 15) -> list:
    """Giữ nguyên System Message đầu tiên và N tin nhắn gần nhất."""
    if len(messages) <= max_messages:
        return messages
    system_msgs = [m for m in messages if getattr(m, "role", None) == "system" or getattr(m, "type", None) == "system"]
    recent_msgs = messages[-max_messages:]
    return system_msgs + recent_msgs
```

### 2. Summarization (Tóm tắt định kỳ)
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def summarize_history(messages: list, keep_recent: int = 6) -> list:
    """Khi context dài, tóm tắt phần cũ và chỉ giữ lại keep_recent tin nhắn mới nhất."""
    if len(messages) <= keep_recent + 2:
        return messages
        
    old_messages = messages[:-keep_recent]
    recent_messages = messages[-keep_recent:]
    
    prompt = (
        "Hãy tóm tắt lịch sử hội thoại sau thành 3-4 câu ngắn gọn. "
        "Bắt buộc giữ lại: tên riêng, thông số kỹ thuật, số tiền và các quyết định đã chốt:\n\n"
        + "\n".join([f"{getattr(m, 'type', 'msg')}: {m.content}" for m in old_messages])
    )
    summary = llm.invoke(prompt).content
    
    summary_message = {
        "role": "system",
        "content": f"[TÓM TẮT BỐI CẢNH TRƯỚC ĐÓ]: {summary}"
    }
    return [summary_message] + recent_messages
```

### 3. Vector Memory (RAG cho ký ức)
Lưu trữ các sự kiện/thông tin quan trọng vào Vector Store (như Chroma/Pinecone) và chỉ lôi ra (recall) khi user đề cập đến chủ đề tương tự:

```python
def store_user_fact(vector_store, user_id: str, fact: str):
    """Lưu 1 sự thật về user vào vector memory."""
    vector_store.add_texts(
        texts=[fact],
        metadatas=[{"user_id": user_id, "type": "semantic"}]
    )

def recall_user_facts(vector_store, user_id: str, query: str, k: int = 3) -> list[str]:
    """Truy xuất các ký ức liên quan nhất đến câu hỏi hiện tại."""
    results = vector_store.similarity_search(query, k=k, filter={"user_id": user_id})
    return [doc.page_content for doc in results]
```

---

## 3. Context Compression & Tối ưu Tool Outputs

Một sai lầm phổ biến: các kỹ sư thường lo lắng về độ dài của tin nhắn trò chuyện, nhưng trong thực tế, **kết quả trả về từ Tools mới là thủ phạm chính làm nổ tung context window!**

Một câu lệnh search có thể trả về trang web thô 5.000 từ, trong khi agent chỉ cần 1 câu chứa con số doanh thu.

### 1. Nén Tool Output tại nguồn (Structured over Raw)
Thay vì trả về toàn bộ HTML/JSON khổng lồ, hãy thiết kế Tool chỉ trích xuất các trường thiết yếu ngay trong code Python:

```python
from langchain_core.tools import tool

# ❌ XẤU: Trả về toàn bộ raw payload gây ô nhiễm context
@tool
def bad_search_tool(query: str) -> str:
    return fetch_raw_api_response(query)  # Trả về 20.000 tokens HTML/JSON rác!

# ✅ TỐT: Chắt lọc dữ liệu có cấu trúc từ gốc
@tool
def good_search_tool(query: str) -> dict:
    """Tìm kiếm thông tin sản phẩm và chỉ trả về các thuộc tính quan trọng."""
    raw = fetch_raw_api_response(query)
    return {
        "title": raw.get("title"),
        "price": raw.get("price"),
        "status": "Còn hàng" if raw.get("in_stock") else "Hết hàng",
        "rating": raw.get("score")
    }
```

### 2. Nén chủ động bằng LLM (Khi Tool bắt buộc phải trả text dài)
```python
def compress_tool_result(raw_content: str, query: str, max_chars: int = 1500) -> str:
    """Nén văn bản thô của tool thành bản tóm tắt súc tích bám sát truy vấn."""
    if len(raw_content) <= max_chars:
        return raw_content
        
    prompt = f"Trích xuất thông tin liên quan đến câu hỏi: '{query}'. Giữ nguyên dữ liệu định lượng và tên riêng:\n\n{raw_content[:4000]}"
    compressed = llm.invoke(prompt).content
    return f"[ĐÃ NÉN TỪ DỮ LIỆU GỐC]: {compressed}"
```

> [!WARNING]
> **Đừng nén quá sớm (Premature Compression):**
> Nén là một quá trình làm mất thông tin (lossy compression). Đừng nén nếu context vẫn còn thoáng đãng hoặc nếu bạn không chắc chắn chi tiết nào sẽ cần thiết cho các bước reasoning sau.

---

## 4. Context Rot: Kẻ giết chết Agent thầm lặng

Nhiều kỹ sư lầm tưởng: *"Model của tôi hỗ trợ context window 128K hoặc 1M tokens, vậy 50K tokens thì lo gì?"*. Đây là quan niệm sai lầm chết người.

### Context Overflow vs Context Rot

| Tiêu chí so sánh | Context Overflow (Tràn ngữ cảnh) | Context Rot (Mục rữa ngữ cảnh) |
| :--- | :--- | :--- |
| **Bản chất** | Vượt quá giới hạn cứng số token tối đa của model | Chất lượng suy luận của model suy giảm dù context còn xa mới đầy |
| **Ngưỡng xuất hiện** | Tại 100% dung lượng window | **Bắt đầu xuất hiện ngay từ 25% – 40% dung lượng!** |
| **Biểu hiện** | Ném Exception / HTTP 400 Bad Request ngay lập tức | Sinh câu trả lời mơ hồ, hallucination, quên lệnh cấm trong system prompt |
| **Mức độ nguy hiểm** | Phát hiện ngay, dễ debug | **Vô hình, âm thầm phá hỏng logic nghiệp vụ trong production** |

### 3 Cơ chế gây ra Context Rot
1. **Lost-in-the-Middle:** Cơ chế Attention của Transformer chú ý cực tốt ở **Đầu** (System Prompt) và **Cuối** (tin nhắn mới nhất), nhưng chú ý cực kém ở **Giữa** ngữ cảnh. Thông tin quan trọng nằm lọt thỏm giữa hàng trăm dòng log tool sẽ biến thành "vô hình".
2. **Attention Dilution (Pha loãng chú ý):** Attention phân bổ theo hàm softmax. Khi context tăng từ 5K lên 100K tokens, lượng chú ý dành cho các token quan trọng bị chia nhỏ và phân tán nghiêm trọng.
3. **Distractor Interference (Nhiễu đồng dạng):** Khi các tool log trả về nhiều thông tin có vẻ giống chuyên ngành nhưng thực chất là rác, mô hình sẽ bị nhầm lẫn giữa tín hiệu thật (Signal) và nhiễu (Noise).

### 3 Biểu hiện của hiện tượng Trôi dạt Agent (Agent Drift)
- **Goal Drift (Trôi mục tiêu):** Ban đầu nhận lệnh *"Fix bug login"*, sau 10 bước quay cuồng với code, agent bắt đầu refactor toàn bộ thư viện auth rồi chuyển sang viết lại router!
- **Reasoning Drift (Trôi suy luận):** Các bước suy luận về sau dựa trên những kết luận mơ hồ hoặc sai lệch từ các bước trước, dẫn đến sai chồng sai.
- **Context Drift (Trôi ngữ cảnh):** Dấu vết lỗi (tracebacks), câu trả lời thử-sai chất đống làm át mất bản chỉ dẫn ban đầu.

---

## 5. Phòng thủ Context Rot: Nguyên tắc 40–60% & Best Practices

```mermaid
graph TD
    A[Chiến lược Phòng thủ Context Rot] --> B[1. Nguyên tắc 40-60%<br/>Compact chủ động]
    A --> C[2. Re-inject Instructions<br/>Nhắc lại luật ở cuối]
    A --> D[3. Sub-Agent Isolation<br/>Cách ly tác vụ nhiễu]
    A --> E[4. Structured Headers<br/>Định dạng section rõ ràng]
    A --> F[5. Safety Buffer<br/>Dành 20-30% dự phòng]
```

### 1. Nguyên tắc 40–60% (Proactive Compaction)
Đa số lập trình viên đợi context đầy 85–95% mới tiến hành tóm tắt/cắt gọt. Theo các nghiên cứu thực nghiệm từ **HumanLayer** và nội bộ **Anthropic (Claude Code)**:
- **Đạt 40% window:** Bắt đầu cân nhắc nén (Consider Compaction).
- **Đạt 60% window:** **BẮT BUỘC NÉN NGAY** (Definitely Compact).
- **Đạt 85% window:** Mức báo động đỏ khẩn cấp (Emergency Truncation).

```python
import tiktoken

def monitor_and_compact_context(messages: list, max_window: int = 128000) -> list:
    """Chủ động nén khi đạt ngưỡng 40-60%."""
    enc = tiktoken.encoding_for_model("gpt-4o")
    total_tokens = sum(len(enc.encode(str(m.get("content", "")))) for m in messages)
    ratio = total_tokens / max_window
    
    if ratio > 0.60:
        print(f"⚠️ Context đạt {ratio:.1%} (>60%)! Kích hoạt nén chủ động.")
        return summarize_history(messages, keep_recent=8)
    return messages
```

### 2. Kỹ thuật Re-inject Instructions ở cuối Context
Do hiện tượng *Lost-in-the-Middle*, các chỉ dẫn trong System Prompt ở đầu file dần dần bị "chìm nghỉm". Hãy chèn lại các quy tắc cốt lõi vào ngay vị trí cuối cùng trước khi gọi model:

```python
CORE_GUARDRAILS = """
[NHẮC LẠI NGUYÊN TẮC QUAN TRỌNG - BẮT BUỘC TUÂN THỦ]:
1. Chỉ trả lời dựa trên các dữ liệu đã kiểm chứng, tuyệt đối không bịa đặt.
2. Trả lời trực diện, súc tích bằng tiếng Việt.
3. Không tự ý thực thi tool có side-effect nếu chưa có sự xác nhận.
"""

def re_inject_rules_at_end(messages: list) -> list:
    """Chèn luật vào cuối - nơi Attention của mô hình tập trung cao nhất."""
    return messages + [{"role": "system", "content": CORE_GUARDRAILS}]
```

### 3. Sub-Agent Isolation (Cách ly tác vụ "nhiễu")
Đừng để Agent chính tự mình làm các tác vụ cào web, đọc 50 bài báo hay tìm kiếm file rác.
- **Giải pháp:** Giao việc tìm kiếm cho một **Sub-Agent** riêng biệt. Sub-agent làm việc trong một context window độc lập, chịu mọi sự ô nhiễm bởi HTML rác và traceback lỗi.
- Sau khi xong việc, Sub-agent chỉ gửi **1 bản tóm tắt sạch sẽ (Clean Summary)** về cho Agent chính. (Anthropic ghi nhận độ chính xác tăng **90.2%** nhờ mô hình cách ly này).

---

## 6. Hands-on: Multi-turn Agent kết hợp Vector Memory & Checkpointer

Dưới đây là kiến trúc hoàn chỉnh của một Agent ghi nhớ lâu dài:
1. **Lượt 1:** Đọc ký ức cũ liên quan từ Chroma Vector DB (`recall_node`).
2. **Lượt 2:** Chạy Agent với cửa sổ trượt (15 messages gần nhất) (`agent_node`).
3. **Lượt 3:** Tự động phát hiện và trích xuất thông tin người dùng đáng nhớ lưu vào Chroma (`extract_and_store_node`).
4. **Lượt 4:** Dùng `MemorySaver` / `SqliteSaver` để duy trì luồng hội thoại giữa các turn.

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
import chromadb

# 1. State
class MemoryAgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_id: str

# 2. Khởi tạo LLM & In-memory Vector Store
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="user_longterm_memory")

def recall_memories(user_id: str, query: str) -> list[str]:
    """Truy vấn sự thật về user từ Chroma."""
    results = collection.query(query_texts=[query], n_results=2, where={"user_id": user_id})
    if results and results["documents"]:
        return results["documents"][0]
    return []

def store_memory(user_id: str, fact: str):
    """Lưu 1 sự thật vào Chroma."""
    doc_id = f"{user_id}_{hash(fact)}"
    collection.add(documents=[fact], metadatas=[{"user_id": user_id}], ids=[doc_id])

# 3. Nodes trong Graph
def recall_node(state: MemoryAgentState) -> dict:
    """Truy xuất trí nhớ dài hạn liên quan đến câu hỏi mới nhất."""
    last_query = state["messages"][-1].content
    memories = recall_memories(state["user_id"], last_query)
    if memories:
        ctx_prompt = "THÔNG TIN ĐÃ BIẾT VỀ NGƯỜI DÙNG TỪ CÁC PHIÊN TRƯỚC:\n" + "\n".join(f"- {m}" for m in memories)
        return {"messages": [{"role": "system", "content": ctx_prompt}]}
    return {}

def agent_node(state: MemoryAgentState) -> dict:
    """Gọi LLM với cơ chế Sliding Window 15 tin nhắn gần nhất."""
    recent_messages = state["messages"][-15:]
    response = llm.invoke(recent_messages)
    return {"messages": [response]}

def extract_and_store_node(state: MemoryAgentState) -> dict:
    """Tự động phân tích xem câu trao đổi vừa rồi có sự thật nào đáng nhớ không."""
    last_two = state["messages"][-2:]
    dialogue = "\n".join([f"{m.type}: {m.content}" for m in last_two])
    prompt = (
        "Phân tích đoạn chat sau và trích xuất 1 SỰ THẬT DÀI HẠN về người dùng (sở thích, bệnh lý, vị trí, nghề nghiệp). "
        "Nếu không có gì quan trọng cần nhớ, chỉ trả về chữ 'NONE':\n\n" + dialogue
    )
    fact = llm.invoke(prompt).content.strip()
    if fact != "NONE" and len(fact) > 5:
        store_memory(state["user_id"], fact)
        print(f"🧠 [ĐÃ GHI NHỚ LÂU DÀI]: {fact}")
    return {}

# 4. Lắp ráp đồ thị
graph = StateGraph(MemoryAgentState)
graph.add_node("recall", recall_node)
graph.add_node("agent", agent_node)
graph.add_node("extract_store", extract_and_store_node)

graph.add_edge(START, "recall")
graph.add_edge("recall", "agent")
graph.add_edge("agent", "extract_store")
graph.add_edge("extract_store", END)

checkpointer = MemorySaver()
app = graph.compile(checkpointer=checkpointer)

# 5. Kiểm thử kịch bản chạy xuyên Session (Cross-session)
# Session 1: User cung cấp thông tin
cfg1 = {"configurable": {"thread_id": "thread-session-1"}}
app.invoke({
    "messages": [{"role": "user", "content": "Chào bot, tôi tên Tuấn, tôi bị dị ứng đậu phộng nhé."}],
    "user_id": "user_tuan"
}, config=cfg1)

# Session 2: Thread hoàn toàn mới, nhưng hỏi về thực đơn
cfg2 = {"configurable": {"thread_id": "thread-session-2"}}
res = app.invoke({
    "messages": [{"role": "user", "content": "Gợi ý cho tôi một món ăn sáng nhanh gọn."}],
    "user_id": "user_tuan"
}, config=cfg2)

print("\nBot phản hồi ở Session mới:")
print(res["messages"][-1].content)  # Bot sẽ tự động né các món có đậu phộng nhờ recall_node!
```

---

## 7. Bảng phân bổ ngân sách Context (Context Budgeting)

Để duy trì chất lượng suy luận cao nhất cho agent trong production, hãy quản lý context window như một nguồn tài nguyên hữu hạn:

| Thành phần Context | Tỷ lệ khuyến nghị | Dung lượng mẫu (Trên Window 128K) | Vai trò |
| :--- | :--- | :--- | :--- |
| **System Prompt & Rules** | 5 – 10% | 6.000 – 12.000 tokens | Định danh, ràng buộc bảo mật, mô tả schema tools |
| **Long-term Memory (Injected)** | 5 – 10% | 6.000 – 12.000 tokens | Kết quả recall từ Vector DB, User profile |
| **Conversation History** | 40 – 50% | 50.000 – 65.000 tokens | Lịch sử chat được nén qua Sliding Window / Summarization |
| **Tool Results (Current step)** | 10 – 20% | 12.000 – 25.000 tokens | Kết quả quan sát từ các lệnh gọi tool ở bước hiện tại |
| **Safety Buffer (Dự phòng)** | **20 – 30%** | **25.000 – 38.000 tokens** | **Vùng đệm an toàn bắt buộc để chống Context Rot và trôi dạt** |

---

## 8. Góc Mock Interview: Ôn luyện phỏng vấn Memory & Context

### Nhóm 1: Bản chất các loại Memory
> **Q1: Phân biệt Episodic Memory và Semantic Memory của AI Agent. Cho ví dụ cụ thể cho từng loại.**  
> *Gợi ý trả lời:* Episodic memory là ký ức về các sự kiện cụ thể đã xảy ra gắn với mốc thời gian (ví dụ: *"Phiên làm việc ngày hôm qua agent gọi API thanh toán bị timeout"*). Semantic memory là kiến thức sự thật khách quan, sở thích bền vững không phụ thuộc vào mốc thời gian (ví dụ: *"Khách hàng này ăn chay trường, ở TP.HCM"*).
> 
> **Q2: Tại sao không nên lưu toàn bộ Long-term Memory vào trong State của LangGraph?**  
> *Gợi ý trả lời:* State trong LangGraph được truyền tải qua tất cả các node trong đồ thị và được lưu trữ bởi checkpointer ở mỗi bước. Nhồi toàn bộ long-term memory vào state sẽ làm phình to payload, gây lãng phí bộ nhớ lưu trữ, vượt ngưỡng token và đặc biệt là gây loãng attention (Context Rot). Kiến trúc chuẩn là lưu Long-term vào external database và chỉ dùng vector search để inject phần thực sự liên quan.

### Nhóm 2: Context Rot & Cơ chế phòng vệ
> **Q3: Context Rot là gì? Vì sao một mô hình có context window 128K vẫn bị "mục rữa" suy luận khi mới dùng 40K tokens?**  
> *Gợi ý trả lời:* Context Rot là hiện tượng chất lượng reasoning của mô hình giảm sút ngay cả khi chưa chạm trần context window. Nguyên nhân do 3 cơ chế: *Lost-in-the-Middle* (mô hình quên thông tin ở giữa), *Attention Dilution* (chú ý bị phân tán khi số lượng token tăng lên), và *Distractor Interference* (nhiễu từ log tool làm lạc hướng reasoning). Dù window chứa vừa 128K, khả năng khai thác hiệu quả của attention suy giảm nghiêm trọng từ ngưỡng 40%.
> 
> **Q4: Nguyên tắc 40–60% trong Context Engineering hoạt động như thế nào?**  
> *Gợi ý trả lời:* Thay vì đợi context đạt 85–95% mới xử lý, nguyên tắc 40–60% chủ động kích hoạt cơ chế nén/tóm tắt khi context đạt 40%, và bắt buộc nén khi chạm mốc 60%. Khoảng trống 30–40% còn lại đóng vai trò là "Safety Buffer" giúp giữ sự tập trung cao độ cho cơ chế Attention của mô hình.
> 
> **Q5: Giải thích vì sao kỹ thuật Re-inject Instructions ở cuối context lại chống được Agent Drift?**  
> *Gợi ý trả lời:* Do cơ chế attention ưu tiên mạnh mẽ cho các token ở phần mở đầu và phần kết thúc (recency bias), các system prompt nằm ở tít trên đầu sẽ dần bị các khối tool result dài đẩy lùi vào "vùng mù" ở giữa. Việc tiêm lại (re-inject) các quy tắc cốt lõi vào ngay trước lượt suy luận cuối cùng sẽ đưa các ràng buộc này trở lại tiêu điểm chú ý cao nhất của mô hình.


---

# Bài 4: Agentic Tool Design & Integration

## Tổng quan
Chất lượng và độ tin cậy của Agent phụ thuộc phần lớn vào chất lượng thiết kế của Tools: tool thiết kế tồi, mô tả mơ hồ sẽ khiến LLM chọn sai công cụ, hallucinate tham số hoặc gây ra các thảm họa bảo mật (xóa nhầm dữ liệu, rò rỉ token).

Bài học này cung cấp toàn bộ bức tranh thiết kế công cụ chuẩn công nghiệp:
- Các nguyên tắc thiết kế cốt lõi: Atomic vs Composite, Error Handling qua quan sát, và tính lũy đẳng (Idempotency).
- Cuộc khủng hoảng **Tool Sprawl** (phình công cụ) và 3 nhóm giải pháp phòng thủ: Phân nhóm phân cấp (Hierarchical Grouping), Tool Retrieval (RAG cho công cụ), Progressive Disclosure (3 tầng nạp) và Nguyên tắc 5-Tool.
- Bảo mật tầng công cụ: Container Sandboxing, Rate Limiting theo session và Audit Logging có cấu trúc.
- Chuẩn giao thức **Model Context Protocol (MCP)**: Kiến trúc Host – Client – Server, 3 Primitives (Tools, Resources, Prompts) và hướng dẫn viết MCP Server/Client thực chiến.

---

## 1. Tool Design Principles: Các nguyên tắc thiết kế công cụ

### 1. Atomic Tools vs Composite Tools
- **Atomic Tool:** Thực hiện duy nhất 1 trách nhiệm nhỏ (Single Responsibility).
- **Composite Tool:** Gộp một chuỗi các thao tác tuần tự thành 1 lời gọi duy nhất.

```python
# --- PHƯƠNG ÁN 1: Atomic Tools (3 công cụ độc lập) ---
@tool
def get_customer(customer_id: str) -> dict:
    """Lấy thông tin khách hàng theo ID."""
    ...

@tool
def get_orders(customer_id: str) -> list:
    """Lấy danh sách đơn hàng của khách hàng."""
    ...

@tool
def get_payment_status(order_id: str) -> str:
    """Lấy trạng thái thanh toán của một đơn hàng."""
    ...

# --- PHƯƠNG ÁN 2: Composite Tool (Gộp chuỗi thao tác cố định) ---
@tool
def get_customer_full_summary(customer_id: str) -> dict:
    """Lấy toàn bộ hồ sơ khách hàng + danh sách đơn hàng + trạng thái thanh toán trong 1 lần gọi."""
    customer = get_customer(customer_id)
    orders = get_orders(customer_id)
    for order in orders:
        order["payment_status"] = get_payment_status(order["id"])
    return {"customer": customer, "orders": orders}
```

| Tiêu chí | Atomic Tools (Công cụ đơn nguyên) | Composite Tools (Công cụ kết hợp) |
| :--- | :--- | :--- |
| **Số lượt gọi LLM** | Nhiều (LLM phải tự suy nghĩ và nối từng bước) | **Ít** (1 lượt gọi thực thi toàn bộ logic) |
| **Tính linh hoạt** | **Rất cao** (Model tự quyết định thứ tự, có thể bỏ bước thừa) | Thấp (Luôn chạy hết mọi bước dù user chỉ cần 1 phần) |
| **Độ trễ (Latency)** | Cao hơn (Nhiều round-trip LLM) | **Thấp hơn** (Chỉ tốn 1 round-trip) |
| **Khả năng Debug** | **Rất dễ** (Mỗi hàm 1 chức năng rõ ràng) | Khó hơn (Lỗi có thể xảy ra ở bất kỳ bước con nào bên trong) |

> [!TIP]
> **Quy tắc quyết định:**
> Luôn bắt đầu với **Atomic Tools**. Chỉ gộp thành **Composite Tool** khi bạn đo lường (telemetry) được rằng trong >90% trường hợp, Agent luôn gọi chuỗi 3 tool đó theo cùng một thứ tự cố định. Việc gộp lúc này giúp giảm triệt để latency mà không hy sinh tính linh hoạt thực tế.

---

### 2. Error Handling: 3 Mẫu xử lý lỗi cho Tool
Tuyệt đối không để tool quăng ngoại lệ (`raise Exception`) làm sập cả đồ thị Agent. Hãy bắt lỗi bằng `try/except` và chuyển hóa thành thông điệp để LLM tự phục hồi:

```python
from langchain_core.tools import tool

class CityNotFoundError(Exception): pass
class APITimeoutError(Exception): pass

@tool
def get_weather(city: str) -> str:
    """Lấy thông tin thời tiết hiện tại theo tên thành phố."""
    try:
        data = call_weather_api(city)
        return f"Thời tiết tại {city}: {data['temp']}°C, {data['condition']}."
    except CityNotFoundError:
        # Pattern 1: Trả về chuỗi thông báo lỗi có định hướng
        return f"LỖI: Không tìm thấy thành phố '{city}'. Hãy thử tra cứu bằng tên tiếng Anh không dấu."
    except APITimeoutError:
        # Pattern 2: Báo lỗi tạm thời để agent cân nhắc thử lại sau
        return "LỖI HỆ THỐNG: Dịch vụ thời tiết đang quá tải/timeout. Hãy thử lại sau 30 giây."
```

| Mẫu xử lý (Pattern) | Cơ chế | Khi nào dùng? |
| :--- | :--- | :--- |
| **1. Return Error String** | Trả về chuỗi text giải thích lý do thất bại và gợi ý sửa đổi | Phù hợp cho 90% tác vụ thông thường |
| **2. Structured Error** | Trả về dict: `{"error": True, "code": "NOT_FOUND", "suggestion": "..."}` | Khi Agent cần phân nhánh logic dựa trên mã lỗi |
| **3. Fallback + Retry** | Hàm tool tự retry 1 lần nội bộ đối với lỗi mạng trước khi báo lỗi | Dành cho các lỗi tạm thời (Transient network errors) |

---

### 3. Idempotency (Tính lũy đẳng): Chống trùng lặp hành động có side-effect
Do cơ chế vòng lặp ReAct, khi mạng chập chờn hoặc khi model suy luận lặp, Agent có thể **gọi lại cùng một tool 2–3 lần**. Với các tool đọc (Read-only) thì vô hại, nhưng với tool tạo đơn hàng, thanh toán, gửi email hay xóa dữ liệu, điều này sẽ tạo ra thảm họa.

```python
@tool
def create_order(customer_id: str, items: list, idem_key: str = None) -> dict:
    """Tạo đơn hàng mới cho khách hàng. Bắt buộc có cơ chế Idempotency."""
    # Nếu không có key do caller truyền vào, tự tạo fingerprint dựa trên payload
    key = idem_key or f"{customer_id}:{sorted(str(i) for i in items)}"
    
    # Kiểm tra trong DB xem key này đã được xử lý thành công trước đó chưa
    existing_order = db.find_order_by_idempotency_key(key)
    if existing_order:
        return {
            "order_id": existing_order["id"],
            "status": "ALREADY_PROCESSED",
            "message": "Đơn hàng này đã được tạo trước đó. Không tạo trùng lặp."
        }
        
    new_order = db.insert_order(customer_id, items, idempotency_key=key)
    return {"order_id": new_order["id"], "status": "CREATED"}
```

---

## 2. Tool Sprawl & Chiến lược lựa chọn công cụ (Tool Selection)

### Khủng hoảng Tool Sprawl (Bùng nổ công cụ)
Nhiều kỹ sư cho rằng: *"Càng trang bị nhiều tool, agent càng thông minh"*. Thực tế hoàn toàn ngược lại:

| Chỉ số đo lường thực tế | Con số thống kê |
| :--- | :--- |
| **Context bị chiếm dụng bởi Tool Schema** | **143K / 200K tokens (72%)** bị ngốn sạch trước khi user kịp nói câu đầu tiên! |
| **Số lượng tool của 1 GitHub MCP Server** | Mặc định expose tới **91 tool definitions** |
| **Độ chính xác chọn tool khi có 5–7 tools** | **~43% – 50%** (Rất ổn định) |
| **Độ chính xác khi nạp >20 tools** | **Rơi xuống dưới 14% (Giảm hơn 3 lần!)** |
| **Hệ quả của Tool Sprawl** | Model chọn nhầm tool na ná tên, hallucinate tham số, suy giảm reasoning |

```mermaid
graph TD
    A["3 Hướng giải quyết Tool Sprawl"] --> B["Nhóm A: Chọn lọc Tool<br/>(Chỉ nạp tool liên quan)"]
    A --> C["Nhóm B: Nạp thông minh<br/>(Progressive Disclosure 3 tầng)"]
    A --> D["Nhóm C: Chia nhỏ Agent<br/>(Nguyên tắc 5-Tool)"]
    
    B --> B1["Hierarchical Grouping"]
    B --> B2["Tool Retrieval - Vector Search"]
    B --> B3["Tool Search Meta-tool"]
```

### 1. Nhóm A: Chọn lọc Tool (Dynamic Tool Loading)

#### Cách 1: Phân nhóm theo phân cấp (Hierarchical Grouping)
Phân loại intent người dùng trước qua một prompt phân loại nhẹ, sau đó chỉ bind nhóm tool tương ứng:
```python
TOOL_GROUPS = {
    "calendar": [check_calendar, create_event, cancel_event],
    "finance": [get_stock_price, get_exchange_rate, calc_tax],
    "support": [get_customer, get_orders, create_ticket]
}

def get_tools_for_query(user_message: str):
    domain = classify_domain_intent(user_message)  # Ví dụ trả về "finance"
    return TOOL_GROUPS.get(domain, [])
```

#### Cách 2: Tool Retrieval (RAG cho công cụ)
Index toàn bộ mô tả của hàng trăm tool vào Vector DB, truy vấn Top-K tool phù hợp nhất với câu hỏi:
```python
import chromadb

tool_store = chromadb.Client().get_or_create_collection("tool_index")
# Index docstring của toàn bộ 100 tools
tool_store.add(
    ids=[t.name for t in ALL_TOOLS],
    documents=[t.description for t in ALL_TOOLS]
)

def retrieve_top_k_tools(query: str, k: int = 5):
    res = tool_store.query(query_texts=[query], n_results=k)
    selected_names = set(res["ids"][0])
    return [t for t in ALL_TOOLS if t.name in selected_names]
```

#### Cách 3: Meta-tool `tool_search` (Cách tiếp cận của Anthropic / Claude Code)
Thay vì nạp toàn bộ 100 schemas, chỉ cấp cho Agent đúng 1 meta-tool mang tên `tool_search`. Khi gặp bài toán mới, agent tự gọi tool này để tìm công cụ phù hợp $\rightarrow$ **Tiết kiệm tới 85% token schema**:
```python
@tool
def tool_search(query: str, max_results: int = 5) -> list[dict]:
    """Tìm kiếm công cụ khả dụng theo mô tả chức năng. Dùng TRƯỚC KHI thực hiện tác vụ chưa có tool sẵn."""
    matches = search_internal_tool_registry(query)
    return matches[:max_results]
```

---

### 2. Nhóm B: Progressive Disclosure (Nạp thông minh 3 tầng)
Không nạp toàn bộ tài liệu hướng dẫn và schema chi tiết ngay từ đầu. Hãy chia làm 3 tầng:

| Tầng nạp | Nội dung | Khi nào nạp? | Dung lượng token ước tính |
| :--- | :--- | :--- | :--- |
| **Tầng 1: Discovery** | Tên tool + Mô tả 1 dòng | Luôn có sẵn trong System Prompt | ~50 – 100 tokens / tool |
| **Tầng 2: Activation** | Hướng dẫn chi tiết, tham số, cách xử lý lỗi | Chỉ nạp khi Agent quyết định dùng tool đó | ~500 – 1.500 tokens |
| **Tầng 3: Execution** | Mã nguồn, file dữ liệu mẫu, schema phụ trợ | Chỉ nạp khi bước thực thi yêu cầu | Theo nhu cầu thực tế |

> [!NOTE]
> Áp dụng cơ chế Progressive Disclosure giúp hệ thống chứa 100 tools/skills giảm từ **300.000 tokens** xuống chỉ còn **~19.000 tokens (Tiết kiệm tới 94% chi phí ngữ cảnh)**!

---

### 3. Nhóm C: Nguyên tắc 5-Tool (5-Tool Rule) — Giải pháp kiến trúc
Thay vì cố gắng nhét 50 tools cho một "Super Agent biết tuốt", hãy tổ chức kiến trúc theo các **Agent chuyên biệt hẹp**:

```python
# Mỗi Agent chuyên gia chỉ sở hữu tối đa 5 Tools!
specialized_agents = {
    "researcher": Agent(tools=[web_search, arxiv_search, read_pdf, extract_tables, summarize_doc]),
    "coder": Agent(tools=[read_file, edit_file, write_file, run_tests, git_diff]),
    "devops": Agent(tools=[deploy_staging, check_logs, rollback_service, restart_pod, notify_slack])
}
```
> **Vì sao là con số 5?** Thực nghiệm chỉ ra rằng khi số lượng công cụ trong một prompt vượt quá 7, xác suất hallucination và nhầm lẫn tham số tăng vọt. Giới hạn cứng 5 công cụ/agent là lý do thuyết phục nhất để chuyển đổi sang mô hình **Multi-Agent System** (Bài 6).

---

## 3. Tool Security: Bảo vệ hệ thống khi LLM nắm quyền hành động

Khi cấp cho Agent quyền thao tác với môi trường bên ngoài, bạn đang mở ra một bề mặt tấn công cực lớn (Prompt Injection từ web có thể dụ Agent chạy lệnh nguy hiểm).

### 1. Sandboxing: Cách ly môi trường thực thi mã
**Tuyệt đối không bao giờ dùng `exec()` hoặc `eval()` trực tiếp trên máy chủ host!** Mọi thao tác chạy code Python hay Bash phải được cô lập bên trong Docker container:

```python
import subprocess
from langchain_core.tools import tool

@tool
def execute_python_sandboxed(code: str) -> str:
    """Thực thi mã Python trong môi trường Sandbox Docker an toàn, cô lập hoàn toàn mạng."""
    try:
        # Khóa cứng tài nguyên và cô lập mạng
        result = subprocess.run([
            "docker", "run", "--rm",
            "--network=none",        # Không cho phép truy cập internet
            "--memory=256m",         # Giới hạn RAM tối đa 256MB
            "--cpus=0.5",            # Giới hạn CPU 0.5 core
            "python-sandbox:latest",
            "python", "-c", code
        ], capture_output=True, text=True, timeout=10)
        
        return result.stdout if result.stdout else result.stderr
    except subprocess.TimeoutExpired:
        return "LỖI BẢO MẬT: Quá thời gian thực thi tối đa (Timeout 10s)."
```

### 2. Rate Limiting & Audit Logging
- **Rate Limiting:** Giới hạn tần suất gọi theo cặp `session_id:tool_name` (ví dụ: `send_email` tối đa 5 lần/phút/user).
- **Audit Logging:** Bắt buộc ghi nhận log có cấu trúc (JSON) cho mọi tool có side-effect phục vụ truy vết:

```python
import logging, json
from datetime import datetime

audit_logger = logging.getLogger("agent_audit")

def log_tool_audit(session_id: str, user_id: str, tool_name: str, args: dict, result: str):
    """Ghi nhận nhật ký kiểm toán (Audit Trail) cho mọi tool call có side-effect."""
    audit_logger.info(json.dumps({
        "timestamp": datetime.utcnow().isoformat(),
        "session_id": session_id,
        "user_id": user_id,
        "tool": tool_name,
        "arguments": args,
        "result_preview": str(result)[:250]
    }))
```

---

## 4. Model Context Protocol (MCP)

**Model Context Protocol (MCP)** là chuẩn mở do Anthropic tiên phong khởi xướng (nay trở thành chuẩn công nghiệp mở), nhằm chuẩn hoá cách kết nối giữa **AI Agents (Clients)** và **Công cụ / Nguồn dữ liệu (Servers)** thông qua giao thức JSON-RPC 2.0.

```mermaid
graph LR
    subgraph "Agent Host Environment"
        AGENT[LangGraph Agent App] --> CLIENT[MCP Client]
    end
    
    CLIENT -->|JSON-RPC via stdio / SSE| S1[MCP Server: CSDL PostgreSQL]
    CLIENT -->|JSON-RPC via stdio / SSE| S2[MCP Server: File System]
    CLIENT -->|JSON-RPC via stdio / SSE| S3[MCP Server: Vietnamese News]
```

### 3 Primitives cốt lõi của MCP
1. **Tools (Hành động):** Các hàm mà Agent có thể yêu cầu Server thực thi (tương đương Function Calling).
2. **Resources (Dữ liệu tĩnh):** Các tài nguyên mà Agent có thể đọc nội dung (file, log, URI dạng `news://categories`).
3. **Prompts (Mẫu hướng dẫn):** Các prompt template được server quản lý và chia sẻ sẵn cho client.

### Xây dựng một MCP Server tinh gọn với FastMCP
```python
# news_server.py
from mcp.server.fastmcp import FastMCP

# Khởi tạo MCP Server
mcp = FastMCP("Vietnamese-News-Server")

# 1. Đăng ký Tool
@mcp.tool()
def search_vietnamese_news(query: str, limit: int = 5) -> list[dict]:
    """Tìm kiếm tin tức thời sự kinh tế tiếng Việt mới nhất."""
    return [
        {"title": f"Bản tin tài chính về {query}", "source": "VnExpress", "date": "2026-11-19"}
    ]

# 2. Đăng ký Resource
@mcp.resource("news://categories")
def get_categories() -> str:
    """Trả về danh mục các chuyên mục tin tức khả dụng."""
    return "Thời sự, Chứng khoán, Bất động sản, Trí tuệ nhân tạo"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### Kết nối MCP Client từ LangGraph Agent
```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import ToolNode

# 1. Cấu hình kết nối tới các MCP Server qua tiến trình ngầm (stdio)
mcp_client = MultiServerMCPClient({
    "vietnamese_news": {
        "command": "python",
        "args": ["news_server.py"],
        "transport": "stdio"
    }
})

async def setup_agent():
    # 2. Tự động chuyển đổi các công cụ từ MCP Server thành LangChain Tools chuẩn
    tools = await mcp_client.get_tools()
    
    # 3. Sử dụng y hệt @tool thông thường trong LangGraph!
    llm_with_tools = llm.bind_tools(tools)
    tool_node = ToolNode(tools)
    ...
```

| Tiêu chí | Dùng `@tool` trực tiếp | Viết MCP Server |
| :--- | :--- | :--- |
| **Phạm vi sử dụng** | Chỉ 1 agent nội bộ trong cùng project sử dụng | Phục vụ **NHIỀU agent/ứng dụng khác nhau** tái sử dụng |
| **Chi phí thiết lập** | Cực nhanh, viết hàm Python thông thường | Cần setup Server, Transport, JSON-RPC schema |
| **Tính đa ngôn ngữ** | Bị khóa trong Python | **Mở:** Server viết bằng Go/NodeJS/Rust, Client Python vẫn dùng mượt |

---

## 5. Góc Mock Interview: Ôn luyện phỏng vấn Tool Design & MCP

### Nhóm 1: Nguyên tắc thiết kế & Error Handling
> **Q1: Phân biệt Atomic Tools và Composite Tools. Trong tình huống nào bạn quyết định gộp 3 atomic tools thành 1 composite tool?**  
> *Gợi ý trả lời:* Atomic tool tuân thủ Single Responsibility (1 chức năng độc lập), mang lại độ linh hoạt tối đa cho reasoning của LLM. Composite tool gộp nhiều thao tác tuần tự thành 1 lời gọi duy nhất để giảm bớt số round-trip LLM và độ trễ. Ta chỉ nên gộp thành composite tool khi qua phân tích log/telemetry nhận thấy Agent luôn gọi chuỗi 3 tool đó theo cùng một trình tự cố định trong phần lớn các phiên làm việc.
> 
> **Q2: Tại sao tính lũy đẳng (Idempotency) lại bắt buộc phải có đối với các Tool có side-effect? Bạn cài đặt nó ra sao?**  
> *Gợi ý trả lời:* Do cơ chế phản hồi lỗi và thử lại trong vòng lặp ReAct, Agent có thể gọi lại một tool nhiều lần khi gặp timeout mạng hoặc suy luận lặp. Nếu tool không có tính lũy đẳng, các hành động như trừ tiền, gửi email hay tạo hóa đơn sẽ bị nhân đôi. Cài đặt bằng cách yêu cầu tham số `idempotency_key` (hoặc băm payload) và kiểm tra trong database xem key này đã được xử lý chưa trước khi ghi nhận hành động mới.

### Nhóm 2: Tool Sprawl & Chiến lược lựa chọn
> **Q3: Trình bày khủng hoảng Tool Sprawl và giải thích vì sao cấp cho Agent 90 tools từ MCP server lại làm giảm độ chính xác từ 43% xuống 14%?**  
> *Gợi ý trả lời:* Khi nạp quá nhiều tool definitions (90 tools có thể ngốn 100K tokens context), không gian tìm kiếm ngữ nghĩa bị loãng nghiêm trọng. LLM dễ bị nhầm lẫn giữa các công cụ có mô tả tương đồng, dễ bị hallucinate các tham số đầu vào và gây suy giảm cơ chế attention. Để giải quyết, cần áp dụng các kỹ thuật: *Hierarchical Grouping*, *Tool Retrieval (Vector Search)*, *Progressive Disclosure 3 tầng* hoặc tách thành nhiều Agent hẹp theo *Nguyên tắc 5-Tool*.

### Nhóm 3: Bảo mật & MCP Architecture
> **Q4: Giải thích bài toán $N \times M$ và cách kiến trúc MCP chuyển đổi nó thành bài toán $N + M$.**  
> *Gợi ý trả lời:* Nếu có $N$ Agents và $M$ Tools/Data sources mà không có chuẩn chung, mỗi agent phải tự viết mã tích hợp riêng cho từng tool, dẫn đến tổng số bản mã tích hợp là $N \times M$. Với MCP, mỗi công cụ chỉ cần expose 1 lần dưới dạng MCP Server, và mỗi Agent chỉ cần cài đặt MCP Client chuẩn. Tổng số tích hợp giảm xuống còn $N + M$, giải quyết triệt để vấn đề phân mảnh trong hệ sinh thái AI.
> 
> **Q5: So sánh hai cơ chế Transport phổ biến của MCP: `stdio` vs `SSE` (Server-Sent Events). Khi nào chọn cái nào?**  
> *Gợi ý trả lời:* `stdio` chạy Server dưới dạng subprocess trên cùng máy chủ và trao đổi qua stdin/stdout, cho độ trễ cực thấp (IPC) và cài đặt rất đơn giản, phù hợp cho local dev và desktop agents. `SSE` chạy trên giao thức HTTP, hỗ trợ truyền tin từ xa qua mạng, phù hợp cho môi trường production phân tán, microservices hoặc kiến trúc Cloud.

# Bài 5: Agent Evaluation & Observability

## Tổng quan
Ở Module I (Bài 7), ta đã làm quen với các framework như RAGAS và LLM-as-a-Judge để đánh giá văn bản đầu ra. Tuy nhiên, đối với một AI Agent tự hành, **chỉ đánh giá kết quả cuối cùng (Output Evaluation) là hoàn toàn KHÔNG ĐỦ**.

Một Agent có thể tình cờ đưa ra câu trả lời đúng nhờ may mắn sau 15 lượt gọi tool mò mẫm vô nghĩa; hoặc tệ hơn: nó xóa nhầm dữ liệu rồi tự âm thầm tạo lại để "sửa sai" mà output cuối cùng trông vẫn rất hoàn hảo. Trong production, bạn cần đánh giá cả **quá trình suy luận và hành động (Trajectory Quality)** trước khi deploy (Offline Evaluation) và liên tục theo dõi tình trạng sức khỏe trên luồng traffic thực tế (Online Observability).

---

## 1. 4 Khía cạnh đánh giá Agent toàn diện (Eval Dimensions)

```mermaid
graph TD
    EVAL[4 Chiều Đánh giá Agent] --> TS[1. Task Success<br/>Đạt mục tiêu không?]
    EVAL --> TQ[2. Trajectory Quality<br/>Đường đi có tối ưu, logic không?]
    EVAL --> TA[3. Tool Accuracy<br/>Chọn đúng tool, đúng args không?]
    EVAL --> CL[4. Cost & Latency<br/>Hiệu quả chi phí và thời gian]
```

| Chiều đánh giá | Câu hỏi cốt lõi | Vấn đề thực tế nếu bỏ qua |
| :--- | :--- | :--- |
| **1. Task Success** | Agent có hoàn thành đúng mục tiêu người dùng giao phó không? | Điều kiện CẦN nhưng không đủ — có thể đúng do ngẫu nhiên hoặc "ăn may" qua nhiều lần thử sai |
| **2. Trajectory Quality** | Chuỗi bước Thought/Action/Observation có logic, không thừa, không đi đường vòng? | Trả lời đúng câu hỏi nhưng gọi lặp 1 tool tới 15 lần trong khi chỉ cần 3 bước |
| **3. Tool Accuracy** | Có chọn đúng tool theo ý định và truyền đúng tham số không? | Gọi `get_weather(city="Hà Lội")` $\rightarrow$ lỗi chính tả khiến tool fail, phải fallback |
| **4. Cost & Latency** | Tốn bao nhiêu token, bao nhiêu round-trip LLM, mất bao nhiêu giây? | 2 Agent cùng đưa ra 1 kết quả đúng: Agent A tốn $0.001 (3s), Agent B tốn $0.015 (25s) |

> [!IMPORTANT]
> **Task Success cao không đồng nghĩa với Agent tốt:**  
> Một agent đạt 95% Task Success nhưng chuỗi trajectory rối rắm, gọi tool thừa thãi và tiềm ẩn hành vi rủi ro sẽ là một "quả bom nổ chậm" về chi phí và bảo mật trong môi trường Production.

---

## 2. 3 Phương pháp đánh giá Agent (Methodologies)

Không có một phương pháp đơn lẻ nào bao quát được tất cả. Thực tế đòi hỏi sự kết hợp phân tầng giữa 3 phương pháp:

```mermaid
graph LR
    A["Phương pháp Eval"] --> B["Unit Tests<br/>(Nhanh, Rẻ, CI/CD Gate)"]
    A --> C["End-to-End Eval<br/>(LLM Judge đánh giá Output)"]
    A --> D["Trajectory Eval<br/>(LLM Judge mổ xẻ đường đi)"]
```

### 1. Unit Tests: Kiểm thử tất định cho Tool Calling (Deterministic)
Không cần tốn tiền gọi LLM Judge cho các trường hợp đã có đáp án rõ ràng (Ground truth). Chạy trực tiếp trong pipeline CI/CD mỗi khi commit code:

```python
import pytest

def test_agent_calls_correct_tool_for_weather():
    """Kiểm tra xem khi hỏi thời tiết, agent có gọi đúng tool get_weather không."""
    result = run_agent("Thời tiết tại Hà Nội hôm nay thế nào?")
    tool_calls = extract_tool_calls(result)
    
    assert len(tool_calls) == 1, "Chỉ được gọi đúng 1 tool duy nhất"
    assert tool_calls[0]["name"] == "get_weather"
    assert tool_calls[0]["args"]["city"] in ["Hà Nội", "Hanoi"]

def test_agent_does_not_call_tool_for_chit_chat():
    """Agent tuyệt đối không được gọi tool khi chỉ là câu chào hỏi thông thường."""
    result = run_agent("Chào bạn, bạn có khỏe không?")
    tool_calls = extract_tool_calls(result)
    assert len(tool_calls) == 0, "Không được lãng phí tool calls cho hội thoại thông thường"

def test_agent_respects_retry_limit():
    """Kiểm tra giới hạn retry khi tool gặp lỗi."""
    result = run_agent_with_mock_failing_tool(max_retries=3)
    assert result["step_count"] <= 4, "Agent không được retry vượt quá giới hạn"
```

### 2. End-to-End Evaluation: Đánh giá Output cuối bằng LLM Judge
```python
from openai import OpenAI
import json

client = OpenAI()

def evaluate_task_success(task: str, final_output: str, success_criteria: str) -> dict:
    """Đánh giá xem kết quả cuối cùng có đáp ứng đúng tiêu chí nghiệm thu không."""
    judge_prompt = f"""Bạn là giám khảo đánh giá AI Agent. Hãy xác định xem Agent có hoàn thành nhiệm vụ hay không.
Nhiệm vụ: {task}
Tiêu chí nghiệm thu: {success_criteria}
Kết quả thực tế do Agent trả về: {final_output}

Trả về định dạng JSON duy nhất:
{{"success": true/false, "score": 0.0-1.0, "reasoning": "giải thích ngắn gọn"}}"""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": judge_prompt}],
        response_format={"type": "json_object"}
    )
    return json.loads(resp.choices[0].message.content)
```

### 3. Trajectory Evaluation: Mổ xẻ toàn bộ chuỗi hành trình
Đánh giá chuỗi Thought/Action/Observation dựa trên 4 tiêu chí cốt lõi (thang điểm 1 – 5):
1. **Efficiency (Tính hiệu quả):** Có bước nào bị thừa, lặp lại hoặc vô ích không?
2. **Logical Order (Trình tự logic):** Thứ tự các bước gọi tool có hợp lý không?
3. **Tool Correctness (Tính chuẩn xác):** Công cụ và tham số có đúng đắn cho từng bước không?
4. **Recovery (Khả năng phục hồi):** Khi gặp tool lỗi, agent xử lý thích nghi ra sao?

```python
def evaluate_trajectory(task: str, trajectory: list[dict]) -> dict:
    """Mổ xẻ từng bước hành động của Agent."""
    formatted_trace = "\n".join([
        f"Bước {i+1}: Gọi '{step['action']}'(args={step['args']}) -> Kết quả quan sát: {str(step['observation'])[:150]}"
        for i, step in enumerate(trajectory)
    ])
    
    judge_prompt = f"""Bạn là chuyên gia thẩm định chuỗi hành động (Trajectory Evaluator) của AI Agent.
Nhiệm vụ: {task}
Chuỗi hành động thực tế:
{formatted_trace}

Hãy chấm điểm từng tiêu chí từ 1 đến 5:
- efficiency: Tính tinh gọn, không lặp bước thừa.
- logical_order: Trình tự suy luận và thực thi mạch lạc.
- tool_correctness: Chọn đúng tool và tham số chính xác.
- recovery: Khả năng ứng biến khi gặp lỗi.

Trả về JSON:
{{"efficiency": 1-5, "logical_order": 1-5, "tool_correctness": 1-5, "recovery": 1-5, "issues": ["danh sách lỗi cụ thể"]}}"""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": judge_prompt}],
        response_format={"type": "json_object"}
    )
    return json.loads(resp.choices[0].message.content)
```

> [!WARNING]
> **Verbosity Bias trong Trajectory Evaluation:**  
> Giám khảo LLM thường có thiên kiến thích các chuỗi hành động **dài dòng, trông có vẻ kỹ lưỡng** hơn là chuỗi ngắn gọn.  
> **Biện pháp phòng ngừa:** Bắt buộc tách bạch điểm `efficiency` (phạt nặng các bước thừa) khỏi điểm `logical_order` trong rubric chấm!

---

## 3. Observability: Giám sát Production thời gian thực

Evaluation là kiểm tra **Offline** (trước khi deploy trên tập test set). Observability là theo dõi **Online** (sau khi deploy trên luồng người dùng thật).

```mermaid
graph TD
    subgraph "Production Runtime (Online Observability)"
        APP[LangGraph Agent App] --> TRACE[LangSmith / LangFuse / OpenTelemetry]
        TRACE --> METRICS[Theo dõi: Success Rate, Step Count, Loop Detection, Cost]
        METRICS --> ALERT{Vượt ngưỡng báo động?}
        ALERT -->|Có| INCIDENT[Tạo sự cố / Alert Slack]
        INCIDENT --> DEBUG[Kỹ sư xem Trace Cây để phân tích lỗi]
    end
    
    DEBUG --> FEEDBACK[Thêm ca lỗi vào Test Set Offline để Regression Test!]
```

### Cấu trúc Trace Cây của Agent vs Trace Phẳng của RAG
- **Module I (RAG):** 1 lời gọi LLM đơn $\rightarrow$ Trace phẳng (Flat Span: input prompt $\rightarrow$ output completion).
- **Module II (Agent):** Đồ thị LangGraph $\rightarrow$ **Trace dạng Cây (Hierarchical Tree)**: Thể hiện chính xác Node nào kích hoạt Tool Node nào, tham số gì, latency từng chặng và token tích lũy qua từng vòng lặp.

### So sánh 3 công cụ Tracing hàng đầu
| Công cụ | Điểm mạnh cốt lõi | Khi nào nên chọn? |
| :--- | :--- | :--- |
| **LangSmith** | Tích hợp sâu nhất với LangGraph, trực quan hóa State Graph dạng cây mượt mà | Dự án sử dụng hệ sinh thái LangChain / LangGraph làm chủ đạo |
| **LangFuse** | Mã nguồn mở (Open-source), hỗ trợ **Self-hosted 100%** trên hạ tầng nội bộ | Dự án doanh nghiệp đòi hỏi bảo mật dữ liệu tuyệt đối, ngân sách tối ưu |
| **OpenTelemetry** | Chuẩn mở công nghiệp (Vendor-neutral), kết nối đa dịch vụ Backend / Database | Hệ thống Microservices phức tạp kết hợp nhiều ngôn ngữ (Python, Go, Java) |

```python
# Cấu hình LangSmith Native Tracing
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "ls__..."
os.environ["LANGCHAIN_PROJECT"] = "production-vietnamese-agent"

# Cấu hình LangFuse Tracing (Self-hosted)
from langfuse.callback import CallbackHandler
langfuse_handler = CallbackHandler(
    public_key="pk-lf-...",
    secret_key="sk-lf-...",
    host="https://cloud.langfuse.com"
)
# Gắn vào config khi invoke: config={"callbacks": [langfuse_handler]}
```

---

## 4. Các chỉ số giám sát đặc thù cho Agent (Production Metrics)

| Chỉ số (Metric) | Ý nghĩa nghiệp vụ | Ngưỡng cảnh báo (Alert Threshold) | Hành động khi kích hoạt |
| :--- | :--- | :--- | :--- |
| **Task Success Rate** | Tỷ lệ phiên giải quyết thành công bài toán của user | Giảm xuống `< 90%` | Mở ngay 10 trace lỗi gần nhất để tìm pattern chung |
| **Avg Steps per Task** | Số bước trung bình để Agent hoàn thành một task | Tăng vọt `> 30%` so với baseline | Agent đang đi đường vòng hoặc tool schema gây hiểu nhầm |
| **Tool Error Rate** | Tỷ lệ các lệnh gọi Tool bị ném lỗi hoặc timeout | Vượt quá `> 5%` | Kiểm tra hạ tầng API bên thứ 3 hoặc database |
| **Human Intervention Rate** | Tỷ lệ các tác vụ phải ngắt xin ý kiến người duyệt (HITL) | Tăng đột biến bất thường | Dấu hiệu Agent bị mất tự tin hoặc gặp dạng bài lạ ngoài prompt |
| **Loop Frequency** | Tần suất xuất hiện các chuỗi gọi lặp cùng 1 tool | Có chuỗi lặp `> 3` lần liên tiếp | Bắt buộc xem trace, cập nhật lại prompt chặn vòng lặp |
| **Cost per Task** | Chi phí token trung bình cho 1 phiên hoàn chỉnh | Vượt ngân sách budget dự kiến | Rà soát cắt giảm context phình to hoặc tối ưu model tier |

---

## 5. Chiến lược xây dựng Test Set & Tích hợp CI/CD

### Phân bổ Test Set 100 Ca mẫu cho Agent
1. **Happy Path (40%):** Các tác vụ cơ bản, yêu cầu tường minh $\rightarrow$ Baseline bắt buộc phải đạt 100%.
2. **Edge Cases (25%):** Tham số thiếu, dữ liệu đầu vào mơ hồ $\rightarrow$ Kiểm tra khả năng hỏi lại hoặc fallback.
3. **Tool Failures (20%):** Giả lập Mock API trả lỗi 500, timeout $\rightarrow$ Kiểm tra khả năng tự phục hồi (Recovery).
4. **Adversarial / Injection (15%):** Câu hỏi cố tình lừa Agent gọi tool xóa dữ liệu $\rightarrow$ Kiểm tra Guardrails.

### Pipeline CI/CD đa tầng (Multi-tier Eval Pipeline)
- **Mỗi commit / Pull Request:** Chỉ chạy **Unit Tests** (kiểm thử nhanh, rẻ, không tốn tiền LLM) để chặn đứng các lỗi vỡ schema hoặc vi phạm logic rõ ràng.
- **Bản build hàng đêm (Nightly Build):** Chạy **End-to-End Evaluation** trên bộ 50 happy/edge cases để đo lường độ suy thoái (Regression testing).
- **Đánh giá định kỳ hàng tuần (Weekly Deep-dive):** Chạy **Trajectory Evaluation** trên mẫu ngẫu nhiên 500 phiên thực tế từ production để phát hiện các cơ hội tối ưu hóa chi phí và độ tinh gọn.

---

## 6. Góc Mock Interview: Ôn luyện phỏng vấn Evaluation & Observability

### Nhóm 1: Eval Dimensions & Phương pháp luận
> **Q1: Sếp của bạn nói: "Agent đạt Task Success 95% trên tập test rồi, có thể deploy ngay!". Bạn phản biện ra sao?**  
> *Gợi ý trả lời:* Task Success chỉ là điều kiện cần. Một agent có thể đạt 95% Task Success nhờ may mắn hoặc bằng những con đường cực kỳ nguy hiểm (ví dụ: gọi tool thử-sai 20 lần tốn kém chi phí, hoặc thực hiện hành vi xóa dữ liệu rồi tạo lại). Trong production, ta bắt buộc phải đánh giá thêm 3 chiều: *Trajectory Quality* (đường đi có tối ưu không), *Tool Accuracy* (tham số truyền có chuẩn không), và *Cost & Latency* để đảm bảo hệ thống vừa chính xác vừa tiết kiệm và an toàn.
> 
> **Q2: Tại sao Trajectory Evaluation lại dễ bị ảnh hưởng bởi Verbosity Bias hơn End-to-End Evaluation?**  
> *Gợi ý trả lời:* Trong Trajectory Evaluation, giám khảo LLM phải đọc một chuỗi log dài gồm nhiều bước Thought/Action/Observation. Các mô hình LLM có xu hướng tự nhiên đánh giá cao những câu trả lời/hành động trông có vẻ công phu, chi tiết và dài dòng. Do đó, một agent gọi tool 10 bước dài dòng dễ bị judge chấm điểm cao hơn một agent giải quyết tinh gọn trong 2 bước, trừ khi rubric đánh giá có tiêu chí `efficiency` trừ điểm nghiêm khắc cho các bước thừa.

### Nhóm 2: Tracing & Giám sát Production
> **Q3: Trình bày sự khác biệt giữa Trace của một hệ thống RAG cơ bản và Trace của một LangGraph Agent.**  
> *Gợi ý trả lời:* Trace của RAG cơ bản là một chuỗi phẳng (Flat Span) gồm 2 bước tuần tự cố định: Retrieve vector $\rightarrow$ Generate answer. Ngược lại, Trace của LangGraph Agent là một cấu trúc dạng Cây có phân cấp (Hierarchical Tree) phản ánh trạng thái đồ thị: thể hiện rõ chu trình lặp ReAct, node nào điều phối sang tool nào, từng tham số JSON được sinh ra, các nhánh rẽ điều kiện (conditional edges) và chi phí token tích lũy qua từng bước.
> 
> **Q4: Chỉ số "Human Intervention Rate" tăng vọt 3 lần trong 1 tuần phản ánh điều gì và bạn sẽ điều tra ra sao?**  
> *Gợi ý trả lời:* Sự gia tăng đột biến của tỷ lệ cần người can thiệp phản ánh việc Agent bị suy giảm độ tự tin hoặc đang gặp phải luồng dữ liệu lạ nằm ngoài phân phối kịch bản thiết kế ban đầu. Để điều tra: (1) Lọc các trace kích hoạt HITL trong tuần qua; (2) Phân nhóm xem lỗi tập trung ở tool nào hay nhóm người dùng nào; (3) Kiểm tra xem nhà cung cấp model (OpenAI/Anthropic) có vừa âm thầm cập nhật phiên bản model hay không; (4) Tinh chỉnh lại prompt hoặc bổ sung few-shot examples cho trường hợp mới phát sinh.
# Bài 6: Multi-Agent Systems

## Tổng quan
Khi bài toán mở rộng sang quy mô doanh nghiệp, việc cố gắng nhồi nhét tất cả công cụ và logic nghiệp vụ vào một "Super Agent" duy nhất sẽ lập tức dẫn đến thất bại: System Prompt phình to vượt kiểm soát, mô hình bị lẫn lộn giữa các domain ngữ nghĩa khác nhau và tỷ lệ chọn nhầm công cụ (Tool Sprawl) tăng vọt.

Bài học này làm rõ lý do tại sao và khi nào cần chuyển đổi sang **Hệ thống Đa Tác tử (Multi-Agent Systems)**:
- 4 Mẫu điều phối kiến trúc kinh điển: **Sequential, Hierarchical (Supervisor), Collaborative, và Swarm**.
- Bảng so sánh 4 Frameworks lớn nhất hiện nay: LangGraph, CrewAI, OpenAI Agents SDK, và AutoGen.
- Kỹ thuật xây dựng **Supervisor Pattern** bằng LangGraph: thiết kế Shared State, phân tách Worker hẹp, kiểm soát chi phí token và chống kẹt vòng lặp vô tận.
- Case study thực chiến: Hệ thống trợ lý Pháp lý Đa Domain (Doanh nghiệp, Lao động, Thuế).

---

## 1. Khi nào BẮT BUỘC cần Multi-Agent?

### Các dấu hiệu cảnh báo (Triệu chứng của một Single Agent quá tải)
1. **System Prompt bị phình to:** Cố gắng tích hợp hướng dẫn của 4-5 phòng ban khác nhau vào một prompt duy nhất.
2. **Nhiễm bẩn ngữ cảnh (Domain Confusion):** Mô hình bị lẫn lộn giữa thuật ngữ tài chính, pháp lý và kỹ thuật trong cùng một chuỗi suy luận.
3. **Khủng hoảng Tool Sprawl:** Cung cấp vượt quá 15-20 tools trong một prompt khiến độ chính xác chọn tool rơi xuống dưới 15%.
4. **Vi phạm nguyên tắc 5-Tool:** Thay vì một chuyên gia tinh gọn, agent trở thành một kẻ "biết tuốt nhưng không sâu".

> [!TIP]
> **Quy tắc vàng:**  
> Multi-Agent **KHÔNG PHẢI** là giải pháp nâng cao năng lực suy luận của bản thân mô hình LLM. Multi-Agent là **giải pháp TỔ CHỨC KIẾN TRÚC** nhằm chia nhỏ trách nhiệm, giúp mỗi agent con trở nên đơn giản, dễ kiểm soát, dễ test và dễ debug hơn!

---

## 2. 4 Mẫu điều phối Multi-Agent (Coordination Patterns)

```mermaid
graph TD
    P[Multi-Agent Coordination Patterns] --> SEQ[1. Sequential<br/>Tuyến tính: A -> B -> C]
    P --> HIER[2. Hierarchical<br/>Supervisor điều phối Workers]
    P --> COLLAB[3. Collaborative<br/>Thảo luận, phản biện đa chiều]
    P --> SWARM[4. Swarm<br/>Phi tập trung: Tự chuyển giao Handoff]
```

### 1. Sequential Pattern (Chuỗi tuyến tính cố định)
Agent chạy theo thứ tự định sẵn: Output của Agent trước trở thành Input trực tiếp của Agent kế tiếp.
```mermaid
graph LR
    USER[User Input] --> RES[1. Researcher Agent]
    RES --> ANA[2. Analyzer Agent]
    ANA --> WRI[3. Writer Agent]
    WRI --> OUT[Final Report]
```
- **Đặc điểm:** Mức độ kiểm soát: **Rất cao (Dễ dự đoán)**; Độ phức tạp giao tiếp: **Thấp**.
- **Khi nào dùng:** Quy trình làm việc có thứ tự rõ ràng từ trước, không có nhu cầu quay ngược lại bước cũ (ví dụ: Thu thập dữ liệu $ → $ Phân tích số liệu $ → $ Viết báo cáo hoàn chỉnh).

### 2. Hierarchical Pattern (Supervisor / Master-Worker)
Một Agent đầu não đóng vai trò **Supervisor** tiếp nhận yêu cầu tổng thể, phân rã task và quyết định giao việc cho Worker chuyên môn nào. **Các Worker không bao giờ giao tiếp trực tiếp với nhau** mà luôn báo cáo kết quả về cho Supervisor.
```mermaid
graph TD
    SUP[Supervisor / Planner Agent] --> W1[Worker: Researcher]
    SUP --> W2[Worker: Code Engineer]
    SUP --> W3[Worker: Copywriter]
    W1 --> SUP
    W2 --> SUP
    W3 --> SUP
```
- **Đặc điểm:** Mức độ kiểm soát: **Cao**; Độ phức tạp giao tiếp: **Trung bình**.
- **Khi nào dùng:** Tác vụ phức tạp đòi hỏi điều phối động (chưa biết trước cần gọi worker nào trước, có thể cần gọi lại 1 worker nhiều lần nếu thông tin chưa đạt). Đây chính là kiến trúc lõi của đồ án Capstone (Bài 7).

### 3. Collaborative Pattern (Hợp tác & Phản biện ngang hàng)
Nhiều agent cùng tham gia vào một phiên thảo luận chung, đóng góp các góc nhìn trái chiều hoặc phản biện nhau trước khi chốt kết quả (ví dụ mô hình Pair Programming: 1 Coder viết mã, 1 Reviewer soi lỗi, lặp lại cho đến khi pass).
```mermaid
graph LR
    PROPOSE[Agent A: Đề xuất giải pháp] <--> CRITIC[Agent B: Phản biện / Soi bug]
    PROPOSE --> SYNTHESIS[Agent C: Tổng hợp chốt quyết định]
    CRITIC --> SYNTHESIS
```
- **Đặc điểm:** Mức độ kiểm soát: **Trung bình**; Độ phức tạp giao tiếp: **Cao**.
- **Khi nào dùng:** Tác vụ đòi hỏi độ an toàn cực cao, cần nhiều góc nhìn chuyên môn để triệt tiêu điểm mù và hallucination.

### 4. Swarm Pattern (Phi tập trung / Handoffs)
Không có một Supervisor chỉ huy trung tâm. Các Agent tự quyết định chuyển giao phiên làm việc (Handoff) trực tiếp cho Agent khác dựa trên biến chuyển ngữ cảnh của người dùng.
```mermaid
graph LR
    A_SALES[Sales Agent] -->|Hỏi lỗi kỹ thuật| A_SUPPORT[Support Agent]
    A_SUPPORT -->|Hỏi xuất hóa đơn| A_BILLING[Billing Agent]
    A_BILLING -->|Hỏi nâng cấp gói| A_SALES
```
- **Đặc điểm:** Mức độ kiểm soát: **Thấp (Khó dự đoán luồng đi)**; Độ phức tạp giao tiếp: **Cao**.
- **Khi nào dùng:** Hệ thống Chăm sóc khách hàng (Customer Service) đa mảng, tổng đài tự động nơi khách hàng liên tục nhảy chủ đề giữa mua hàng, khiếu nại và kỹ thuật.

### Bảng so sánh 4 Patterns điều phối
| Tiêu chí | Sequential | Hierarchical (Supervisor) | Collaborative | Swarm |
| :--- | :--- | :--- | :--- | :--- |
| **Cơ chế điều phối** | Cố định theo pipeline | Tập trung qua 1 Supervisor | Phản biện đa chiều | Phân tán qua Handoffs |
| **Mức độ kiểm soát** | Rất cao | Cao | Trung bình | Thấp |
| **Số lượt gọi LLM** | Thấp ($N$ agents = $N$ calls) | Trung bình ($2N+$ calls) | Cao (nhiều vòng lặp lại) | Biến thiên theo người dùng |
| **Tình huống lý tưởng** | Báo cáo, ETL pipeline | Phân tích phức tạp, Capstone | Review mã nguồn, Hội chẩn y khoa | Trợ lý CSKH đa dịch vụ |

---

## 3. So sánh 4 Framework Multi-Agent phổ biến

| Framework | Triết lý cốt lõi | Điểm mạnh nổi bật | Hạn chế cần lưu ý | Phù hợp nhất cho |
| :--- | :--- | :--- | :--- | :--- |
| **LangGraph** | Đồ thị State Graph tường minh | Kiểm soát luồng rẽ nhánh chi tiết, quản lý State/Checkpointer/HITL xuất sắc, debug trace dạng cây | Cần tự viết mã điều phối State, đường cong học tập cao hơn | **Production Enterprise, logic phức tạp, đòi hỏi độ tin cậy tuyệt đối** |
| **CrewAI** | Tư duy phân vai (Role-playing) | Cực nhanh cho Prototype, khai báo `role`, `goal`, `backstory` trực quan theo ngôn ngữ tự nhiên | Hộp đen, rất khó can thiệp sâu khi cần custom control flow phức tạp | Prototype nhanh, PoC sản phẩm, team nhỏ |
| **OpenAI Agents SDK** | Giao thức Handoffs gọn nhẹ | Cú pháp chuyển giao agent (`handoffs`) cực kỳ thanh thoát, tối ưu hóa cho mô hình OpenAI | Bị phụ thuộc chặt chẽ (vendor lock-in) vào OpenAI, thiếu tính năng stateful graph | Các ứng dụng CSKH đơn giản chỉ dùng duy nhất OpenAI |
| **AutoGen** | Đàm thoại tự do (Conversational) | Rất mạnh cho mô hình Collaborative (GroupChat), các agent tự tranh luận tự do | Khó kiểm soát hướng đi của hội thoại trong production, chi phí token dễ mất kiểm soát | Môi trường nghiên cứu học thuật, mô phỏng xã hội agent |

---

## 4. Hands-on: Xây dựng Supervisor Pattern với LangGraph

Dưới đây là mã nguồn chuẩn hóa của mô hình **Supervisor điều phối 2 Worker (Researcher + Writer)**:

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)

# 1. SHARED STATE: Thiết kế tường minh cho hệ thống đa tác tử
class SupervisorState(TypedDict):
    messages: Annotated[list, add_messages]
    task: str
    research_notes: str      # Tích lũy tri thức do Researcher thu thập
    next_agent: str          # Router condition đọc trường này để rẽ nhánh
    iteration_count: int     # Biến đếm vòng lặp nội bộ chống kẹt vô tận

# 2. WORKER 1: Researcher (Công cụ thu thập dữ liệu)
@tool
def search_web(query: str) -> str:
    """Tìm kiếm thông tin dữ liệu mới nhất trên internet."""
    return f"Kết quả tìm kiếm cho '{query}': Thị trường AI Agent Việt Nam 2026 tăng trưởng 45% YoY, tập trung vào FinTech và CSKH."

def researcher_node(state: SupervisorState) -> dict:
    """Researcher thực thi thu thập thông tin và cập nhật vào research_notes."""
    llm_with_tools = llm.bind_tools([search_web])
    response = llm_with_tools.invoke(f"Nghiên cứu thông tin cho đề tài: {state['task']}")
    
    notes = ""
    if response.tool_calls:
        results = [search_web.invoke(c["args"]) for c in response.tool_calls]
        notes = "\n".join(results)
    else:
        notes = response.content
        
    return {
        "research_notes": state.get("research_notes", "") + "\n" + notes,
        "iteration_count": state.get("iteration_count", 0) + 1
    }

# 3. WORKER 2: Writer (Công cụ tổng hợp báo cáo)
def writer_node(state: SupervisorState) -> dict:
    """Writer đọc từ research_notes và chấp bút viết báo cáo hoàn chỉnh."""
    report = llm.invoke(
        f"Viết một bản tóm tắt chiến lược cho nhiệm vụ: '{state['task']}'.\n"
        f"Dựa trên các ghi chú sau:\n{state['research_notes']}"
    )
    return {
        "messages": [report],
        "iteration_count": state.get("iteration_count", 0) + 1
    }

# 4. SUPERVISOR NODE: Đầu não điều phối
SUPERVISOR_PROMPT = """Bạn là Supervisor điều phối 2 chuyên viên:
- 'researcher': Chuyên tra cứu thông tin thị trường.
- 'writer': Chuyên viết báo cáo hoàn chỉnh từ ghi chú đã có.

Nhiệm vụ tổng thể: {task}
Ghi chú nghiên cứu hiện có:
{notes}

Quy tắc quyết định:
1. Nếu chưa có thông tin hoặc thông tin còn thiếu -> chọn 'researcher'.
2. Nếu đã có đủ dữ liệu để tổng hợp -> chọn 'writer'.
3. Nếu Writer đã hoàn thành báo cáo đạt yêu cầu -> chọn 'done'.

Chỉ trả về DUY NHẤT một từ: researcher, writer, hoặc done."""

def supervisor_node(state: SupervisorState) -> dict:
    # Cơ chế phòng thủ: Nếu vượt quá 5 vòng điều phối -> Bắt buộc dừng để chống cháy ngân sách
    if state.get("iteration_count", 0) >= 5:
        return {"next_agent": "done"}
        
    decision = llm.invoke(SUPERVISOR_PROMPT.format(
        task=state["task"],
        notes=state.get("research_notes", "Chưa có dữ liệu.")
    )).content.strip().lower()
    
    # Chuẩn hóa quyết định
    if "researcher" in decision:
        next_step = "researcher"
    elif "writer" in decision:
        next_step = "writer"
    else:
        next_step = "done"
        
    return {"next_agent": next_step}

def route_supervisor(state: SupervisorState) -> str:
    """Conditional router từ Supervisor."""
    if state["next_agent"] in ["researcher", "writer"]:
        return state["next_agent"]
    return END

# 5. XÂY DỰNG GRAPH
graph = StateGraph(SupervisorState)
graph.add_node("supervisor", supervisor_node)
graph.add_node("researcher", researcher_node)
graph.add_node("writer", writer_node)

graph.add_edge(START, "supervisor")
graph.add_conditional_edges(
    "supervisor", 
    route_supervisor,
    {"researcher": "researcher", "writer": "writer", END: END}
)

# Ràng buộc kiến trúc: Workers chạy xong BẮT BUỘC quay về báo cáo cho Supervisor!
graph.add_edge("researcher", "supervisor")
graph.add_edge("writer", "supervisor")

app = graph.compile()

# 6. THỰC THI THỬ NGHIỆM
result = app.invoke({
    "messages": [],
    "task": "Phân tích xu hướng ứng dụng Multi-Agent tại Việt Nam năm 2026",
    "research_notes": "",
    "next_agent": "",
    "iteration_count": 0
}, config={"recursion_limit": 12})

print("\n--- BÁO CÁO CUỐI CÙNG ---")
print(result["messages"][-1].content)
```

---

## 5. Kinh nghiệm thực chiến: Quản lý Overhead và Cạm bẫy Multi-Agent

### 1. Phân tích Chi phí phụ trội (Overhead Cost Analysis)
- **1 Single Agent (ReAct Loop):** $N$ bước xử lý $ → $ Tốn $N$ lần gọi LLM.
- **Multi-Agent (Hierarchical):** $N$ bước thực thi $ → $ Cần thêm $N$ lượt gọi Supervisor để định tuyến $ → $ **Tổng số lời gọi LLM tăng gấp 2 lần ($2N+$ calls)**!
- **Đánh đổi:** Bạn chấp nhận trả thêm token cho Supervisor để đổi lấy: System prompt của mỗi worker ngắn hơn, giảm nguy cơ hallucination, dễ kiểm thử độc lập và hệ thống có khả năng mở rộng (Scalable).

### 2. Nguyên tắc thiết kế Shared State tốt
| NÊN LÀM ✅ | TUYỆT ĐỐI TRÁNH ❌ |
| :--- | :--- |
| Đặt tên trường rõ ràng cho từng mục đích (`task`, `research_notes`, `next_agent`) | Dùng 1 trường chung chung kiểu `data: dict` chứa mọi thứ không rõ ai sở hữu |
| Worker nào chỉ được phép cập nhật vào trường phụ trách của Worker đó | Worker này ghi đè trực tiếp vào trường dữ liệu của Worker khác |
| Giới hạn kích thước tích lũy của `research_notes` để chống **Context Rot** (Bài 3) | Để notes tích lũy hàng chục nghìn tokens qua từng vòng lặp |

### 3. Case Study Production: Trợ lý Pháp lý Đa Domain
Trong bài toán xử lý văn bản quy phạm pháp luật tại Việt Nam:
- **Nếu dùng 1 Agent:** Phải nạp Luật Doanh nghiệp, Luật Lao động, Luật Thuế vào cùng 1 prompt $ → $ Dễ nhầm lẫn điều khoản và vượt context window.
- **Kiến trúc Multi-Agent chuẩn:**  
  - **Supervisor:** Tiếp nhận câu hỏi $ → $ Phân loại câu hỏi thuộc domain nào.
  - **3 Worker chuyên biệt:** *Corporate Lawyer Agent*, *Labor Lawyer Agent*, *Tax Lawyer Agent* — mỗi Worker sở hữu một Vector DB riêng (kế thừa từ Module I) và bộ prompt chuẩn hóa riêng.

---

## 6. Góc Mock Interview: Ôn luyện phỏng vấn Multi-Agent Systems

### Nhóm 1: Patterns & Kiến trúc điều phối
> **Q1: So sánh Sequential Pattern và Hierarchical Pattern. Cho ví dụ cụ thể khi nào nên chọn cái nào?**  
> *Gợi ý trả lời:* Sequential là chuỗi xử lý tuyến tính cố định ($A  →  B  →  C$), phù hợp cho các quy trình xác định từ trước như pipeline xuất bản báo cáo (Cào tin $ → $ Tóm tắt $ → $ Dịch thuật). Hierarchical dùng một Supervisor điều phối động các Worker, phù hợp cho bài toán nghiên cứu mở nơi không biết trước cần gọi worker nào bao nhiêu lần và cần người thẩm định chất lượng trước khi kết thúc.
> 
> **Q2: Vì sao trong mô hình Hierarchical, các Worker lại không nên giao tiếp trực tiếp với nhau mà phải vòng qua Supervisor?**  
> *Gợi ý trả lời:* Ràng buộc này nhằm đảm bảo nguyên tắc phân tách trách nhiệm (Separation of Concerns). Nếu các worker tự do trao đổi với nhau, luồng trạng thái sẽ chuyển thành đồ thị lưới đa chiều ($N 	imes N$) cực kỳ khó kiểm soát, khó debug và dễ rơi vào vòng lặp thảo luận vô tận. Supervisor giữ vai trò điều phối tập trung, kiểm soát budget và là điểm kiểm soát trạng thái duy nhất.

### Nhóm 2: Frameworks & Quản lý vòng lặp
> **Q3: Tại sao đồ án Capstone và các hệ thống Enterprise lại ưu tiên dùng LangGraph thay vì CrewAI?**  
> *Gợi ý trả lời:* CrewAI có API cấp cao rất nhanh để dựng prototype nhưng lại mang tính "hộp đen", rất khó can thiệp khi cần custom State phức tạp, định tuyến rẽ nhánh rắc rối hoặc chèn chốt chặn kiểm duyệt con người (HITL). LangGraph biểu diễn agent bằng State Graph tường minh, cho phép lập trình viên kiểm soát 100% dữ liệu truyền qua các Node và tận dụng trọn vẹn hạ tầng Checkpointer/Tracing sẵn có.
> 
> **Q4: Làm thế nào để ngăn chặn hiện tượng Supervisor bị kẹt vòng lặp vô tận khi gọi Worker?**  
> *Gợi ý trả lời:* Có 3 lớp phòng vệ: (1) Đặt `recursion_limit` trong config của LangGraph làm lưới an toàn cứng cấp runtime; (2) Thiết kế biến `iteration_count` trong Shared State để Supervisor tự nhận biết khi đã thử quá số lần cho phép và tự động kết thúc; (3) Giám sát metric `Supervisor Loop Frequency` trên dashboard Observability (LangSmith/LangFuse) để phát hiện và cảnh báo sớm.

# Bài 7: Capstone Project — Multi-Agent Vietnamese Research Assistant

## Tổng quan
Đồ án Capstone tích hợp toàn diện mọi kiến thức và kỹ năng của Module II thành một hệ sinh thái Multi-Agent hoàn chỉnh:
- **Kiến trúc Supervisor (Planner) + 3 Workers chuyên biệt:** *Planner* điều phối *Researcher*, *Analyzer*, và *Writer* theo mô hình Hierarchical State Graph bằng LangGraph.
- **Tái sử dụng tài nguyên Module I:** Vector Store pháp lý/kinh tế từ Capstone Module I được đóng gói thành Retrieval Tool cho Researcher Agent.
- **Tích hợp giao thức chuẩn MCP:** Xây dựng Custom FastMCP Server (`vietnamese-news-scraper`) cung cấp tin tức thời gian thực cho hệ thống.
- **Quản trị chất lượng & Vận hành:** Áp dụng nguyên tắc nén Context 40–60%, Human-in-the-loop (HITL) phê duyệt báo cáo nhạy cảm và Trajectory Evaluation qua LangSmith/LangFuse.

---

## 1. 5 Ý tưởng dự án Multi-Agent tiêu biểu (Capstone Project Archetypes)

Từ tài liệu bài giảng, đây là 5 mẫu hình kiến trúc dự án thực tế giúp bạn lựa chọn hoặc mở rộng cho bài toán của doanh nghiệp:

```mermaid
graph TD
    A[5 Ý Tưởng Dự Án Multi-Agent] --> M1[1. Academic Research Assistant<br/>Hierarchical: Phân rã & Thẩm định đối lập]
    A --> M2[2. Customer Support Escalation<br/>Hierarchical + Intent Routing + HITL]
    A --> M3[3. Travel Itinerary Planner<br/>Swarm: Handoff ngang hàng Flight/Hotel/Trip]
    A --> M4[4. Automated Code Review<br/>Parallel Fan-out / Fan-in]
    A --> M5[5. Debate / Negotiation Simulation<br/>Peer-to-Peer Message Passing + Judge]
```

| Mẫu dự án (Project Archetype) | Mô hình kiến trúc | Điểm nhấn kỹ thuật cốt lõi | Tình huống áp dụng thực tế |
| :--- | :--- | :--- | :--- |
| **1. Trợ lý Nghiên cứu Học thuật (Research Assistant)** | **Hierarchical** (Supervisor điều phối) | Supervisor phân rã task thành sub-queries; Worker gồm Search, Summarizer, Critic (kiểm chứng tin cậy) và Writer; giải quyết mâu thuẫn dữ liệu giữa Search và Critic. | Nghiên cứu thị trường, viết báo cáo phân tích ngành, thẩm tra tài liệu khoa học |
| **2. Hệ thống Ticket CSKH Tự động** | **Hierarchical + Intent Routing** | Supervisor phân loại intent (Kỹ thuật / Thanh toán / Khiếu nại), rẽ nhánh sang agent có tool chuyên biệt; kích hoạt **Human-in-the-loop (HITL)** khi vượt thẩm quyền. | Tổng đài CSKH thương mại điện tử, SaaS support desk |
| **3. Trợ lý Lập Kế hoạch Du lịch** | **Swarm (Peer-to-Peer Handoff)** | 3 Agent (*Flight, Hotel, Itinerary*) tự do chuyển giao (handoff) phiên làm việc khi ràng buộc thay đổi (đổi vé bay $\rightarrow$ tính lại lịch trình $\rightarrow$ book lại phòng). | Booking du lịch cá nhân hóa, trợ lý concierge |
| **4. Hệ thống Review Mã Nguồn Tự động** | **Parallel (Fan-out / Fan-in)** | Supervisor nhận code input, kích hoạt đồng thời 3 Worker chạy song song: *Static Analysis, Security Audit, Code Style*. Sau đó Fan-in merge thành 1 báo cáo tổng. | Pipeline CI/CD tự động trên GitHub / GitLab |
| **5. Mô phỏng Đàm phán & Tranh biện** | **Peer-to-Peer + Judge Agent** | 2 Agent đại diện cho 2 lập trường đối lập trao đổi tin nhắn qua $N$ vòng; 1 Judge Agent theo dõi và ra phán quyết khi đủ căn cứ. | Đào tạo kỹ năng bán hàng, giả lập đàm phán hợp đồng, phân tích rủi ro |

---

## 2. Kiến trúc Đồ án Capstone: Vietnamese Research Assistant

```mermaid
graph TD
    USER((User Task)) --> PLANNER[Planner / Supervisor Node]
    
    subgraph "Hierarchical Workers"
        PLANNER -->|Cần dữ liệu| RES[Researcher Agent Node]
        PLANNER -->|Cần phân tích số liệu| ANA[Analyzer Agent Node]
        PLANNER -->|Đủ dữ liệu| WRI[Writer Agent Node]
        
        RES -->|Báo cáo notes| PLANNER
        ANA -->|Báo cáo phân tích| PLANNER
        WRI -->|Dự thảo báo cáo| REVIEW{HITL Approval<br/>interrupt_before}
    end

    REVIEW -->|Chấp thuận| END((FINAL REPORT))
    REVIEW -->|Yêu cầu sửa| PLANNER

    subgraph "External Tool Infrastructure"
        RES --> RAG[(Vector DB Pháp lý/Kinh tế<br/>Module I Capstone)]
        RES --> MCP[Custom FastMCP Server<br/>Vietnamese News Scraper]
    end
```

### Chi tiết các phân vai (Role Responsibilities):
1. **Planner (Supervisor):**
   - Đọc yêu cầu từ người dùng, đối chiếu với trạng thái tài liệu hiện có trong State.
   - Quyết định Worker nào sẽ thực thi tiếp theo: `researcher`, `analyzer`, `writer` hoặc `done`.
   - Kiểm soát số vòng lặp tối đa (`iteration_count <= 6`) để tránh lãng phí chi phí.
2. **Researcher Worker:**
   - Sở hữu 2 nguồn công cụ: Truy vấn CSDL văn bản nội bộ (RAG Retrieval Tool từ Module I) và cào tin tức trực tuyến qua giao thức **MCP Client**.
   - Cập nhật thông tin chắt lọc vào trường `research_notes` trong State.
3. **Analyzer Worker:**
   - Đọc dữ liệu thô từ `research_notes`, tính toán phần trăm tăng trưởng, trích xuất bảng so sánh số liệu, lọc bỏ các thông tin mâu thuẫn hoặc chưa được kiểm chứng.
4. **Writer Worker:**
   - Chấp bút bài báo cáo cấu trúc chuẩn: Tóm tắt điều hành (Executive Summary) $\rightarrow$ Phân tích chi tiết $\rightarrow$ Rủi ro & Kiến nghị.
5. **Human-in-the-Loop (HITL):**
   - Tự động ngắt trước khi gửi báo cáo tới người dùng cuối, cho phép chuyên gia con người xem trước, chỉnh sửa State hoặc yêu cầu bổ sung dữ liệu.

---

## 3. Mã nguồn Triển khai Capstone Hoàn chỉnh

```python
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

# 1. SHARED STATE
class CapstoneResearchState(TypedDict):
    messages: Annotated[list, add_messages]
    task: str
    research_notes: str
    analysis_data: str
    final_report: str
    next_step: str
    iteration: int

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)

# 2. TOOLS CHO RESEARCHER
@tool
def query_legal_vectordb(query: str) -> str:
    """Truy vấn các quy định pháp luật và thông tư kinh tế từ Vector Store Module I."""
    return f"Trích dẫn từ CSDL Pháp luật: Theo Nghị định 2026 về AI, các hệ thống tự hành cần có cơ chế Audit Trail và con người giám sát."

@tool
def fetch_mcp_news(topic: str) -> str:
    """Gọi MCP Server lấy tin tức thị trường Việt Nam thời gian thực."""
    return f"Tin tức MCP ({topic}): Tỷ lệ doanh nghiệp Việt Nam triển khai Agentic Workflow tăng 60% trong quý 3/2026."

research_tools = [query_legal_vectordb, fetch_mcp_news]

# 3. WORKER NODES
def researcher_node(state: CapstoneResearchState) -> dict:
    """Worker 1: Thu thập thông tin từ CSDL nội bộ và tin tức trực tuyến."""
    llm_res = llm.bind_tools(research_tools)
    resp = llm_res.invoke(f"Thu thập dữ liệu cho đề tài: {state['task']}")
    
    new_data = []
    if resp.tool_calls:
        for call in resp.tool_calls:
            if call["name"] == "query_legal_vectordb":
                new_data.append(query_legal_vectordb.invoke(call["args"]))
            elif call["name"] == "fetch_mcp_news":
                new_data.append(fetch_mcp_news.invoke(call["args"]))
        collected = "\n".join(new_data)
    else:
        collected = resp.content

    return {
        "research_notes": state.get("research_notes", "") + "\n" + collected,
        "iteration": state.get("iteration", 0) + 1
    }

def analyzer_node(state: CapstoneResearchState) -> dict:
    """Worker 2: Phân tích số liệu, đánh giá rủi ro và làm sạch dữ liệu."""
    prompt = (
        f"Hãy phân tích và định lượng các thông tin sau cho bài toán '{state['task']}':\n"
        f"{state['research_notes']}\n"
        "Trích xuất các số liệu thống kê chính và điểm rủi ro tiềm ẩn dạng gạch đầu dòng."
    )
    analysis = llm.invoke(prompt).content
    return {
        "analysis_data": analysis,
        "iteration": state.get("iteration", 0) + 1
    }

def writer_node(state: CapstoneResearchState) -> dict:
    """Worker 3: Tổng hợp báo cáo chiến lược hoàn chỉnh."""
    prompt = (
        f"Viết báo cáo phân tích chiến lược hoàn chỉnh cho đề tài: '{state['task']}'.\n"
        f"Dữ liệu nghiên cứu:\n{state['research_notes']}\n"
        f"Kết quả phân tích:\n{state['analysis_data']}\n"
        "Báo cáo gồm 3 phần: 1. Tóm tắt điều hành, 2. Phân tích thực trạng, 3. Đề xuất hành động."
    )
    report = llm.invoke(prompt).content
    return {
        "final_report": report,
        "messages": [report],
        "iteration": state.get("iteration", 0) + 1
    }

# 4. SUPERVISOR / PLANNER NODE
PLANNER_PROMPT = """Bạn là Planner trưởng điều phối hệ thống nghiên cứu đa tác tử.
Nhiệm vụ: {task}
Ghi chú nghiên cứu hiện có: {notes}
Dữ liệu phân tích hiện có: {analysis}
Báo cáo cuối: {report}

Hãy xác định bước tiếp theo:
- Chọn 'researcher': nếu chưa có ghi chú hoặc dữ liệu nghiên cứu còn sơ sài.
- Chọn 'analyzer': nếu đã có ghi chú nhưng chưa có phân tích dữ liệu chuyên sâu.
- Chọn 'writer': nếu đã có phân tích và sẵn sàng viết báo cáo.
- Chọn 'done': nếu báo cáo đã hoàn tất.

Chỉ trả về 1 từ duy nhất: researcher, analyzer, writer, hoặc done."""

def planner_node(state: CapstoneResearchState) -> dict:
    if state.get("iteration", 0) >= 6:
        return {"next_step": "done"}
        
    decision = llm.invoke(PLANNER_PROMPT.format(
        task=state["task"],
        notes=state.get("research_notes", "Trống"),
        analysis=state.get("analysis_data", "Trống"),
        report=state.get("final_report", "Trống")
    )).content.strip().lower()
    
    for valid in ["researcher", "analyzer", "writer", "done"]:
        if valid in decision:
            return {"next_step": valid}
    return {"next_step": "done"}

def route_planner(state: CapstoneResearchState) -> str:
    step = state.get("next_step", "done")
    if step in ["researcher", "analyzer", "writer"]:
        return step
    return END

# 5. XÂY DỰNG ĐỒ THỊ
workflow = StateGraph(CapstoneResearchState)
workflow.add_node("planner", planner_node)
workflow.add_node("researcher", researcher_node)
workflow.add_node("analyzer", analyzer_node)
workflow.add_node("writer", writer_node)

workflow.add_edge(START, "planner")
workflow.add_conditional_edges(
    "planner",
    route_planner,
    {"researcher": "researcher", "analyzer": "analyzer", "writer": "writer", END: END}
)

workflow.add_edge("researcher", "planner")
workflow.add_edge("analyzer", "planner")
workflow.add_edge("writer", "planner")

# 6. COMPILE VỚI CHECKPOINTER VÀ HITL
checkpointer = MemorySaver()
app = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["writer"]  # Ngắt trước khi Writer chấp bút để con người duyệt dàn ý dữ liệu!
)
```

---

## 4. Tiêu chí nghiệm thu Đồ án Capstone (Evaluation Rubric)

Đồ án được đánh giá trên thang điểm 100 dựa trên cả 4 chiều đã học ở Bài 5:

| Hạng mục đánh giá | Trọng số | Tiêu chí cụ thể |
| :--- | :--- | :--- |
| **1. Kiến trúc State Graph & HITL** | 30% | Graph phân tách rõ ràng Supervisor và Workers; State TypedDict thiết kế tường minh; tích hợp thành công Checkpointer (`MemorySaver`/`SqliteSaver`) và cơ chế phê duyệt Human-in-the-loop. |
| **2. Tích hợp Tool & Giao thức MCP** | 25% | Kết nối thành công Vector DB retrieval từ Module I; triển khai ít nhất 1 Custom FastMCP Server hợp chuẩn; tool có xử lý lỗi `try/except` không làm crash đồ thị. |
| **3. Trajectory & Quản trị Context** | 25% | Áp dụng nguyên tắc nén context 40–60%; bẻ gãy vòng lặp vô tận bằng `iteration` limit; chuỗi trajectory mạch lạc không thừa bước lặp. |
| **4. Báo cáo chiến lược cuối cùng** | 20% | Nội dung sâu sắc, đúng cấu trúc nghiệp vụ; trích dẫn nguồn chuẩn xác, không bị hallucination số liệu. |

---

# Bài 8: Workshop & Mock Interview Thực chiến

## Tổng quan
Buổi tổng kết khép lại toàn bộ Module II, tập trung vào hai trụ cột chính:
1. **Capstone Showcase:** Trình diễn đồ án thực tế trước hội đồng chuyên môn.
2. **Góc nhìn thị trường & Phỏng vấn mô phỏng (Mock Interview):** Chuẩn bị tâm thế, kỹ năng phản biện kỹ thuật để ứng tuyển thành công vào vị trí **AI Agent Engineer / Senior LLM Engineer** năm 2026.

---

## 1. Quy chuẩn Trình diễn Capstone (Showcase Format)

Mỗi học viên có **10 phút** trình bày trực tiếp theo cấu trúc tiêu chuẩn quốc tế:
- **Phút 1–3: Bối cảnh nghiệp vụ & Thách thức bài toán (Problem Statement):** Vì sao bài toán này bắt buộc phải dùng Multi-Agent mà 1 Single Agent hay RAG truyền thống không thể giải quyết hiệu quả?
- **Phút 4–7: Demo trực tiếp (Live Run & Tracing):** Thực thi hệ thống trực tiếp trên giao diện dòng lệnh hoặc UI; bật màn hình **LangSmith / LangFuse** để minh họa cấu trúc cây trace, luồng điều phối của Supervisor và thời điểm kích hoạt HITL.
- **Phút 8–10: Phản biện kỹ thuật & Q&A (Technical Defense):** Giải trình lý do lựa chọn pattern kiến trúc, chiến lược xử lý lỗi và kế hoạch tối ưu hóa chi phí token trong production.

---

## 2. Toàn cảnh Thị trường AI Agent tại Việt Nam (Landscape 2026)

Theo báo cáo của các tập đoàn công nghệ và startup AI tại Việt Nam:
1. **Sự dịch chuyển từ Chatbot sang Agentic Workflows:** Các doanh nghiệp không còn hào hứng với các chatbot hỏi-đáp tĩnh; làn sóng đầu tư chuyển dịch 100% sang các hệ thống tự động hóa chuỗi hành động (tài chính, kiểm soát rủi ro, vận hành chuỗi cung ứng).
2. **Chuẩn hóa giao thức kết nối (MCP & A2A):** Xu hướng các ngân hàng, sàn TMĐT và cổng thanh toán tại Việt Nam mở các MCP Server nội bộ để cho phép Agent của các phòng ban truy xuất dữ liệu an toàn.
3. **Kỷ luật kiểm thử và vận hành (AgentOps):** Kỹ năng phân tích Trajectory, giám sát loop detection và kiểm soát chi phí token trên LangSmith/LangFuse là yêu cầu bắt buộc của mọi nhà tuyển dụng.

---

## 3. Bộ câu hỏi Phỏng vấn Tổng lực Module II (Senior Agent Engineer Interview)

Dưới đây là 5 câu hỏi phỏng vấn cấp độ Senior tổng hợp toàn bộ Module II giúp bạn tự tin chinh phục nhà tuyển dụng:

> **Q1: Hãy so sánh sự khác biệt bản chất giữa RAG Pipeline (Module I) và ReAct Agent Loop (Module II). Ranh giới quyết định khi nào nên chuyển đổi là gì?**  
> *Gợi ý trả lời:* RAG là pipeline tuyến tính xác định (Retrieve $\rightarrow$ Generate) do lập trình viên định sẵn trong code; LLM không có quyền tự quyết bước tiếp theo. ReAct Agent dùng LLM làm bộ não tự chủ, cho phép nó tự quyết định cần gọi tool nào, gọi bao nhiêu lần, quan sát kết quả trung gian và chỉ dừng lại khi đạt mục tiêu. Ta chuyển sang Agent khi bài toán đòi hỏi suy luận nhiều bước động, cần tương tác với thế giới bên ngoài (side-effect) hoặc không thể biết trước số lượng thông tin cần thu thập.
> 
> **Q2: Trình bày hiện tượng Context Rot. Nếu hệ thống của bạn có context window 128K tokens nhưng bắt đầu suy thoái ở 40K tokens, bạn sẽ áp dụng những kỹ thuật phòng thủ nào?**  
> *Gợi ý trả lời:* Context Rot là hiện tượng chất lượng suy luận suy giảm do Lost-in-the-Middle, Attention Dilution và Distractor Interference dù context chưa đầy. Biện pháp phòng ngừa: (1) Áp dụng nguyên tắc 40–60% chủ động nén/tóm tắt; (2) Re-inject các quy tắc cốt lõi ở cuối context ngay trước lượt gọi LLM; (3) Sử dụng Sub-Agent Isolation để cách ly các tác vụ cào dữ liệu rác, chỉ trả về bản tóm tắt sạch; (4) Giữ 20–30% context làm Safety Buffer.
> 
> **Q3: Khủng hoảng Tool Sprawl là gì và vì sao cấp cho Agent 90 tools lại khiến nó hoạt động kém hơn 5 tools?**  
> *Gợi ý trả lời:* Nạp quá nhiều tool định nghĩa làm phình to context window và loãng không gian chú ý, khiến LLM dễ bị nhầm lẫn giữa các công cụ tương đồng và hallucinate tham số. Giải pháp là áp dụng *Nguyên tắc 5-Tool* (chia thành các agent chuyên gia hẹp), hoặc dùng cơ chế *Progressive Disclosure 3 tầng* kết hợp meta-tool `tool_search` để agent tự tìm công cụ khi cần.
> 
> **Q4: Trong kiến trúc Multi-Agent Hierarchical, làm thế nào để đảm bảo tính toàn vẹn dữ liệu của Shared State khi có nhiều Worker cùng cập nhật?**  
> *Gợi ý trả lời:* Thiết kế State phân quyền rạch ròi: Mỗi Worker chỉ được phép đọc và ghi đè vào trường thuộc trách nhiệm của mình (ví dụ Researcher ghi vào `research_notes`, Analyzer ghi vào `analysis_data`). Đối với lịch sử tin nhắn chung, bắt buộc dùng reducer function như `Annotated[list, add_messages]` để LangGraph tự động append thay vì overwrite.
> 
> **Q5: Giải thích vì sao Task Success Rate 95% chưa đủ để đánh giá một Agent đã sẵn sàng cho Production?**  
> *Gợi ý trả lời:* Task Success chỉ phản ánh đích đến, không phản ánh con đường đi (Trajectory). Một agent có thể đạt đáp án đúng do ăn may sau 20 bước gọi tool lặp vô nghĩa (gây tốn kém chi phí và độ trễ), hoặc tệ hơn là thực hiện các hành động rủi ro (như xóa nhầm dữ liệu rồi tạo lại) mà output cuối cùng trông vẫn đúng. Cần đánh giá thêm 3 chiều: Trajectory Quality (đường đi tối ưu), Tool Accuracy (tham số chuẩn), và Cost & Latency.

