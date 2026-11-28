from langchain.chat_models import ChatOpenAI 
from langchain.chains import ConversationalRetrievalChain 
from langchain.memory import ConversationBufferMemory 
from config import Config 

class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model_name="gpt-oss-120b", 
            openai_api_key=Config.OPENAI_API_KEY, 
            temperature=0.7
        )
        self.memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
        self.conversational_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm, 
            retriever=None,  # You can set a retriever here if needed
            memory=self.memory
        )

    def get_response(self, query):
        response = self.conversational_chain.run(query)
        return response 
