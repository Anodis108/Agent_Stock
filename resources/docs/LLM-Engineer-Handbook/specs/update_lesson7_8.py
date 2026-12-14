new_lesson_7_8 = """# Bài 7: Capstone Project — Multi-Agent Vietnamese Research Assistant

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
        collected = "\\n".join(new_data)
    else:
        collected = resp.content

    return {
        "research_notes": state.get("research_notes", "") + "\\n" + collected,
        "iteration": state.get("iteration", 0) + 1
    }

def analyzer_node(state: CapstoneResearchState) -> dict:
    """Worker 2: Phân tích số liệu, đánh giá rủi ro và làm sạch dữ liệu."""
    prompt = (
        f"Hãy phân tích và định lượng các thông tin sau cho bài toán '{state['task']}':\\n"
        f"{state['research_notes']}\\n"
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
        f"Viết báo cáo phân tích chiến lược hoàn chỉnh cho đề tài: '{state['task']}'.\\n"
        f"Dữ liệu nghiên cứu:\\n{state['research_notes']}\\n"
        f"Kết quả phân tích:\\n{state['analysis_data']}\\n"
        "Báo cáo gồm 3 phần: 1. Tóm tắt điều hành, 2. Phân tích thực trạng, 3. Đề xuất hành động."
    )
    report = llm.invoke(prompt).content
    return {
        "final_report": report,
        "messages": [report],
        "iteration": state.get("iteration", 0) + 1
    }

# 4. SUPERVISOR / PLANNER NODE
PLANNER_PROMPT = \"\"\"Bạn là Planner trưởng điều phối hệ thống nghiên cứu đa tác tử.
Nhiệm vụ: {task}
Ghi chú nghiên cứu hiện có: {notes}
Dữ liệu phân tích hiện có: {analysis}
Báo cáo cuối: {report}

Hãy xác định bước tiếp theo:
- Chọn 'researcher': nếu chưa có ghi chú hoặc dữ liệu nghiên cứu còn sơ sài.
- Chọn 'analyzer': nếu đã có ghi chú nhưng chưa có phân tích dữ liệu chuyên sâu.
- Chọn 'writer': nếu đã có phân tích và sẵn sàng viết báo cáo.
- Chọn 'done': nếu báo cáo đã hoàn tất.

Chỉ trả về 1 từ duy nhất: researcher, analyzer, writer, hoặc done.\"\"\"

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
"""

file_path = "D:/Hoc_Tap/YOURClass/LLM-Engineer-Handbook/module-2-ai-agent.md"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

start_marker = "# Bài 7: Capstone Project - Multi-Agent Vietnamese Research Assistant"
start_idx = content.find(start_marker)

if start_idx != -1:
    updated = content[:start_idx] + new_lesson_7_8 + "\n"
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(updated)
    print("SUCCESS_LESSON_7_8")
else:
    print("FAILED TO FIND START MARKER")
