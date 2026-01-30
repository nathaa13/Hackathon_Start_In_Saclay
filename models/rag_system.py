#rag_system.py
import os
import pandas as pd
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


load_dotenv()

class SymoneRAGAssistant:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = None
        self.persist_directory = "./symone_db"
        self.llm = ChatOpenAI(model_name="gpt-4o", temperature=0)
        
    def load_symone_data(self):
        docs = []
        if os.path.exists("symone_technical_specs.pdf"):
            docs.extend(PyPDFLoader("symone_technical_specs.pdf").load())
        if os.path.exists("trajets_emissions.csv"):
            docs.extend(CSVLoader("trajets_emissions.csv").load())
        
        if not docs:
            return

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(docs)
        
        self.vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        
    def optimize_route(self, departure, arrival, constraints):
        if not self.vectorstore:
            self.load_symone_data()
            
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})

        # Création du template de prompt
        template = """Tu es l'assistant expert de Symone. Utilise le contexte suivant pour répondre à la question.
        Contexte: {context}
        Question: {question}
        Réponse détaillée:"""
        
        prompt = ChatPromptTemplate.from_template(template)

        # Construction de la chaîne moderne (LCEL) - Plus besoin de RetrievalQA !
        rag_chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        query = f"Propose le meilleur trajet Symone de {departure} à {arrival}. Contraintes: {constraints}"
        
        result = rag_chain.invoke(query)
        return {"result": result}

# Utilisation

if __name__ == "__main__":
    assistant = SymoneRAGAssistant()
    assistant.load_symone_data()

    result = assistant.optimize_route(
        "Paris", 
        "Lyon",
        "voyage en famille, préférence nocturne"
    )
    print(result)