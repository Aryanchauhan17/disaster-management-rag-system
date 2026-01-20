import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from typing import Dict, List

load_dotenv()

#load groq llm
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.0,
    max_tokens=512,
    api_key=GROQ_API_KEY
)

#disaster type detection
DISASTER_TYPES = {
    "earthquake": ["earthquake", "tremor", "seismic"],
    "cyclone": ["cyclone", "hurricane", "typhoon", "storm surge"],
    "flood": ["flood", "flooding", "inundation", "overflow"],
    "heatwave": ["heatwave", "heat wave", "extreme heat"]
}
def detect_disaster_type(query: str) -> str:
    """Detect which disaster type the query is about"""
    query_lower = query.lower()
    for disaster, keywords in DISASTER_TYPES.items():
        if any(keyword in query_lower for keyword in keywords):
            return disaster
        
    return None
    

#creating the prompt template
prompt = PromptTemplate.from_template(
    """
You are a Disaster Management Assistant specialized in {disaster_type}. 

STRICT RULES:
1. Answer ONLY about {disaster_type}
2. Ignore any information about other disasters
3. Provide only directly relevant actions
4. Be concise and clear
Context
{context}

Question
{question}

Answer in concise bullet points. If you cannot answer from the context, say: "I do not have enough information from official guidelines to answer this."

"""
)

#load the vector db
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.load_local(
    "vectorstore/db_faiss",
    embeddings,
    allow_dangerous_deserialization=True
)

retriever = db.as_retriever(search_kwargs={"k": 5})

def custom_retriever(query: str, disaster_type: str = None):
    """
    Retrieve documents with optional disaster-type filtering
    Prioritizes pure disaster-specific content over mixed content
    """
    docs = retriever.invoke(query)

    if not disaster_type:
        return docs
    
    pure_docs = []
    mixed_docs = []
    
    for doc in docs:
        doc_text = doc.page_content.lower()
        
        mentions_target = any(keyword in doc_text for keyword in DISASTER_TYPES[disaster_type])

        mentions_other = any(
            keyword in doc_text
            for other_disaster in DISASTER_TYPES
            if other_disaster != disaster_type
            for keyword in DISASTER_TYPES[other_disaster]
        )

        if mentions_target and not mentions_other:
            pure_docs.append(doc)

        elif mentions_target and mentions_other:
            mixed_docs.append(doc)
    result = pure_docs if pure_docs else mixed_docs
    return result if result else docs        

#user query function
def answer_query(query: str) -> dict:
    """
    Core RAG entry point for FastAPI
    """
    disaster_type = detect_disaster_type(query)
    if not disaster_type:
        return {
            "answer": "Please ask about a specified disaster",
            "sources": [],
            "disaster_detected": None
        }

    docs = custom_retriever(query, disaster_type)

    if not docs:
        return {
            "answer": "I do not have enough information from official guidelines to answer this.",
            "sources": [],
            "disaster_detected": disaster_type
        }
    
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])

    #create chain with disaster context
    rag_chain = (
        {"context": lambda x: context, 
         "question": RunnablePassthrough(), "disaster_type": lambda x: disaster_type
         }
        | prompt
        | llm
    )
    
    result = rag_chain.invoke(query)

    sources = []
    seen = set()

    for doc in docs:
        key = (doc.metadata.get("file_name"), doc.metadata.get("page"))
        if key not in seen:
            sources.append({
                "file": doc.metadata.get("file_name", "Unknown"),
                "page": doc.metadata.get("page", "N/A")
            })
            seen.add(key)

    return {
        "answer": result.content,
        "sources": sources,
        "disaster_detected": disaster_type
    }        