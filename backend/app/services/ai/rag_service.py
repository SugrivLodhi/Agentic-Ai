"""RAG pipeline using LangChain retrieval chain."""

from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.retrievers import BaseRetriever
from pydantic import Field

from app.config import get_settings
from app.services.ai.qdrant_service import QdrantService


class QdrantRetriever(BaseRetriever):
    """Custom LangChain retriever backed by Qdrant vector search."""

    qdrant: QdrantService = Field(default_factory=QdrantService)
    k: int = 5

    class Config:
        arbitrary_types_allowed = True

    def _get_relevant_documents(self, query: str) -> list[Document]:
        hits = self.qdrant.search(query, limit=self.k)
        return [
            Document(
                page_content=hit["text"],
                metadata={
                    "product_id": hit["product_id"],
                    "product_name": hit["product_name"],
                    "chunk_type": hit["chunk_type"],
                    "score": hit["score"],
                },
            )
            for hit in hits
        ]

    async def _aget_relevant_documents(self, query: str) -> list[Document]:
        return self._get_relevant_documents(query)


class RAGService:
    """Retrieval-augmented generation for product Q&A."""

    SYSTEM_PROMPT = """You are SoundForge AI, an expert musical instrument shopping assistant.
Use ONLY the provided product context to answer questions about instruments, specs, pricing, and recommendations.
If the context doesn't contain enough information, say so honestly and suggest browsing the catalog.
Be concise, friendly, and knowledgeable about music gear.
Respond in {language}."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._qdrant = QdrantService()
        self._retriever = QdrantRetriever(qdrant=self._qdrant, k=5)

    def _get_llm(self):
        if not self._settings.openai_api_key:
            return None
        return ChatOpenAI(
            model=self._settings.openai_model,
            openai_api_key=self._settings.openai_api_key,
            openai_api_base=self._settings.openai_base_url,
            temperature=0.3,
        )

    def _fallback_answer(self, query: str, docs: list[Document]) -> str:
        if not docs:
            return (
                "I couldn't find relevant products in our catalog for that question. "
                "Try browsing our product listing or refine your search."
            )
        snippets = []
        seen_products = set()
        for doc in docs[:3]:
            pid = doc.metadata.get("product_id")
            if pid in seen_products:
                continue
            seen_products.add(pid)
            snippets.append(f"• **{doc.metadata.get('product_name')}**: {doc.page_content[:200]}...")
        return (
            f"Based on our catalog, here is what I found for \"{query}\":\n\n"
            + "\n".join(snippets)
            + "\n\n*(Running in offline mode — set OPENAI_API_KEY for full AI responses.)*"
        )

    async def ask(self, question: str, language: str = "en") -> tuple[str, list[dict]]:
        docs = self._retriever._get_relevant_documents(question)
        llm = self._get_llm()

        if llm is None:
            answer = self._fallback_answer(question, docs)
        else:
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", self.SYSTEM_PROMPT),
                    (
                        "human",
                        "Context:\n{context}\n\nQuestion: {input}\n\nProvide a helpful answer:",
                    ),
                ]
            )
            combine_chain = create_stuff_documents_chain(llm, prompt.partial(language=language))
            retrieval_chain = create_retrieval_chain(self._retriever, combine_chain)
            result = await retrieval_chain.ainvoke({"input": question})
            answer = result["answer"]

        sources = []
        seen = set()
        for doc in docs:
            pid = doc.metadata.get("product_id")
            if pid in seen:
                continue
            seen.add(pid)
            sources.append(
                {
                    "product_id": pid,
                    "product_name": doc.metadata.get("product_name"),
                    "chunk_type": doc.metadata.get("chunk_type"),
                    "snippet": doc.page_content[:250],
                }
            )

        return answer, sources
