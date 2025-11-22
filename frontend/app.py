import requests
import streamlit as st

st.title("💬 Chatbot QA Demo")

# API URL (trùng với FastAPI server)
API_URL = "http://127.0.0.1:8000/qa/ask"

# Hàm gọi API QA
def call_qa_api(query, session_id=None):
    payload = {
        "query": query,
        "session_id": session_id
    }
    response = requests.post(API_URL, json=payload, timeout=30)
    if response.status_code != 200:
        raise Exception(f"❌ API lỗi: {response.text}")
    return response.json()


# Lưu trữ lịch sử hội thoại
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = None  # để giữ thread_id từ server


# Hiển thị tin nhắn cũ
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Ô nhập prompt người dùng
if prompt := st.chat_input("Hãy đặt câu hỏi..."):
    user_msg = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_msg)

    # Hiển thị tin nhắn user
    with st.chat_message("user"):
        st.markdown(prompt)

    # Gọi API
    with st.chat_message("assistant"):
        try:
            response = call_qa_api(prompt, st.session_state.session_id)
            reply = response.get("answer", "⚠️ Không có phản hồi.")
            st.session_state.session_id = response.get("thread_id")  # lưu lại để duy trì hội thoại

            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        except Exception as e:
            st.error(str(e))
            st.session_state.messages.append({"role": "assistant", "content": "❌ Đã xảy ra lỗi khi gọi API."})
