from typing import Optional

from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_core.messages import HumanMessage
from langchain_core.retrievers import BaseRetriever
from langchain_groq import ChatGroq

from config import Config


class LLMService:
    """Chat service backed by Groq, with optional retrieval augmentation."""

    def __init__(self, retriever: Optional[BaseRetriever] = None) -> None:
        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not configured. Add it to your .env file.")

        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            groq_api_key=Config.GROQ_API_KEY,
            temperature=0.7,
        )
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
        )
        self.conversational_chain = None

        if retriever is not None:
            self.conversational_chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=retriever,
                memory=self.memory,
            )

    def get_response(self, query: str) -> str:
        """Return a response, using retrieval when a retriever was provided."""
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if self.conversational_chain is not None:
            response = self.conversational_chain.invoke({"question": query})
            return response["answer"]

        chat_history = self.memory.load_memory_variables({})["chat_history"]
        response = self.llm.invoke([*chat_history, HumanMessage(content=query)])
        answer = str(response.content)
        self.memory.save_context({"input": query}, {"output": answer})
        return answer
