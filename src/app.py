import streamlit as st
import streamlit.components.v1 as components
import os
import uuid
import glob
import base64
import datetime
from src.rag import process_and_store_document
from src.memory import (
    get_history, save_message, list_conversations,
    rename_conversation, delete_conversation, set_title_from_first_message
)
from src.graph import app_graph
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(page_title="Chatbot Agrícola", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.block-container { padding: 0 !important; max-width: 100% !important; margin: 0 !important; }
header { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
iframe { width: 100vw; height: 100vh; border: none; }
</style>
""", unsafe_allow_html=True)

def get_img_base64(filepath: str) -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    full_path = os.path.join(base_dir, filepath)
    if not os.path.exists(full_path):
        return ""
    with open(full_path, "rb") as f:
        data = f.read()
    ext = filepath.rsplit(".", 1)[-1].lower()
    mime = "image/svg+xml" if ext == "svg" else f"image/{ext}"
    b64 = base64.b64encode(data).decode("utf-8")
    return f"data:{mime};base64,{b64}"

def load_avatars() -> list[str]:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pattern = os.path.join(base_dir, "public", "images", "avatars", "*.png")
    files = sorted(glob.glob(pattern))
    return [os.path.relpath(f, base_dir) for f in files]

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "user_color" not in st.session_state:
    st.session_state.user_color = "#2b5c3f"
if "ai_color" not in st.session_state:
    st.session_state.ai_color = "#333333"
if "bg_color" not in st.session_state:
    st.session_state.bg_color = "#0e1117"

if "last_nonce" not in st.session_state:
    st.session_state.last_nonce = None

avatars = load_avatars()
default_user_avatar = avatars[0] if avatars else None
default_ai_avatar = avatars[1] if len(avatars) > 1 else default_user_avatar

if "user_avatar" not in st.session_state:
    st.session_state.user_avatar = default_user_avatar
if "ai_avatar" not in st.session_state:
    st.session_state.ai_avatar = default_ai_avatar

frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
chat_component = components.declare_component("chat_ui", path=frontend_dir)

history = get_history(st.session_state.session_id)
conversations = list_conversations()

for msg in history:
    if "timestamp" in msg and hasattr(msg["timestamp"], "isoformat"):
        msg["timestamp"] = msg["timestamp"].isoformat()
    if msg.get("media_path") and os.path.exists(msg["media_path"]):
        try:
            with open(msg["media_path"], "rb") as f:
                media_bytes = f.read()
                ext = msg["media_path"].rsplit(".", 1)[-1].lower()
                media_type = msg.get("media_type")
                if media_type == "image":
                    mime = f"image/{ext}"
                elif media_type == "audio":
                    mime = "audio/webm" if ext == "webm" else f"audio/{ext}"
                else:
                    mime = "application/octet-stream"
                b64 = base64.b64encode(media_bytes).decode("utf-8")
                msg["media_base64"] = f"data:{mime};base64,{b64}"
        except Exception:
            pass

for conv in conversations:
    if "updated_at" in conv and hasattr(conv["updated_at"], "isoformat"):
        conv["updated_at"] = conv["updated_at"].isoformat()

args = {
    "session_id": st.session_state.session_id,
    "history": history,
    "conversations": conversations,
    "user_avatar": get_img_base64(st.session_state.user_avatar) if st.session_state.user_avatar else "",
    "ai_avatar": get_img_base64(st.session_state.ai_avatar) if st.session_state.ai_avatar else "",
    "user_avatar_path": st.session_state.user_avatar,
    "ai_avatar_path": st.session_state.ai_avatar,
    "avatars": [get_img_base64(av) for av in avatars],
    "avatars_paths": avatars,
    "user_color": st.session_state.user_color,
    "ai_color": st.session_state.ai_color,
    "bg_color": st.session_state.bg_color,
    "icons": {
        "wheat": get_img_base64("public/images/icons/wheat_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "add": get_img_base64("public/images/icons/add_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "edit": get_img_base64("public/images/icons/edit_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "delete": get_img_base64("public/images/icons/delete_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "menu": get_img_base64("public/images/icons/menu_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "send": get_img_base64("public/images/icons/send_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "attach": get_img_base64("public/images/icons/attach_file_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "camera": get_img_base64("public/images/icons/add_a_photo_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
        "mic": get_img_base64("public/images/icons/mic_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg"),
    }
}

result = chat_component(args=args, key="chat_app_v1")

if result:
    nonce = result.get("_nonce")
    if nonce and nonce != st.session_state.last_nonce:
        st.session_state.last_nonce = nonce
        action = result.get("action")
        data = result.get("data", {})
        
        if action == "send_message":
            text = data.get("text", "").strip()
            if text:
                save_message(st.session_state.session_id, "user", text)
                
                history_check = get_history(st.session_state.session_id)
                if len([m for m in history_check if m["role"] == "user"]) == 1:
                    set_title_from_first_message(st.session_state.session_id, text)

                messages_for_graph = []
                for msg in get_history(st.session_state.session_id):
                    if msg["role"] == "user":
                        messages_for_graph.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "ai":
                        messages_for_graph.append(AIMessage(content=msg["content"]))
                
                state = {"messages": messages_for_graph, "session_id": st.session_state.session_id}
                try:
                    app_graph.invoke(state)
                except Exception as e:
                    print(f"Erro Crítico de Invocação: {e}")
                    save_message(st.session_state.session_id, "ai", "Ocorreu um erro interno de comunicação.")
                
                st.rerun()

        elif action == "upload_file":
            file_name = data.get("file_name", "upload")
            mime_type = data.get("mime_type", "")
            base64_data = data.get("data", "")
            if "," in base64_data:
                base64_data = base64_data.split(",")[1]
            
            file_bytes = base64.b64decode(base64_data)
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            safe_name = f"{timestamp}_{file_name}"
            filepath = os.path.join("public", "uploads", safe_name)
            
            with open(filepath, "wb") as f:
                f.write(file_bytes)
                
            try:
                success, msg_response = process_and_store_document(filepath, file_name)
                if success:
                    if mime_type.startswith("image/"):
                        save_message(st.session_state.session_id, "user", "[Imagem Enviada]", media_path=filepath, media_type="image")
                        save_message(st.session_state.session_id, "ai", "Recebi e analisei a sua imagem.")
                    else:
                        save_message(st.session_state.session_id, "user", f"[Arquivo enviado: {file_name}]")
                        save_message(st.session_state.session_id, "ai", f"Recebi o arquivo '{file_name}' e indexei suas informações na minha base de conhecimento.")
                else:
                    save_message(st.session_state.session_id, "ai", f"Tentei processar o arquivo '{file_name}', mas ocorreu um erro: {msg_response}")
            except Exception as e:
                save_message(st.session_state.session_id, "ai", "Erro interno ao processar o arquivo.")
            
            st.rerun()

        elif action == "send_audio":
            base64_data = data.get("data", "")
            if "," in base64_data:
                base64_data = base64_data.split(",")[1]
            
            audio_bytes = base64.b64decode(base64_data)
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            filepath = os.path.join("public", "uploads", f"audio_{timestamp}.webm")
            
            with open(filepath, "wb") as f:
                f.write(audio_bytes)
                
            try:
                from src.rag import groq_client
                with open(filepath, "rb") as file:
                    transcription = groq_client.audio.transcriptions.create(
                      file=(f"audio_{timestamp}.webm", file.read()),
                      model="whisper-large-v3",
                      response_format="text",
                      language="pt"
                    )
                text = transcription.strip()
                hallucinations = ["Legenda Adriana Zanotto", "Amara.org", "Legendas pela comunidade Amara.org", "Legendas:", "Subtitles:"]
                for h in hallucinations:
                    if h in text:
                        text = text.replace(h, "").replace("?", "").strip()
                
                if not text:
                    text_to_save = "[Áudio sem fala audível]"
                else:
                    text_to_save = f"Áudio Transcrito: {text}"
                    
                save_message(st.session_state.session_id, "user", text_to_save, media_path=filepath, media_type="audio")
                    
                if text:
                    messages_for_graph = []
                    for msg in get_history(st.session_state.session_id):
                        if msg["role"] == "user":
                            messages_for_graph.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "ai":
                            messages_for_graph.append(AIMessage(content=msg["content"]))
                    
                    state = {"messages": messages_for_graph, "session_id": st.session_state.session_id}
                    app_graph.invoke(state)
                else:
                    save_message(st.session_state.session_id, "ai", "Não consegui entender o áudio.")
            except Exception as e:
                print(f"Erro ao processar áudio: {e}")
                save_message(st.session_state.session_id, "ai", "Ocorreu um erro ao transcrever o áudio.")
            
            st.rerun()

        elif action == "new_chat":
            st.session_state.session_id = str(uuid.uuid4())
            st.rerun()

        elif action == "switch_chat":
            st.session_state.session_id = data.get("session_id")
            st.rerun()

        elif action == "delete_chat":
            sid = data.get("session_id")
            delete_conversation(sid)
            if sid == st.session_state.session_id:
                st.session_state.session_id = str(uuid.uuid4())
            st.rerun()

        elif action == "rename_chat":
            rename_conversation(data.get("session_id"), data.get("new_title"))
            st.rerun()

        elif action == "update_settings":
            st.session_state.user_color = data.get("user_color", st.session_state.user_color)
            st.session_state.ai_color = data.get("ai_color", st.session_state.ai_color)
            st.session_state.bg_color = data.get("bg_color", st.session_state.bg_color)
            st.rerun()

        elif action == "set_avatar":
            if data.get("role") == "user":
                st.session_state.user_avatar = data.get("avatar_path")
            else:
                st.session_state.ai_avatar = data.get("avatar_path")
            st.rerun()
