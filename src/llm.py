import os
from langchain_groq import ChatGroq

def get_llm():
    model_name = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
    return ChatGroq(model_name=model_name, temperature=0)
