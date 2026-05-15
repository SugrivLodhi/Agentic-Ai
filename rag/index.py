from dotenv import load_dotenv
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
pdf_path = Path(__file__).parent / "nodejs.pdf"
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
load_dotenv()
#Load this file into python program (It could be any kind of data ,not only pdf)
loader = PyPDFLoader(file_path=pdf_path)
docs =loader.load()

#split doc into smaller chunk
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=400
)

chunks = text_splitter.split_documents(documents=docs)

# Ebedding phase

embeddings_model = OpenAIEmbeddings(
    model="text-embedding-3-large"
)

vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embeddings_model,
    url='http://localhost:6333',
    collection_name="learning_rag"
)

print("embedding is done")
