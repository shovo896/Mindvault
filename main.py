from model.vectorstore import VectorStore
from services .storage_service import S3Storage
from services.llm_service import LLMService
from config import Config 
import os
from langchain.document_loaders import DirectoryLoader, TextLoader, 
from langchain.text_splitter import RecursiveCharacterTextSplitter 
import logging 
import tempfile 


vector_store = VectorStore(persist_directory=Config.VECTOR_STORE_DIR)
storage_service = S3Storage() 
llm_service = LLMService(retriever=vector_store.vectorstore.as_retriever()) 




## configure logging 
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)



def process_document(file_path):
    temp_dir = tempfile.mkdtemp() 
    temp_file_path = os.path.join(temp_dir, os.path.basename(file_path)) 
    
try : 
    file_save(temp_path, file_path)
    
    if file_path.endswith(".pdf"):
        loader = DirectoryLoader(temp_dir, glob="*.pdf", loader_cls=PyPDFLoader)
        documents = loader.load() 
    elif file_path.endswith(".txt"): 
        loader = DirectoryLoader(temp_dir, glob="*.txt", loader_cls=TextLoader)
        documents = loader.load()
    else : 
        raise ValueError("Unsupported file type. Only PDF and TXT files are supported.") 
    
    
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200) 
        results = text_splitter.split_documents(documents)
        text_chunks = [doc.page_content for doc in results]

    return text_chunks 


finally: 
    # Clean up the temporary directory
    if os.path.exists(temp_dir):
        for temp_file in os.listdir(temp_dir):
            os.remove(os.path.join(temp_dir, temp_file))
        os.rmdir(temp_dir) 


   






