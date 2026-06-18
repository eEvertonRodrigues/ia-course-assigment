import os
import io
import PyPDF2
import docx2txt
import chromadb
import base64
from datetime import datetime
from groq import Groq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from src.database import db
from dotenv import load_dotenv

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="agricultural_knowledge")

text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text

def extract_text_from_docx(file_path):
    return docx2txt.process(file_path)

def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def process_audio(file_path):
    with open(file_path, "rb") as file:
        transcription = groq_client.audio.transcriptions.create(
          file=(os.path.basename(file_path), file.read()),
          model="whisper-large-v3",
          prompt="O áudio é sobre agricultura, plantio, colheita, manejo, doenças e pragas agrícolas.",  
          response_format="text",
          language="pt"
        )
    return transcription

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def process_image(file_path):
    # base64_image = encode_image(file_path)
    # chat_completion = groq_client.chat.completions.create(
    #     messages=[
    #         {
    #             "role": "user",
    #             "content": [
    #                 {"type": "text", "text": "Descreva detalhadamente esta imagem focando em aspectos agrícolas (plantas, pragas, doenças, tipo de solo, equipamentos, clima). Extraia também texto da imagem se houver."},
    #                 {
    #                     "type": "image_url",
    #                     "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
    #                 },
    #             ],
    #         }
    #     ],
    #     model="llama-3.2-90b-vision-preview",
    # )
    # return chat_completion.choices[0].message.content
    return "A API do Groq desativou temporariamente o suporte a modelos de visão (Llama Vision). Não foi possível analisar esta imagem de forma automática."

def process_and_store_document(file_path, filename):
    ext = filename.split(".")[-1].lower()
    
    try:
        if ext == "pdf":
            text = extract_text_from_pdf(file_path)
        elif ext in ["docx", "doc"]:
            text = extract_text_from_docx(file_path)
        elif ext == "txt":
            text = extract_text_from_txt(file_path)
        elif ext in ["mp3", "wav", "m4a"]:
            text = process_audio(file_path)
        elif ext in ["png", "jpg", "jpeg"]:
            text = process_image(file_path)
        else:
            return False, f"Formato de arquivo não suportado: {ext}"
            
        chunks = text_splitter.split_text(text)
        
        if not chunks:
            return False, "Nenhum conteúdo extraído."

        doc_meta = {
            "filename": filename,
            "path": file_path,
            "uploaded_at": datetime.utcnow(),
            "chunks_count": len(chunks)
        }
        db.documents.insert_one(doc_meta)
        
        ids = [f"{filename}_{i}_{datetime.now().timestamp()}" for i in range(len(chunks))]
        metadatas = [{"source": filename} for _ in range(len(chunks))]
        
        chunk_embeddings = embeddings.embed_documents(chunks)
        
        collection.add(
            embeddings=chunk_embeddings,
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
        
        return True, "Arquivo processado e vetorizado com sucesso."
        
    except Exception as e:
        return False, str(e)

def retriever(query: str, k: int = 3):
    query_embedding = embeddings.embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    if not results['documents'] or not results['documents'][0]:
        return "Nenhuma informação relevante encontrada no banco de dados."
        
    context = "\n---\n".join(results['documents'][0])
    return context

user_collection = chroma_client.get_or_create_collection(name="user_memory")

def save_user_info(info: str):
    try:
        doc_id = f"user_info_{datetime.now().timestamp()}"
        embedding = embeddings.embed_query(info)
        user_collection.add(
            embeddings=[embedding],
            documents=[info],
            metadatas=[{"source": "user"}],
            ids=[doc_id]
        )
        return "Informação guardada com sucesso."
    except Exception as e:
        return f"Erro ao salvar informação: {e}"

def retrieve_user_info(query: str, k: int = 3):
    try:
        if user_collection.count() == 0:
            return "Nenhuma informação sobre o usuário encontrada."
            
        query_embedding = embeddings.embed_query(query)
        results = user_collection.query(
            query_embeddings=[query_embedding],
            n_results=min(k, user_collection.count())
        )
        if not results['documents'] or not results['documents'][0]:
            return "Nenhuma informação sobre o usuário encontrada."
        return "\n".join(results['documents'][0])
    except Exception as e:
        return f"Erro ao buscar informação: {e}"
