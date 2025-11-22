# import os
# from typing import Annotated, TypedDict

# from langchain_core.prompts import ChatPromptTemplate
# from langgraph.graph import StateGraph, START, END
# from langgraph.graph.message import add_messages
# from langchain.chat_models import init_chat_model
# from langgraph.checkpoint.memory import InMemorySaver
# from langchain_tavily import TavilySearch
# from langgraph.prebuilt import ToolNode, tools_condition


# class State(TypedDict):
#     messages: Annotated[list, add_messages]


# # Nạp API key từ biến môi trường
# google_api_key = os.getenv("GOOGLE_API_KEY")
# tavily_api_key = os.getenv("TAVILY_API_KEY")

# memory = InMemorySaver()

# # Khởi tạo LLM (Gemini)
# llm = init_chat_model("google_genai:gemini-2.0-flash")

# # Khởi tạo công cụ tìm kiếm Tavily
# tool = TavilySearch(max_results=2, api_key=tavily_api_key)
# tools = [tool]

# llm_with_tools = llm.bind_tools(tools)
# tool_node = ToolNode(tools=tools)


# async def chatbot(state: State):
#     response = await llm_with_tools.ainvoke(state["messages"])
#     return {"messages": [response]}

# def build_graph():
#     """Xây dựng graph LangGraph"""
#     graph_builder = StateGraph(State)
#     graph_builder.add_node("chatbot", chatbot)
#     graph_builder.add_node("tools", tool_node)

#     graph_builder.add_conditional_edges("chatbot", tools_condition)
#     graph_builder.add_edge("tools", "chatbot")
#     graph_builder.add_edge(START, "chatbot")

#     return graph_builder.compile(checkpointer=memory)




import os
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

from langchain.tools.retriever import create_retriever_tool

from langchain_tavily import TavilySearch  # ✅ dùng Tavily thay Brave

from app.core.config.constant import EMBEDDING_MODEL, EMBEDDING_DIMS
from langchain_qdrant import QdrantVectorStore, FastEmbedSparse, RetrievalMode
from langchain_community.embeddings import SentenceTransformerEmbeddings
from qdrant_client import QdrantClient  # ✅ cần import QdrantClient


# ===== State =====
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ===== Memory =====
memory = InMemorySaver()


# ===== LLM =====
llm = init_chat_model("google_genai:gemini-2.0-flash")


# ===== Qdrant retrievers =====
# Dense embedding (giống lúc insert)
base_embeddings = SentenceTransformerEmbeddings(
    model_name="BAAI/bge-large-en-v1.5",
    model_kwargs={"device": "cuda:0"}
)

# ✅ Khởi tạo client
qdrant_client = QdrantClient(url="http://localhost:6333")

# Vectorstore Hybrid 1
vectorstore_1 = QdrantVectorStore.from_existing_collection(
    # client=qdrant_client,
    url="http://localhost:6333",
    collection_name="documents",
    embedding=base_embeddings,
)

# retrievers
retriever1 = vectorstore_1.as_retriever(search_kwargs={"k": 4})

rag_tool_1 = create_retriever_tool(
    retriever1,
    name="retriever_documents",
    description="Tìm kiếm và trả về những thông tin liên quan đến Tài chính trong Qdrant collection 'documents'."
)


# ===== Web search tool (Tavily) =====
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
tavily_tool = TavilySearch(max_results=3, api_key=TAVILY_API_KEY)


# ===== Gom tất cả tools =====
tools = [rag_tool_1, tavily_tool]
tool_node = ToolNode(tools=tools)

llm_with_tools = llm.bind_tools(tools)


# ===== LLM chatbot node =====
async def chatbot(state: State):
    response = await llm_with_tools.ainvoke(state["messages"])
    return {"messages": [response]}


# ===== Build Graph =====
def build_graph():
    """Xây dựng graph LangGraph với RAG1 + RAG2 + Tavily Search"""
    graph_builder = StateGraph(State)

    graph_builder.add_node("chatbot", chatbot)
    graph_builder.add_node("tools", tool_node)

    # Điều kiện: nếu LLM gọi tool thì đi qua "tools", nếu không thì trả lời luôn
    graph_builder.add_conditional_edges("chatbot", tools_condition)
    graph_builder.add_edge("tools", "chatbot")

    graph_builder.add_edge(START, "chatbot")

    return graph_builder.compile(checkpointer=memory)












