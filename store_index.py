from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeVectorStore 
from config import Config
import os 
load_dotenv() 

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY") 
os.environ["PINECONE_API_KEY"] = PINECONE_API_KEY 
