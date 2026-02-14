import os
import uuid
import bcrypt
import streamlit as st

CONVEX_URL = os.getenv("CONVEX_URL", "")

_client = None


def get_convex_client():
    global _client
    if _client is not None:
        return _client
    if not CONVEX_URL:
        return None
    try:
        from convex import ConvexClient
        _client = ConvexClient(CONVEX_URL)
        return _client
    except Exception as e:
        print(f"Convex client init failed: {e}")
        return None


def get_session_id():
    if "convex_session_id" not in st.session_state:
        st.session_state["convex_session_id"] = str(uuid.uuid4())
    return st.session_state["convex_session_id"]


def is_available():
    return bool(CONVEX_URL) and get_convex_client() is not None


def register_user(username, password, display_name=None):
    client = get_convex_client()
    if not client:
        return None, "Service unavailable"
    try:
        pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        result = client.mutation("users:create", {
            "username": username,
            "passwordHash": pw_hash,
            "displayName": display_name or username,
        })
        if result is None:
            return None, "Username already taken"
        return str(result), None
    except Exception as e:
        print(f"Convex register error: {e}")
        return None, str(e)


def login_user(username, password):
    client = get_convex_client()
    if not client:
        return None, "Service unavailable"
    try:
        user = client.query("users:getByUsername", {"username": username})
        if not user:
            return None, "Invalid username or password"
        if not bcrypt.checkpw(password.encode(), user["passwordHash"].encode()):
            return None, "Invalid username or password"
        return {
            "id": str(user["_id"]),
            "username": user["username"],
            "displayName": user.get("displayName", user["username"]),
        }, None
    except Exception as e:
        print(f"Convex login error: {e}")
        return None, str(e)


def list_chats(user_id=None):
    client = get_convex_client()
    if not client:
        return []
    try:
        if user_id:
            chats = client.query("chats:listChatsByUser", {"userId": user_id})
        else:
            session_id = get_session_id()
            chats = client.query("chats:listChats", {"sessionId": session_id})
        return chats or []
    except Exception as e:
        print(f"Convex list_chats error: {e}")
        return []


def save_chat(chat_id, title, messages, user_id=None):
    client = get_convex_client()
    if not client:
        return None
    try:
        session_id = get_session_id()
        msg_list = [{"role": m["role"], "content": m["content"]} for m in messages]

        if chat_id and chat_id.startswith("convex_"):
            convex_id = chat_id.replace("convex_", "")
            try:
                client.mutation("chats:updateChat", {
                    "chatId": convex_id,
                    "title": title,
                    "messages": msg_list,
                })
                return chat_id
            except Exception:
                pass

        create_args = {
            "sessionId": session_id,
            "title": title,
            "messages": msg_list,
        }
        if user_id:
            create_args["userId"] = user_id

        result = client.mutation("chats:createChat", create_args)
        return f"convex_{result}" if result else None
    except Exception as e:
        print(f"Convex save_chat error: {e}")
        return None


def load_chat(chat_id):
    client = get_convex_client()
    if not client or not chat_id:
        return None
    try:
        convex_id = chat_id.replace("convex_", "") if chat_id.startswith("convex_") else chat_id
        chat = client.query("chats:getChat", {"chatId": convex_id})
        return chat
    except Exception as e:
        print(f"Convex load_chat error: {e}")
        return None


def delete_chat(chat_id):
    client = get_convex_client()
    if not client or not chat_id:
        return False
    try:
        convex_id = chat_id.replace("convex_", "") if chat_id.startswith("convex_") else chat_id
        client.mutation("chats:deleteChat", {"chatId": convex_id})
        return True
    except Exception as e:
        print(f"Convex delete_chat error: {e}")
        return False
