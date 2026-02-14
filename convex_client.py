import os
import uuid
import json
import bcrypt
import psycopg2
import psycopg2.extras
import streamlit as st

DATABASE_URL = os.getenv("DATABASE_URL", "")

_pool = None


def _get_conn():
    global _pool
    if not DATABASE_URL:
        return None
    try:
        if _pool is None or _pool.closed:
            _pool = psycopg2.connect(DATABASE_URL)
            _pool.autocommit = True
        return _pool
    except Exception as e:
        print(f"DB connection failed: {e}")
        _pool = None
        return None


def _execute(query, params=None, fetch=None):
    conn = _get_conn()
    if not conn:
        return None
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, params)
            if fetch == "one":
                return cur.fetchone()
            elif fetch == "all":
                return cur.fetchall()
            return True
    except psycopg2.OperationalError:
        global _pool
        _pool = None
        return None
    except Exception as e:
        print(f"DB query error: {e}")
        return None


def get_session_id():
    if "convex_session_id" not in st.session_state:
        st.session_state["convex_session_id"] = str(uuid.uuid4())
    return st.session_state["convex_session_id"]


def is_available():
    return bool(DATABASE_URL) and _get_conn() is not None


def register_user(username, password, display_name=None):
    if not is_available():
        return None, "Service unavailable"
    try:
        existing = _execute(
            "SELECT id FROM users WHERE username = %s", (username,), fetch="one"
        )
        if existing:
            return None, "Username already taken"

        pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        result = _execute(
            "INSERT INTO users (username, password_hash, display_name) VALUES (%s, %s, %s) RETURNING id",
            (username, pw_hash, display_name or username),
            fetch="one",
        )
        if result:
            return str(result["id"]), None
        return None, "Registration failed"
    except Exception as e:
        print(f"Register error: {e}")
        return None, str(e)


def login_user(username, password):
    if not is_available():
        return None, "Service unavailable"
    try:
        user = _execute(
            "SELECT id, username, password_hash, display_name FROM users WHERE username = %s",
            (username,),
            fetch="one",
        )
        if not user:
            return None, "Invalid username or password"
        if not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
            return None, "Invalid username or password"
        return {
            "id": str(user["id"]),
            "username": user["username"],
            "displayName": user.get("display_name") or user["username"],
        }, None
    except Exception as e:
        print(f"Login error: {e}")
        return None, str(e)


def list_chats(user_id=None):
    if not is_available():
        return []
    try:
        if user_id:
            rows = _execute(
                "SELECT id, title, messages, updated_at FROM chats WHERE user_id = %s ORDER BY updated_at DESC LIMIT 20",
                (int(user_id),),
                fetch="all",
            )
        else:
            session_id = get_session_id()
            rows = _execute(
                "SELECT id, title, messages, updated_at FROM chats WHERE session_id = %s AND user_id IS NULL ORDER BY updated_at DESC LIMIT 20",
                (session_id,),
                fetch="all",
            )
        if not rows:
            return []
        result = []
        for r in rows:
            msgs = r["messages"] if isinstance(r["messages"], list) else json.loads(r["messages"])
            result.append({
                "_id": str(r["id"]),
                "title": r["title"],
                "messages": msgs,
                "updatedAt": int(r["updated_at"].timestamp() * 1000) if r["updated_at"] else 0,
            })
        return result
    except Exception as e:
        print(f"List chats error: {e}")
        return []


def _ownership_clause(user_id=None):
    session_id = get_session_id()
    if user_id:
        return "AND (user_id = %s OR (user_id IS NULL AND session_id = %s))", (int(user_id), session_id)
    return "AND user_id IS NULL AND session_id = %s", (session_id,)


def save_chat(chat_id, title, messages, user_id=None):
    if not is_available():
        return None
    try:
        session_id = get_session_id()
        msg_list = [{"role": m["role"], "content": m["content"]} for m in messages]
        msg_json = psycopg2.extras.Json(msg_list)

        if chat_id and chat_id.startswith("db_"):
            db_id = int(chat_id.replace("db_", ""))
            clause, clause_params = _ownership_clause(user_id)
            _execute(
                f"UPDATE chats SET title = %s, messages = %s, updated_at = NOW() WHERE id = %s {clause}",
                (title, msg_json, db_id) + clause_params,
            )
            return chat_id

        user_id_int = int(user_id) if user_id else None
        result = _execute(
            "INSERT INTO chats (session_id, user_id, title, messages) VALUES (%s, %s, %s, %s) RETURNING id",
            (session_id, user_id_int, title, msg_json),
            fetch="one",
        )
        return f"db_{result['id']}" if result else None
    except Exception as e:
        print(f"Save chat error: {e}")
        return None


def load_chat(chat_id, user_id=None):
    if not is_available() or not chat_id:
        return None
    try:
        db_id = int(chat_id.replace("db_", "")) if chat_id.startswith("db_") else int(chat_id)
        clause, clause_params = _ownership_clause(user_id)
        row = _execute(
            f"SELECT id, title, messages, updated_at FROM chats WHERE id = %s {clause}",
            (db_id,) + clause_params,
            fetch="one",
        )
        if not row:
            return None
        msgs = row["messages"] if isinstance(row["messages"], list) else json.loads(row["messages"])
        return {
            "_id": str(row["id"]),
            "title": row["title"],
            "messages": msgs,
            "updatedAt": int(row["updated_at"].timestamp() * 1000) if row["updated_at"] else 0,
        }
    except Exception as e:
        print(f"Load chat error: {e}")
        return None


def delete_chat(chat_id, user_id=None):
    if not is_available() or not chat_id:
        return False
    try:
        db_id = int(chat_id.replace("db_", "")) if chat_id.startswith("db_") else int(chat_id)
        clause, clause_params = _ownership_clause(user_id)
        _execute(
            f"DELETE FROM chats WHERE id = %s {clause}",
            (db_id,) + clause_params,
        )
        return True
    except Exception as e:
        print(f"Delete chat error: {e}")
        return False
