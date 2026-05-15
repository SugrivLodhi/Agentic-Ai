from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI

load_dotenv()

openai_client = OpenAI()

embeddings_model = OpenAIEmbeddings(
    model="text-embedding-3-large"
)

vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embeddings_model,
    url="http://localhost:6333",
    collection_name="learning_rag"
)


def process_query(query: str):

    print("Search Term:", query)

    search_result = vector_store.similarity_search(query=query)

    context = "\n\n\n".join(
        [
            f"Page Content: {result.page_content}\n"
            f"Page Number: {result.metadata.get('page_label')}\n"
            f"File Location: {result.metadata.get('source')}"
            for result in search_result
        ]
    )

    SYSTEM_PROMPT = f"""
    You are a helpful assistant that answers questions based on available context
    retrieved from a pdf file along with page_label and page number.

    You should only answer the question based on the following context and
    navigate the user to the page number if needed.

    Context:
    {context}
    """

    response = openai_client.chat.completions.create(
        model="gpt-5-nano-2025-08-07",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query}
        ]
    )

    return response.choices[0].message.content