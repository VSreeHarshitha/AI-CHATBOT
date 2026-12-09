import streamlit as st

login_page = st.Page("app.py", title="Login")
chat_page = st.Page("pages/1_chat_page.py", title="Chat")

pg = st.navigation([login_page, chat_page])
pg.run()