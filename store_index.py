from langchain_openai import OpenAIEmbeddings

from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeVectorStore 
from config import Config
import os 
load_dotenv() 

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY") 
os.environ["PINECONE_API_KEY"] = PINECONE_API_KEY


extracted_data=load_pdf_file(data='./data')
text_chunks = split_text_into_chunks(extracted_data, chunk_size=1000, overlap=200)  
embeddings = OpenAIEmbeddings()
pc = PineconeVectorStore.from_texts(
    texts=text_chunks,
    embedding=embeddings,
    index_name="mindvault-index",
    serverless_spec=ServerlessSpec(cpu=1, memory="2Gi"),
) 

pc.create_index(
    name = "mindvault-index",
    dimension=384, 
    metric = "cosine", 
    spec = ServerlessSpec(cpu=1, memory="2Gi",cloud ="aws", region="us-east-1") 
    
    
)  # Create the index if it doesn't exist


## hjuhsd
