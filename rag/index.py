from pathlib import Path
import os

# -----------------------------------------
# SET GOOGLE OPENAI-COMPATIBLE ENV VARS
# -----------------------------------------
os.environ["OPENAI_API_KEY"] = "AIzaSyDoNbXh8XRpNcEusyl4JBEDcihqsa_ohLw"
os.environ["OPENAI_API_BASE"] = "https://generativelanguage.googleapis.com/v1beta/openai/"

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

# ------------------------------
# Load PDF
# ------------------------------
pdfpath = Path(__file__).parent / "nodejs.pdf"
loader = PyPDFLoader(file_path=str(pdfpath))
docs = loader.load()

# ------------------------------
# Chunk PDF text
# ------------------------------
text_splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=0)
chunks = text_splitter.split_documents(docs)

# ------------------------------
# Embeddings (Google compatible)
# ------------------------------
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-large"
)

# ------------------------------
# Vector Store (Qdrant)
# ------------------------------
qdrant_url = "http://localhost:6333"
vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embeddings,
    url=qdrant_url,
    collection_name="learning_rag",
)

# ------------------------------
# Test embedding
# ------------------------------
vec = embeddings.embed_query("Hello world")
print("Vector length:", len(vec))
