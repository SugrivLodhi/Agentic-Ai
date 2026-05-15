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
    url='http://localhost:6333',
    collection_name="learning_rag"
)

user_query = input("Ask Something:")

# Return Relavant Chunk from Vector DB ,that means even you have thousand chunk in db ,but you will only get relevant chunk from Vector DB
search_result = vector_store.similarity_search(query=user_query)
context = "\n\n\n".join(
    [
        f"Page Content: {result.page_content}\n"
        f"Page Number: {result.metadata['page_label']}\n"
        f"File Location: {result.metadata['source']}"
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

# FIX 4
response = openai_client.chat.completions.create(
    model='gpt-5-nano-2025-08-07',
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]
)

print(f"well done 👍:{response.choices[0].message.content}")