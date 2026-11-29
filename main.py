from model.vectorstore import VectorStore
from services .storage_service import S3Storage
from services.llm_service import LLMService
from config import Config 
import os
from langchain.document_loaders import DirectoryLoader, 
from langchain.text_splitter import RecursiveCharacterTextSplitter 
import logging 
import tempfile 


vector_store = VectorStore(persist_directory=Config.VECTOR_STORE_DIR)
storage_service = S3Storage() 
llm_service = LLMService(retriever=vector_store.vectorstore.as_retriever()) 




## configure logging 
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)



