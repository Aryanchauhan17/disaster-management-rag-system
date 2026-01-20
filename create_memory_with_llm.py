import os
from langchain_community.document_loaders import PyMuPDFLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DATA_PATH = "data"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DB_FAISS_PATH = "vectorstore/db_faiss"
#load pdf files
loader = DirectoryLoader(
    DATA_PATH,
    glob="*.pdf",
    loader_cls=PyMuPDFLoader
)

documents = loader.load()
print("Total pages: ", len(documents))

#add citations
for doc in documents:
    original_source = doc.metadata.get("source", "")
    doc.metadata["authority"] = "NDMA"
    doc.metadata["country"] = "India"
    doc.metadata["file_name"] = os.path.basename(original_source)


#split the text into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " "]
)

chunks = text_splitter.split_documents(documents)
print(f"Total text chunks created: {len(chunks)}")

#create the embeddings
embeddings = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL
)

#store in faiss 
os.makedirs(DB_FAISS_PATH, exist_ok=True)

db = FAISS.from_documents(chunks, embeddings)
db.save_local(DB_FAISS_PATH)

print(f"FAISS vector store saved at : {DB_FAISS_PATH}")

print("🚀 RUNNING UPDATED create_memory_with_llm.py")
