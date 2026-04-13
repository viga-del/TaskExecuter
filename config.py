from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3-8b-8192")
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", 10))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
