from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
#from dotenv import load_dotenv
#import os
from supabase import create_client
from pathlib import Path
from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv()
app = FastAPI()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")


supabase = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

models = client.models.list()

print("\nAvailable Groq Models:\n")

for model in models.data:
    print(model.id)


class Chat(BaseModel):
    message: str

@app.post("/register")
def registration_page(incoming_data_from_regostrtion_from:dict):
    print(incoming_data_from_regostrtion_from)
    res_from_table = supabase.table("users").insert(incoming_data_from_regostrtion_from).execute()
    if res_from_table.data:
        return{
            "message":"Registration Successful"
        }

@app.post("/login")
def login_chatbot(incoming_data_from_login_from:dict):
    matched_row_from_table = supabase.table("users").select("*").eq("email",incoming_data_from_login_from["email"]).execute()
    print(matched_row_from_table)
    listt =matched_row_from_table.data
    if listt:
        user = listt[0]

        if user["password"] == incoming_data_from_login_from["password"]:
            return {
                "message": "Login Successful",
                "u_id": user["u_id"]
            }
        else:
            return {"message": "Invalid Password"}

    else:
        return {"message": "User Not Found"}

@app.post("/chat")
def chatbot(data: Chat):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": data.message}]
    )

    return {"response": response.choices[0].message.content}