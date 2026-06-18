from datetime import datetime
from src.database import db

def save_message(session_id: str, role: str, content: str, media_path: str = None, media_type: str = None):
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow()
    }
    if media_path:
        message["media_path"] = media_path
    if media_type:
        message["media_type"] = media_type
    
    db.conversations.update_one(
        {"session_id": session_id},
        {
            "$push": {"messages": message},
            "$setOnInsert": {"created_at": datetime.utcnow(), "title": "Nova Conversa"},
            "$set": {"updated_at": datetime.utcnow()}
        },
        upsert=True
    )

def get_history(session_id: str) -> list:
    conversation = db.conversations.find_one({"session_id": session_id})
    if conversation and "messages" in conversation:
        return conversation["messages"]
    return []

def list_conversations() -> list:
    conversations = db.conversations.find(
        {},
        {"session_id": 1, "title": 1, "updated_at": 1, "messages": {"$slice": 1}}
    ).sort("updated_at", -1)
    result = []
    for conv in conversations:
        first_msg = ""
        if conv.get("messages"):
            first_msg = conv["messages"][0].get("content", "")[:40]
        result.append({
            "session_id": conv["session_id"],
            "title": conv.get("title") or first_msg or "Conversa sem título",
            "updated_at": conv.get("updated_at")
        })
    return result

def rename_conversation(session_id: str, new_title: str):
    db.conversations.update_one(
        {"session_id": session_id},
        {"$set": {"title": new_title}}
    )

def delete_conversation(session_id: str):
    db.conversations.delete_one({"session_id": session_id})

def set_title_from_first_message(session_id: str, first_message: str):
    title = first_message[:40] + ("..." if len(first_message) > 40 else "")
    db.conversations.update_one(
        {"session_id": session_id},
        {"$set": {"title": title}},
        upsert=False
    )

def save_structured_memory(key: str, value: str):
    db.user_profile.update_one(
        {"user_id": "default_user"},
        {"$set": {key: value}},
        upsert=True
    )

def get_structured_memory() -> dict:
    profile = db.user_profile.find_one({"user_id": "default_user"})
    if profile:
        profile.pop("_id", None)
        profile.pop("user_id", None)
        return profile
    return {}

