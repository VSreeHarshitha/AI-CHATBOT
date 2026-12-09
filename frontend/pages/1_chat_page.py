import streamlit as st
import requests

st.header("Harshitha's RAG Chatbot")

prompt = st.chat_input(
    "Ask something or upload a PDF",
    accept_file=True,
    file_type=["pdf"]
)

if prompt:
    if prompt.files:
        uploaded_file = prompt.files[0]
        files = {
            "incoming_uploaded_pdf": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        }
        response = requests.post("http://127.0.0.1:8000/upload_pdf",files=files)
        if response.status_code == 200:
            result = response.json()
            st.success(result["message"])
            st.write("Total chunks:",result["total_chunks"])
        else:
            st.error(response.text)

    if prompt.text:
        with st.chat_message("user"):
            st.write(prompt.text)
        response = requests.post("http://127.0.0.1:8000/chat",json={"message": prompt.text})

        if response.status_code == 200:
            bot_response = response.json()["response"]
            with st.chat_message("assistant"):
                st.write(bot_response)
        else:
            st.error(response.text)