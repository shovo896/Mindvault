import os

from dotenv import load_dotenv

load_dotenv()

class Config:
    # Prefer the explicit name, but support the user's existing .env layout.
    # ``OPENAI_API_KEY`` is treated as a Groq key only when GROQ_API_KEY is absent.
    GROQ_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "vector_store")
