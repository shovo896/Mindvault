from langchain_groq import ChatGroq
from langchain.chains import ConversationalRetrievalChain 
from langchain.memory import ConversationBufferMemory 
from config import Config 

class LLMService:
    def __init__(self):
        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            groq_api_key=Config.GROQ_API_KEY,
            temperature=0.7
        )
        self.memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
        self.conversational_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm, 
            retriever=vector_store.vectorstore_.as_retriever(),  # You can set a retriever here if needed
            memory=self.memory
        )

    def get_response(self, query):
       try : 
           response = self.conversational_chain.run(query)
            return response
       except Exception as e:
            return f"An error occurred while processing the query: {str(e)}"
