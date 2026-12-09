import streamlit as st
import requests
from supabase import create_client
import os

st.title("Harshitha's Chatbot")
t1, t2 = st.tabs(["Login","Register"])

with t1:
    with st.form("Login"):
        email=st.text_input("Email",placeholder = "enter your registered email")
        password = st.text_input("Password",placeholder= "enter your password",type = "password")
        login = st.form_submit_button("lOGIN")

        if login:
            payload = {
                "email" : email,
                "password": password
            }
            res_from_main= requests.post("http://127.0.0.1:8000/login", json=payload)
            if res_from_main.status_code == 200:
                main_res=res_from_main.json()
                st.write(main_res)
                st.switch_page("pages/1_chat_page.py")


with t2:
    with st.form("Registration"):
       first_name = st.text_input("First_name",placeholder="Enter your First Name")
       last_name = st.text_input("Last_name",placeholder = "Enter your Last Name")
       email = st.text_input("Email",placeholder = "Enter your gmail")
       password = st.text_input("Password",placeholder = "Enter your password",type = "password")
       c_password = st.text_input("Confirm_Password",placeholder = "confirm your password",type = "password")
       register = st.form_submit_button("Register")

       if register:
           payload={
               "first_name":first_name,
               "last_name":last_name,
               "email": email,
               "password": password,
               "c_password": c_password
           }
           
           if password == c_password:
               res_from_main = requests.post("http://127.0.0.1:8000/register",json = payload)
               

               if res_from_main.status_code == 200:
                   main_res=res_from_main.json()
                   st.write(main_res)
               else :
                   st.error("Passwords don not match")