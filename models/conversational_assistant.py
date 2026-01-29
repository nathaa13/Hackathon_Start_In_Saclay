# symone_conversational_assistant.py
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from datetime import datetime

class SymoneConversationalAssistant:
    
    def __init__(self):
        self.llm = ChatOpenAI(temperature=0.7, model="gpt-4")
        self.memory = ConversationBufferMemory()
        
        # Template personnalisé Symone
        template = """
        Tu es l'assistant virtuel de Symone, le service innovant de transport écologique.
        
        Contexte Symone:
        - Transport d'autoroute avec voiture/moto à bord
        - Fonctionnement au BioGNV (écologique)
        - Capacité: 20 passagers, 10 véhicules
        - Confort premium (travail, repos, famille)
        - Réduction CO2 de 75% vs voiture individuelle
        
        Date actuelle: {current_date}
        
        Historique conversation:
        {history}
        
        Utilisateur: {input}
        
        Réponds de manière:
        - Chaleureuse et professionnelle
        - Orientée solution
        - Mettant en avant bénéfices écologiques
        - Précise sur aspects pratiques
        
        Assistant Symone:
        """
        
        self.prompt = PromptTemplate(
            input_variables=["history", "input", "current_date"],
            template=template
        )
        
        self.conversation = ConversationChain(
            llm=self.llm,
            memory=self.memory,
            prompt=self.prompt,
            verbose=True
        )
    
    def chat(self, user_input):
        """Conversation avec contexte"""
        response = self.conversation.predict(
            input=user_input,
            current_date=datetime.now().strftime("%d/%m/%Y")
        )
        return response
    
    def get_booking_recommendation(self, user_preferences):
        """Recommandation personnalisée basée sur préférences"""
        
        pref_summary = f"""
        Préférences utilisateur:
        - Départ: {user_preferences.get('departure', 'Non spécifié')}
        - Arrivée: {user_preferences.get('arrival', 'Non spécifié')}
        - Date: {user_preferences.get('date', 'Flexible')}
        - Heure: {user_preferences.get('time_preference', 'Flexible')}
        - Véhicule: {user_preferences.get('vehicle_type', 'Non spécifié')}
        - Priorités: {user_preferences.get('priorities', 'Confort et écologie')}
        """
        
        recommendation = self.chat(f"""
        Aide-moi à choisir le meilleur trajet Symone.
        {pref_summary}
        
        Propose 2-3 options avec:
        - Horaires et durées
        - Économies CO2 estimées
        - Tarif approximatif
        - Points forts de chaque option
        """)
        
        return recommendation

# Exemple d'utilisation
assistant = SymoneConversationalAssistant()

# Conversation naturelle
print(assistant.chat("Bonjour, je voudrais en savoir plus sur Symone"))
print("\n" + "="*50 + "\n")

print(assistant.chat("Je dois aller de Paris à Marseille la semaine prochaine"))
print("\n" + "="*50 + "\n")

print(assistant.chat("C'est vraiment écologique ?"))
print("\n" + "="*50 + "\n")

# Recommandation personnalisée
preferences = {
    'departure': 'Lyon',
    'arrival': 'Bordeaux',
    'date': '15 février 2026',
    'time_preference': 'soirée',
    'vehicle_type': 'SUV familial',
    'priorities': 'confort famille avec enfants, arriver reposés'
}

recommendation = assistant.get_booking_recommendation(preferences)
print(recommendation)