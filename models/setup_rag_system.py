# setup_rag_system.py
from langchain.document_loaders import PyPDFLoader, CSVLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.llms import OpenAI
import pandas as pd

class SymoneRAGAssistant:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = None
        
    def load_symone_data(self):
        """Charge les données Symone : horaires, trajets, émissions CO2"""
        # Charger PDFs de documentation
        pdf_loader = PyPDFLoader("symone_technical_specs.pdf")
        
        # Charger CSV de données de trajets
        csv_loader = CSVLoader("trajets_emissions.csv")
        
        docs = pdf_loader.load() + csv_loader.load()
        
        # Découper en chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        splits = text_splitter.split_documents(docs)
        
        # Créer vectorstore
        self.vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory="./symone_db"
        )
        
    def create_qa_chain(self):
        """Crée une chaîne Q&A pour répondre aux questions"""
        qa_chain = RetrievalQA.from_chain_type(
            llm=OpenAI(temperature=0),
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(
                search_kwargs={"k": 3}
            ),
            return_source_documents=True
        )
        return qa_chain
    
    def optimize_route(self, departure, arrival, constraints):
        """Optimise un trajet selon critères environnementaux"""
        qa = self.create_qa_chain()
        
        query = f"""
        Propose le meilleur trajet Symone de {departure} à {arrival}.
        Contraintes: {constraints}
        Analyse:
        - Réduction CO2 vs voiture individuelle
        - Temps de trajet optimal
        - Disponibilité des Symones
        - Coût économique et écologique
        """
        
        result = qa({"query": query})
        return result

# Utilisation
assistant = SymoneRAGAssistant()
assistant.load_symone_data()

result = assistant.optimize_route(
    "Paris", 
    "Lyon",
    "voyage en famille, préférence nocturne"
)
print(result)