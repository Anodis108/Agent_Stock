# -*- coding: utf-8 -*-
import os

module2_path = r"D:\Hoc_Tap\YOURClass\LLM-Engineer-Handbook\module-2-ai-agent.md"

with open(module2_path, "r", encoding="utf-8") as f:
    text = f.read()

pos7 = text.find("# Bài 7: Capstone Project")
assert pos7 != -1, "Bài 7 not found!"

base_text = text[:pos7]

bai7_and_8_content = '''# Bài 7: Capstone Project — Multi-Agent Vietnamese Research Assistant

## Tổng quan

Capstone tích hợp toàn bộ kiến thức của Module II thành một hệ thống multi-agent hoàn chỉnh ở quy mô production. Hệ thống giải quyết bài toán: **Nghiên cứu, phản biện và tổng hợp báo cáo chuyên sâu tự động về một chủ đề kinh tế/công nghệ/pháp lý phức tạp tại Việt Nam**, tích hợp truy vấn tri thức cục bộ từ Vector Store (kế thừa từ Capstone Module I) và dữ liệu tin tức thời gian thực thông qua giao thức MCP (kế thừa từ Bài 4).

```mermaid
graph TD
    subgraph "Hierarchical Multi-Agent Architecture"
        SUPERVISOR["Supervisor / Planner<br/>(Lập dàn ý & Điều phối)"]
        RESEARCHER["Researcher Agent<br/>(Tìm kiếm & Thu thập dữ liệu)"]
        CRITIC["Critic / Analyzer Agent<br/>(Kiểm chứng & Phản biện luận điểm)"]
        WRITER["Writer Agent<br/>(Biên soạn báo cáo Markdown)"]
    end

    USER(["Người dùng"]) -->|Yêu cầu nghiên cứu| SUPERVISOR
    SUPERVISOR -->|Phân rã task| RESEARCHER
    RESEARCHER -->|Dữ liệu thô| CRITIC
    CRITIC -->|Đạt chuẩn xác thực| WRITER
    CRITIC -.->|Phát hiện mâu thuẫn / Thiếu nguồn| RESEARCHER
    WRITER -->|Báo cáo hoàn chỉnh| SUPERVISOR
    SUPERVISOR -->|Trả kết quả| USER

    RESEARCHER --> RAG[("Vector Store<br/>Tài liệu nội bộ & Pháp lý")]
    RESEARCHER --> MCP["FastMCP Server<br/>Vietnamese News Scraper"]
```

---

## 1. 5 Ý tưởng thiết kế Capstone Multi-Agent (Từ Slide Bài giảng)

Slide bài giảng Lesson 15 cung cấp 5 mẫu kiến trúc tiêu biểu để giải quyết các bài toán thực tế khác nhau:

| Dự án Capstone | Mẫu kiến trúc (Pattern) | Cơ chế phối hợp cốt lõi | Tình huống ứng dụng tiêu biểu |
| :--- | :--- | :--- | :--- |
| **1. Trợ lý Nghiên cứu Học thuật** | **Hierarchical (Supervisor)** | Supervisor phân rã câu hỏi $\rightarrow$ Worker thu thập dữ liệu $\rightarrow$ Critic phản biện $\rightarrow$ Writer tổng hợp | Nghiên cứu thị trường, tổng hợp báo cáo tài chính, thẩm định hồ sơ pháp lý |
| **2. Xử lý Ticket Khách hàng** | **Hierarchical + Intent Routing** | Supervisor phân loại intent (kỹ thuật, billing, khiếu nại) $\rightarrow$ Route sang Agent có tool hẹp $\rightarrow$ HITL Escalate | Trung tâm CSKH đa kênh, xử lý khiếu nại hoàn tiền, tự động hóa quy trình nội bộ |
| **3. Lập Kế Hoạch Du Lịch Cá Nhân** | **Swarm (Peer-to-Peer Handoff)** | Flight, Hotel, Itinerary Agent bàn giao ngang hàng mà không qua trung tâm khi có ràng buộc đổi | Ứng dụng đặt tour động, điều phối chuỗi cung ứng, thương lượng lịch hẹn |
| **4. Review Code Tự Động** | **Parallel (Fan-Out / Fan-In)** | Supervisor phát mã nguồn tới 3 Agent song song (Security, Static, Style) rồi merge kết quả | CI/CD Code Quality Gate, kiểm định an toàn bảo mật trước khi merge PR |
| **5. Mô Phỏng Đàm Phán / Tranh Luận** | **Peer-to-Peer Debate Loop** | 2 Agent đại diện cho 2 lập trường đối lập tranh luận qua $N$ vòng, 1 Judge Agent kết luận | Phân tích chính sách, đánh giá rủi ro chiến lược, huấn luyện đàm phán kinh doanh |

> [!NOTE]
> **Dự án chính thức được lựa chọn cài đặt mẫu:** Chúng ta chọn **Ý tưởng 1: Trợ lý Nghiên cứu Đa Agent (Hierarchical Multi-Agent Research Assistant)** vì đây là mô hình ứng dụng đầy đủ nhất: vừa có phân rã bài toán, vừa có phản biện mâu thuẫn thông tin, vừa tích hợp công cụ Vector DB và giao thức MCP.

---

## 2. Thiết kế State Graph & Dòng dữ liệu

### Cấu trúc State chia sẻ (Shared State)

State trung tâm phải phản ánh toàn bộ vòng đời của một phiên nghiên cứu:

```python
from typing import TypedDict, Annotated, List, Literal, Optional
from langgraph.graph.message import add_messages

class ResearchState(TypedDict):
    """Trạng thái chia sẻ trung tâm của hệ thống Multi-Agent."""
    messages: Annotated[list, add_messages]        # Lịch sử hội thoại đầy đủ
    topic: str                                    # Đề tài nghiên cứu ban đầu
    outline: List[str]                            # Các mục tiêu nghiên cứu cần giải quyết
    collected_evidence: List[dict]                # Danh sách dữ liệu/bằng chứng thu thập được
    critique_feedback: Optional[str]              # Đánh giá phản biện từ Critic
    is_sufficient: bool                           # Đã đủ thông tin tin cậy để viết báo cáo chưa?
    final_report: Optional[str]                   # Báo cáo đầu ra hoàn chỉnh dạng Markdown
    iteration_count: int                          # Đếm số vòng lặp nghiên cứu (chống lặp vô tận)
    next_step: Literal["researcher", "critic", "writer", "end"]
```

---

## 3. Cài đặt các Agent Nodes trong LangGraph

### 3.1. Supervisor / Planner Node

Supervisor đóng vai trò trưởng nhóm: đọc câu hỏi người dùng, lên dàn ý 3–4 câu hỏi phụ (sub-queries), và điều phối các worker:

```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

PLANNER_PROMPT = """Bạn là Trưởng nhóm Nghiên cứu Kỹ thuật Cao cấp.
Nhiệm vụ của bạn:
1. Phân rã chủ đề nghiên cứu của người dùng thành danh sách 3 đến 5 câu hỏi cụ thể cần tìm hiểu.
2. Xác định các khía cạnh cần làm rõ (thực trạng, số liệu, rủi ro, bài học kinh nghiệm).
Trả về kết quả danh sách các sub-questions rõ ràng."""

def supervisor_node(state: ResearchState) -> dict:
    """Khởi tạo dàn ý và điều phối bước đi đầu tiên."""
    if not state.get("outline"):
        response = llm.invoke([
            SystemMessage(content=PLANNER_PROMPT),
            HumanMessage(content=f"Chủ đề nghiên cứu: {state['topic']}")
        ])
        sub_topics = [line.strip("- ") for line in response.content.splitlines() if line.strip().startswith("-")]
        return {
            "outline": sub_topics if sub_topics else [state["topic"]],
            "iteration_count": 0,
            "next_step": "researcher"
        }
    
    # Nếu đã có báo cáo hoàn chỉnh từ Writer -> Kết thúc
    if state.get("final_report"):
        return {"next_step": "end"}
        
    return {"next_step": state.get("next_step", "researcher")}
```

### 3.2. Researcher Node: Tích hợp RAG & FastMCP News Tool

Researcher sử dụng phối hợp cả **Vector Store cục bộ** và **Web / News Tool**:

```python
from langchain_core.tools import tool

@tool
def search_local_legal_rag(query: str) -> str:
    """Truy vấn kho tài liệu văn bản quy phạm pháp luật và thông tư nội bộ (Module I)."""
    # Tái sử dụng Vector DB từ Module I Capstone (Qdrant / Chroma)
    return f"[RAG-Local]: Tìm thấy Nghị định 13/2023/NĐ-CP và Luật Giao dịch điện tử 2023 liên quan đến: {query}"

@tool
def search_vietnamese_news(query: str) -> str:
    """Tra cứu tin tức thời sự kinh tế và công nghệ Việt Nam qua giao thức FastMCP."""
    # Gọi tới FastMCP Server chạy nền (Bài 4)
    return f"[FastMCP-News]: Bản tin VnExpress & CafeF: Các doanh nghiệp FinTech đang tăng tốc ứng dụng AI Agent trong năm 2026."

researcher_tools = [search_local_legal_rag, search_vietnamese_news]
researcher_llm = llm.bind_tools(researcher_tools)

def researcher_node(state: ResearchState) -> dict:
    """Thực thi tìm kiếm và tổng hợp các bằng chứng sơ cấp."""
    current_iter = state.get("iteration_count", 0) + 1
    evidence_list = list(state.get("collected_evidence", []))
    
    # Prompt định hướng tìm kiếm dựa trên dàn ý và phản biện của Critic (nếu có)
    critic_notes = state.get("critique_feedback") or "Chưa có phản biện. Hãy tìm hiểu theo dàn ý."
    prompt = f"""Bạn là Chuyên viên Thu thập Dữ liệu (Researcher).
Chủ đề: {state['topic']}
Dàn ý cần làm rõ: {state['outline']}
Lưu ý từ Người phản biện: {critic_notes}
Hãy sử dụng các công cụ tra cứu để thu thập số liệu, dữ liệu thực tế và căn cứ pháp lý."""

    result = researcher_llm.invoke([SystemMessage(content=prompt)] + state["messages"])
    
    # Lưu lại vết bằng chứng
    evidence_list.append({
        "iteration": current_iter,
        "summary": result.content,
        "tool_calls": getattr(result, "tool_calls", [])
    })
    
    return {
        "collected_evidence": evidence_list,
        "iteration_count": current_iter,
        "next_step": "critic"
    }
```

### 3.3. Critic / Analyzer Node: Fact-Checking & Giải quyết Mâu thuẫn

Đây là điểm học cốt lõi từ Slide 2 (`Lesson15.txt`): Xử lý khi thông tin giữa các nguồn đưa ra đánh giá **mâu thuẫn hoặc chưa đủ độ tin cậy**:

```python
CRITIC_PROMPT = """Bạn là Chuyên gia Thẩm định & Phản biện Độc lập (Critic Agent).
Nhiệm vụ của bạn:
1. Đọc toàn bộ các bằng chứng do Researcher thu thập.
2. Kiểm tra tính mâu thuẫn: Có số liệu nào xung đột giữa tin báo chí và văn bản pháp lý không?
3. Kiểm tra tính đầy đủ: Đã trả lời được tất cả các điểm trong dàn ý chưa?
Nếu ĐẠT: Trả về 'STATUS: SUFFICIENT' kèm bản tóm tắt các luận điểm cốt lõi.
Nếu CHƯA ĐẠT: Trả về 'STATUS: INSUFFICIENT' và chỉ rõ lỗ hổng thông tin cần Researcher tìm kiếm bổ sung."""

def critic_node(state: ResearchState) -> dict:
    """Đánh giá độ tin cậy và quyết định tiếp tục nghiên cứu hay viết báo cáo."""
    evidence_text = "\\n---\\n".join([str(e["summary"]) for e in state["collected_evidence"]])
    
    response = llm.invoke([
        SystemMessage(content=CRITIC_PROMPT),
        HumanMessage(content=f"Dàn ý: {state['outline']}\\n\\nBằng chứng thu thập được:\\n{evidence_text}")
    ])
    
    content = response.content
    is_sufficient = "STATUS: SUFFICIENT" in content
    
    # Circuit Breaker: Dù chưa đủ nhưng nếu đã lặp quá 3 vòng -> Ép buộc chuyển sang viết để tránh tốn tiền
    if state["iteration_count"] >= 3:
        is_sufficient = True
        
    return {
        "critique_feedback": content,
        "is_sufficient": is_sufficient,
        "next_step": "writer" if is_sufficient else "researcher"
    }
```

### 3.4. Writer Node: Biên soạn Báo cáo Markdown Chuyên nghiệp

```python
WRITER_PROMPT = """Bạn là Chuyên gia Phân tích Chiến lược & Biên soạn Báo cáo (Writer Agent).
Nhiệm vụ của bạn là dựa trên toàn bộ các bằng chứng đã được thẩm định để tạo ra một bản báo cáo hoàn chỉnh:
- Có Tiêu đề, Tóm tắt điều hành (Executive Summary).
- Phân tích chi tiết từng khía cạnh theo Dàn ý.
- Bảng so sánh hoặc Mermaid chart nếu phù hợp.
- Trích dẫn nguồn cụ thể (RAG Legal DB hoặc News Article).
- Kết luận và khuyến nghị thực thi."""

def writer_node(state: ResearchState) -> dict:
    """Biên soạn báo cáo đầu ra cuối cùng."""
    evidence_text = "\\n---\\n".join([str(e["summary"]) for e in state["collected_evidence"]])
    
    response = llm.invoke([
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(content=f"Chủ đề: {state['topic']}\\nÝ kiến thẩm định: {state['critique_feedback']}\\n\\nDữ liệu:\\n{evidence_text}")
    ])
    
    return {
        "final_report": response.content,
        "next_step": "supervisor"
    }
```

---

## 4. Lắp ráp Đồ thị State Graph Hoàn chỉnh

```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

def route_next(state: ResearchState) -> str:
    """Router điều hướng luồng động dựa trên trạng thái."""
    step = state.get("next_step")
    if step == "end":
        return END
    return step

# Khởi tạo đồ thị
builder = StateGraph(ResearchState)

# Thêm các nodes
builder.add_node("supervisor", supervisor_node)
builder.add_node("researcher", researcher_node)
builder.add_node("critic", critic_node)
builder.add_node("writer", writer_node)

# Thiết lập các cạnh nối và rẽ nhánh
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route_next, {
    "researcher": "researcher",
    "end": END
})

builder.add_edge("researcher", "critic")
builder.add_conditional_edges("critic", route_next, {
    "researcher": "researcher",  # Vòng lặp phản hồi nếu dữ liệu chưa đủ hoặc mâu thuẫn
    "writer": "writer"           # Dữ liệu đạt chuẩn -> Sang bước viết báo cáo
})

builder.add_edge("writer", "supervisor")

# Compile đồ thị cùng Checkpointer
checkpointer = MemorySaver()
research_app = builder.compile(checkpointer=checkpointer)
```

---

## 5. Thử nghiệm Thực tế (Hands-on Execution)

```python
config = {"configurable": {"thread_id": "capstone-session-01"}}

input_payload = {
    "messages": [HumanMessage(content="Nghiên cứu lộ trình tuân thủ bảo vệ dữ liệu cá nhân (Nghị định 13) cho các doanh nghiệp AI Agent tại Việt Nam")],
    "topic": "Tuân thủ Nghị định 13/2023/NĐ-CP cho hệ thống AI Agent",
    "iteration_count": 0
}

# Chạy đồ thị với circuit breaker tối đa 15 bước
result = research_app.invoke(input_payload, config={"recursion_limit": 15, **config})

print("=== BÁO CÁO NGHIÊN CỨU HOÀN CHỈNH ===")
print(result["final_report"])
```

---

# Bài 8: Workshop, Capstone Showcase & Mock Interview Module II

## Tổng quan

Buổi học cuối cùng của Module II đóng vai trò là một **Production Readiness Review**. Tại đây, các dự án Capstone được đưa ra thẩm định trước hội đồng kỹ thuật, đồng thời học viên được trang bị bộ câu hỏi phỏng vấn tuyển dụng thực chiến cho vị trí **Senior AI Agent Engineer**.

---

## 1. Khung thẩm định Capstone Showcase (Rubric 5 Tiêu Chí)

Mỗi dự án Capstone được đánh giá dựa trên thang điểm 100 theo tiêu chuẩn công nghiệp:

| Tiêu chí | Trọng số | Yêu cầu đạt chuẩn (Acceptance Standard) |
| :--- | :---: | :--- |
| **1. Kiến trúc Đồ thị (Graph Architecture)** | **25%** | Lựa chọn đúng Pattern (Hierarchical, Swarm, Parallel); phân tách rõ ràng State, Node, Edge; không có dead-lock. |
| **2. Kiểm soát Vòng lặp & Xử lý lỗi** | **25%** | Có chốt chặn Circuit Breaker (`recursion_limit`); có loop detection; bọc `ToolMessage` khi gặp exception thay vì làm crash hệ thống. |
| **3. Hiệu quả Sử dụng Tool & Context** | **20%** | Áp dụng nguyên tắc 5-Tool hoặc Progressive Disclosure; nén context chủ động theo nguyên tắc 40–60%; không bị Tool Sprawl. |
| **4. Trải nghiệm & Phê duyệt HITL** | **15%** | Tích hợp điểm ngắt `interrupt_before` cho các hành động nguy hiểm (xóa, chuyển tiền, gửi email); hỗ trợ chỉnh sửa State trước khi resume. |
| **5. Đánh giá Quỹ đạo (Trajectory Eval)** | **15%** | Thiết lập bộ Golden Dataset kiểm thử; chạy LLM-as-a-Judge đánh giá tính tối ưu của chuỗi Tool Calls và độ trung thực báo cáo. |

---

## 2. Toàn cảnh thị trường AI Agent tại Việt Nam (Landscape 2026)

> [!IMPORTANT]
> **Các đặc thù sống còn khi triển khai AI Agent tại thị trường Việt Nam:**
> 1. **Dữ liệu phân mảnh & Đa ngữ đi kèm tiếng lóng:** Tài liệu nội bộ thường là hỗn hợp file Word/PDF không chuẩn font, mã hóa Unicode phức tạp, hoặc trao đổi qua Zalo/Telegram. Cần pipeline tiền xử lý và Normalization cực kỳ mạnh trước khi nạp vào Vector DB.
> 2. **Rào cản hạ tầng mạng & Độ trễ (Network Latency):** Việc gọi API liên tục ra nước ngoài (OpenAI/Anthropic US servers) khiến một lượt chạy ReAct 5 bước có thể mất từ 8 – 15 giây. Xu hướng 2026 là triển khai **Mô hình Hybrid**: Dùng model mã nguồn mở nhỏ (7B/14B QLoRA) host tại Datacenter Việt Nam (Viettel/FPT Cloud) cho các tác vụ phân loại/routing, và chỉ gọi Frontier Model (Claude 3.7 / GPT-4.5) cho bước tổng hợp chiến lược.
> 3. **Tính tuân thủ pháp lý (Compliance):** Nghị định 13/2023/NĐ-CP quy định chặt chẽ về dữ liệu cá nhân. Các công cụ Agent tuyệt đối không được tự ý gửi số CCCD, thông tin tài chính của người dùng Việt Nam lên các máy chủ bên ngoài lãnh thổ mà chưa có văn bản chấp thuận.

---

## 3. Bộ câu hỏi phỏng vấn tuyển dụng Senior AI Agent Engineer

Dưới đây là 12 câu hỏi phỏng vấn thực tế chuyên sâu giúp bạn tự tin vượt qua mọi vòng kỹ thuật:

### Nhóm 1: Khái niệm & Lựa chọn Kiến trúc
> **Q1: Khi nào thì một hệ thống RAG trở thành Agentic RAG, và khi nào nên nâng cấp thành Multi-Agent System?**  
> *Gợi ý trả lời:* RAG trở thành Agentic RAG khi nó có các **điểm tự quyết định (Decision Points)** như tự kiểm tra độ phù hợp của chunk, tự quyết định sinh lại query hay tìm web. Cần nâng cấp lên Multi-Agent khi tác vụ có các vai trò đòi hỏi công cụ hoàn toàn tách biệt, context window bị phình to do quá nhiều tài liệu chuyên ngành, hoặc các bước cần được chạy song song / phản biện lẫn nhau (Critic vs Generator).
> 
> **Q2: Phân tích sự đánh đổi (Trade-off) giữa Hierarchical Pattern và Swarm Pattern.**  
> *Gợi ý trả lời:* Hierarchical có Supervisor trung tâm giúp kiểm soát chặt chẽ luồng đi, dễ debug, đảm bảo tính tất định cao và phù hợp cho môi trường doanh nghiệp. Nhược điểm là Supervisor trở thành điểm nghẽn cổ chai (bottleneck) và tốn token điều phối. Swarm phân tán cho phép các Agent bàn giao ngang hàng rất linh hoạt, phù hợp cho các bài toán thương lượng đa chiều nhưng rất khó kiểm soát điểm dừng và dễ phát sinh vòng lặp vô tận.

### Nhóm 2: LangGraph & Quản trị Bộ nhớ
> **Q3: Tại sao cần phân biệt giữa Checkpointer State của LangGraph và Long-term Memory của Agent?**  
> *Gợi ý trả lời:* Checkpointer là cơ chế ở tầng framework kỹ thuật nhằm chụp snapshot toàn bộ State đồ thị tại từng node để phục vụ Time-travel, Replay, Resume phiên làm việc và Human-in-the-loop. Còn Long-term Memory là tầng kiến trúc ứng dụng (User preferences, Semantic knowledge) được lưu trong CSDL/Vector DB độc lập và chỉ được nạp chọn lọc vào Context khi có truy vấn tương thích.
> 
> **Q4: Hiện tượng Context Rot là gì và nó ảnh hưởng ra sao đến Agent chạy dài hạn?**  
> *Gợi ý trả lời:* Context Rot là hiện tượng suy giảm khả năng chú ý và suy luận của LLM khi context window vượt quá 40–50% dung lượng tối đa (do Lost-in-the-middle và nhiễu từ các tool output dài). Với Agent, nó dẫn đến hiện tượng trôi mục tiêu (Goal Drift), quên mất chỉ thị ban đầu và hallucinate tham số gọi tool. Khắc phục bằng cách nén chủ động (Proactive Compaction), tái tiêm System Instruction ở cuối context, và cô lập worker qua các sub-agents riêng biệt.

### Nhóm 3: Công cụ, Bảo mật & Model Context Protocol (MCP)
> **Q5: Giải thích tại sao nạp 90 tools từ một MCP Server lại làm giảm độ chính xác của Agent từ 43% xuống 14%? Bạn khắc phục như thế nào?**  
> *Gợi ý trả lời:* Đó là cuộc khủng hoảng **Tool Sprawl**. Quá nhiều tool definitions làm loãng không gian biểu diễn ngữ nghĩa, chiếm dụng 70% context trước khi bắt đầu và gây nhầm lẫn giữa các hàm có tên tương tự. Giải pháp: Áp dụng *Nguyên tắc 5-Tool* (chia thành nhiều Agent nhỏ), *Tool Retrieval RAG* (chỉ nhúng các tool liên quan), hoặc áp dụng cơ chế *Progressive Disclosure 3 tầng*.
> 
> **Q6: Làm thế nào để đảm bảo tính an toàn tuyệt đối khi Agent có quyền gọi các công cụ thực thi mã lệnh (Code Execution) hoặc xóa dữ liệu?**  
> *Gợi ý trả lời:* Áp dụng phòng thủ chiều sâu 3 lớp: (1) **Cô lập môi trường (Sandboxing)** bằng Docker container không có internet và giới hạn tài nguyên; (2) **Tính lũy đẳng (Idempotency)** với khóa hash chống nhân đôi hành động; (3) **Human-in-the-loop (HITL)** ngắt đồ thị `interrupt_before` để con người xác nhận trước khi hành động có side-effect diễn ra.

### Nhóm 4: Vận hành Production & Đánh giá (Evaluation)
> **Q7: Tại sao đánh giá Agent bắt buộc phải đo lường trên Quỹ đạo (Trajectory Evaluation) thay vì chỉ đánh giá câu trả lời cuối cùng?**  
> *Gợi ý trả lời:* Vì Agent có thể vô tình đưa ra câu trả lời đúng thông qua một chuỗi hành động sai lầm, nguy hiểm hoặc cực kỳ tốn kém (ví dụ: gọi 15 lần tool thừa thãi hoặc đọc nhầm tài liệu bảo mật rồi mới ra kết quả). Trajectory Evaluation giúp phát hiện: số bước dư thừa, tỷ lệ chọn tool chuẩn, và mức độ trung thành với kế hoạch ban đầu.
> 
> **Q8: Thiết kế giải pháp phát hiện vòng lặp vô hạn (Infinite Loop Detection) cho Agent trong production.**  
> *Gợi ý trả lời:* Kết hợp 3 cơ chế: (1) Đặt giới hạn cứng `recursion_limit` trên Graph; (2) Giám sát cửa sổ trượt (sliding window) 3–4 bước gần nhất, nếu phát hiện cùng một tool được gọi với cùng bộ tham số liên tiếp $\rightarrow$ kích hoạt cảnh báo hệ thống; (3) Tiêm một System Warning Message vào context yêu cầu LLM đổi hướng tiếp cận.

---

## 4. Bảng Tổng Hợp Toàn Bộ Module II

```mermaid
graph LR
    M1["Bài 1: Fundamentals<br/>(Brain + Tools + Memory + Loop)"] --> M2["Bài 2: LangGraph<br/>(State Graph, HITL, Checkpointer)"]
    M2 --> M3["Bài 3: Memory<br/>(5 Loại Memory, Context Rot)"]
    M3 --> M4["Bài 4: Tool Design<br/>(5-Tool Rule, MCP Protocol)"]
    M4 --> M5["Bài 5: Evaluation<br/>(Unit Tests, Trajectory Eval)"]
    M5 --> M6["Bài 6: Multi-Agent<br/>(Supervisor, Swarm, Parallel)"]
    M6 --> M7["Bài 7 & 8: Capstone<br/>(Production Showcase & Interview)"]
```

| Bài học | Trọng tâm kỹ thuật | Năng lực cốt lõi đạt được |
| :--- | :--- | :--- |
| **Bài 1** | What Is an AI Agent? | Phân biệt Agent vs Pipeline, 4 thành phần cốt lõi, 6 tầng System Prompt, MCP vs A2A |
| **Bài 2** | Building Agents với LangGraph | Làm chủ StateGraph, Nodes, Edges, ReAct loop, HITL, Checkpointer |
| **Bài 3** | Agent Memory & Context Engineering | 5 tầng bộ nhớ, kiểm soát Context Rot, nguyên tắc 40–60%, Hybrid Memory RAG |
| **Bài 4** | Agentic Tool Design & MCP | Chống Tool Sprawl, Atomic vs Composite, Idempotency, FastMCP Server & Client |
| **Bài 5** | Agent Evaluation & Observability | Đánh giá Trajectory, LLM-as-a-Judge Rubric, OpenTelemetry & LangSmith tracing |
| **Bài 6** | Multi-Agent Systems | 4 mẫu kiến trúc (Sequential, Supervisor, Collaborative, Swarm), Handoff logic |
| **Bài 7** | Capstone: Research Assistant | Xây dựng hệ thống Multi-Agent hoàn chỉnh, tích hợp Vector DB và FastMCP |
| **Bài 8** | Workshop & Mock Interview | Tiêu chí nghiệm thu Capstone, toàn cảnh thị trường Việt Nam 2026, 12 câu hỏi phỏng vấn |
'''

full_text = base_text + bai7_and_8_content

with open(module2_path, "w", encoding="utf-8") as f:
    f.write(full_text)

print("module-2-ai-agent.md Bài 7 and Bài 8 successfully populated!")
