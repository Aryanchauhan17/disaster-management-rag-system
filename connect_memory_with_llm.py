import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough

load_dotenv()

#load groq llm
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.0,
    max_tokens=512,
    api_key=GROQ_API_KEY
)

#creating the prompt template
prompt = PromptTemplate.from_template(
    """
You are a Disaster Management Assistant. 

Answer the questions ONLY using the official guidelines provided in the context.

If the answer is not clearly present, say:
"I do not have enough information from official guidelines to answer this.

Context
{context}

Question
{question}

Answer in clear, step-by-step points.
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

retriever = db.as_retriever(search_kwargs={"k": 8})

#create the rag chain
rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
)

#user query 
while True:
    query = input("\nAsk a disaster-related question (or type exit):")
    if query.lower() == "exit":
        break

    docs = retriever.invoke(query)

    if not docs:
        print("\nANSWER: \n do not have enough information from official guidelines to answer this. ")
        continue

    context_text = "\n\n".join(doc.page_content for doc in docs)

    formatted_prompt = prompt.format(
        context=context_text,
        question=query
    )
    result = llm.invoke(formatted_prompt)

    print("\n answer: \n")
    print(result.content)
    result = rag_chain.invoke(query)

    print("\n Sources:\n")
    seen = set()
    for doc in docs:
        file_name = doc.metadata.get("file_name", "Unknown file")
        page = doc.metadata.get("page", "N/A")

        key = (file_name, page)
        if key not in seen:
            print(f" {file_name} (page {page})")
            seen.add(key)