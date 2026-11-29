import os

from dotenv import load_dotenv

load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "vector_store")
