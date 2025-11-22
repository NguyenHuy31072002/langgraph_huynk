from fastapi import APIRouter
from pydantic import BaseModel
from app.core.qa.graph import build_graph
from fastapi.responses import StreamingResponse
import io
import uuid  # để tạo thread_id ngẫu nhiên nếu không có

router = APIRouter()
qa_graph = build_graph()


# Định nghĩa schema cho request
class QuestionRequest(BaseModel):
    query: str
    session_id: str | None = None  # cho phép client gửi session_id để giữ hội thoại


@router.post("/ask")
async def ask_question(request: QuestionRequest):
    # Nếu client không gửi session_id thì tự tạo random
    thread_id = request.session_id or str(uuid.uuid4())

    # Đúng format: truyền messages thay vì question
    result = await qa_graph.ainvoke(
        {"messages": [{"role": "user", "content": request.query}]},
        config={"configurable": {"thread_id": thread_id}},
    )

    # Lấy tin nhắn cuối cùng do LLM trả về
    messages = result.get("messages", [])
    answer = messages[-1].content if messages else "No answer generated."

    return {
        "question": request.query,
        "answer": answer,
        "thread_id": thread_id,  # trả thread_id để client tái sử dụng
    }


@router.get("/graph")
async def get_graph():
    try:
        # Lấy bytes ảnh PNG từ langgraph
        png_bytes = qa_graph.get_graph().draw_mermaid_png()

        # Stream trả về
        return StreamingResponse(
            io.BytesIO(png_bytes),
            media_type="image/png"
        )
    except Exception as e:
        return {"error": str(e)}

