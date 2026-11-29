import chromadb
from langchain.vectorstores import Chroma
from langchain_core.embeddings import OpenAIEmbeddings

class VectorStore: 
    def __init__(self, persist_directory: str = "vector_store"):
        self.persist_directory = path.join(persist_directory)
        self.embedding_model = OpenAIEmbeddings()
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection("knowledge_base")
        self.vectorstore = Chroma(
            collection=self.collection,
            embedding_function=OpenAIEmbeddings(),
            persist_directory=self.persist_directory,
        )

    def add_documents(self, documents):
        """Add documents to the vector store."""
        self.vectorstore.add_documents(documents)

    def similarity_search(self, query, k=4):
        """Perform a similarity search in the vector store."""
        return self.vectorstore.similarity_search(query, k=k)