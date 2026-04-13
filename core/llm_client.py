from openai import OpenAI
from groq import Groq
from config import LLM_PROVIDER, LLM_MODEL, OPENAI_API_KEY, GROQ_API_KEY
import json


def _get_client():
    if LLM_PROVIDER == "groq":
        return Groq(api_key=GROQ_API_KEY)
    return OpenAI(api_key=OPENAI_API_KEY)


def chat(messages: list[dict], json_mode: bool = False) -> str:
    client = _get_client()
    kwargs = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": 0.2,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content


def chat_json(messages: list[dict]) -> dict:
    raw = chat(messages, json_mode=True)
    return json.loads(raw)
