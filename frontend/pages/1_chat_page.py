import streamlit as st
import requests

st.header("Chatbot")

user_input = st.chat_input("Your message")

if user_input:

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    # Send message to backend
    response = requests.post(
        "http://127.0.0.1:8000/chat",
        json={"message": user_input}
    )

    if response.status_code == 200:

        bot_response = response.json()["response"]

        # Display chatbot response
        with st.chat_message("assistant"):
            st.write(bot_response)

    else:
        st.error(response.text)