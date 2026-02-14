import os
import re
import requests
import base64


def _get_api_key():
    return os.getenv("MINIMAX_API_KEY", "")


def _get_group_id():
    return os.getenv("MINIMAX_GROUP_ID", "")


def strip_markdown(text: str) -> str:
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'#{1,6}\s*', '', text)
    text = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', text)
    text = re.sub(r'`{1,3}[^`]*`{1,3}', '', text)
    text = re.sub(r'^[-*]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^---+$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def _decode_audio(data: dict) -> bytes | None:
    audio_file = data.get("audio_file")
    if audio_file:
        try:
            return base64.b64decode(audio_file)
        except Exception:
            pass

    audio_hex = data.get("data", {}).get("audio")
    if audio_hex:
        try:
            return bytes.fromhex(audio_hex)
        except Exception:
            pass

    return None


def text_to_speech(text: str) -> bytes | None:
    api_key = _get_api_key()
    group_id = _get_group_id()
    if not api_key or not group_id:
        print("TTS: missing MINIMAX_API_KEY or MINIMAX_GROUP_ID")
        return None

    clean_text = strip_markdown(text)
    if not clean_text:
        return None

    if len(clean_text) > 5000:
        clean_text = clean_text[:5000]
    url = f"https://api.minimax.io/v1/t2a_v2?GroupId={group_id}"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "text": clean_text,
        "model": "speech-02-hd",
        "voice_setting": {
            "voice_id": "English_Trustworthy_Man",
            "speed": 0.95,
            "emotion": "neutral",
        },
        "audio_setting": {
            "format": "mp3",
            "sample_rate": 32000,
            "bitrate": 128000,
            "channel": 1,
        },
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        base_resp = data.get("base_resp", {})
        if base_resp.get("status_code", 0) != 0:
            print(f"TTS API error: {base_resp.get('status_msg', 'unknown')}")
            return None

        audio_bytes = _decode_audio(data)
        if not audio_bytes:
            print(f"TTS: no audio in response. Keys: {list(data.keys())}")
            return None

        return audio_bytes
    except Exception as e:
        print(f"TTS error: {e}")
        return None
