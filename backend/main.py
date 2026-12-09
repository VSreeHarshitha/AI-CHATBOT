from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from fastapi import UploadFile, File
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import numpy as np
from supabase import create_client
from pathlib import Path
from dotenv import load_dotenv
import os
import chromadb


load_dotenv()
app = FastAPI()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")
supabase = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="pdf_documents")


#models = client.models.list()

#print("\nAvailable Groq Models:\n")

#for model in models.data:
 #   print(model.id)


class Chat(BaseModel):
    message: str

@app.post("/upload_pdf")
def upload_pdf(incoming_uploaded_pdf: UploadFile = File(...)):
    global document_chunks
    pdf = PdfReader(incoming_uploaded_pdf.file)
    text = ""
    for page in pdf.pages:
        text += page.extract_text() or ""
    chunk_size = 500
    overlap = 50
    document_chunks = []
    for i in range(0, len(text), chunk_size - overlap):
        chunk = text[i:i + chunk_size]

        if chunk.strip():
            document_chunks.append(chunk)
    embeddings = embedding_model.encode(document_chunks)
    collection.upsert(
        documents=document_chunks,
        embeddings=embeddings.tolist(),
        ids=[str(i) for i in range(len(document_chunks))]
    )
    return {
        "message": "PDF uploaded successfully",
        "total_chunks": len(document_chunks),
        "stored_chunks": collection.count()
    }
def retrieve_chunks(question):
    question_embedding = embedding_model.encode([question])
    results = collection.query(query_embeddings=question_embedding.tolist(),n_results=1)
    return results["documents"][0][0]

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
    if collection.count() == 0:
        return {"response": "Please upload a PDF first."}
    context = retrieve_chunks(data.message)
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": f"""
                Answer using the given PDF context.

                If the answer is not available in the PDF,
                say that information is not available.

                Context:
                {context}
                """
            },
            {
                "role": "user",
                "content": data.message
            }
        ]
    )

    return {
        "response": response.choices[0].message.content
    }