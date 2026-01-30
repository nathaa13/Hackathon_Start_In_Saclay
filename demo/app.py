# demo/app.py - APPLICATION PRINCIPALE AMÉLIORÉE
import streamlit as st
import sys
import os

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config

# Configuration de la page
st.set_page_config(
    page_title="Symone AI Platform",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1e88e5 0%, #43a047 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1e88e5;
    }
    .eco-badge {
        background-color: #43a047;
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
        height: 3em;
        background-color: #1e88e5;
        color: white;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #1565c0;
        border-color: #1565c0;
    }
</style>
""", unsafe_allow_html=True)

# Header principal
st.markdown('<h1 class="main-header">🚌 SYMONE AI PLATFORM</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Système intelligent de gestion et optimisation pour le transport écologique nouvelle génération</p>', unsafe_allow_html=True)

st.markdown("---")

# Section d'accueil
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="🌱 CO2 Économisé (Total)",
        value="2.5 tonnes",
        delta="+15% ce mois"
    )

with col2:
    st.metric(
        label="🚗 Véhicules Transportés",
        value="1,247",
        delta="+8% ce mois"
    )

with col3:
    st.metric(
        label="👥 Passagers",
        value="3,542",
        delta="+12% ce mois"
    )

with col4:
    st.metric(
        label="📈 Taux de Remplissage",
        value="87%",
        delta="+3%"
    )

st.markdown("---")

# Description des modules
st.markdown("## 🎯 Modules Disponibles")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### 🔍 **Assistant RAG**
    Assistant conversationnel intelligent basé sur la documentation Symone.
    - Recherche sémantique dans la base de connaissances
    - Optimisation de trajets personnalisée
    - Calcul d'impact environnemental
    
    ### 🤖 **Système Multi-Agents**
    Orchestration intelligente de plusieurs agents spécialisés:
    - Agent d'optimisation de flotte
    - Agent d'analyse d'émissions
    - Agent de prédiction de demande
    - Décisions stratégiques automatisées
    
    ### 📊 **Prédictions ML**
    Modèles de Machine Learning avancés:
    - Random Forest, XGBoost, Gradient Boosting
    - Prévisions de demande à 14 jours
    - Intervalles de confiance
    - Recommandations opérationnelles
    """)

with col2:
    st.markdown("""
    ### 💬 **Chatbot Conversationnel**
    Assistant virtuel avec mémoire contextuelle:
    - Réponses personnalisées
    - Recommandations de réservation
    - Support client automatisé
    
    ### 📸 **Système de Vision**
    Analyse par vision par ordinateur:
    - Détection automatique des véhicules
    - Estimation de dimensions et poids
    - Optimisation du chargement 2 niveaux
    - Assistance temps réel
    
    ### 🗺️ **Optimiseur de Routes**
    Algorithmes d'optimisation multi-critères:
    - Comparaison prix/temps/écologie
    - Tarification dynamique
    - Recommandations personnalisées
    """)

st.markdown("---")

# À propos de Symone
st.markdown("## 🚌 À Propos de Symone")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    **Symone** révolutionne le transport autoroutier en proposant un service unique :
    
    ✅ **Transportez votre véhicule sans le conduire**
    - Voitures et motos embarquées dans un autocar 2 niveaux
    - Cabine passagers tout confort (20 places)
    - Capacité : jusqu'à 10 véhicules
    
    ✅ **Écologique et Innovant**
    - Fonctionnement au BioGNV (gaz renouvelable)
    - Réduction de 75% des émissions CO2
    - Mutualisation des trajets
    
    ✅ **Confort Premium**
    - Travaillez, reposez-vous ou profitez en famille
    - Arrivez frais et reposé à destination
    - Votre véhicule vous attend à l'arrivée
    
    🎯 **Lancement commercial prévu en 2026**
    """)

with col2:
    st.info("""
    **⚙️ Spécifications Techniques**
    
    🔹 Longueur: 18m
    🔹 2 niveaux de chargement
    🔹 Capacité: 20 passagers
    🔹 10 véhicules max
    🔹 Carburant: BioGNV
    🔹 Émissions: 0.03 kg CO2/km/passager
    """)

st.markdown("---")

# Guide de démarrage
st.markdown("## 🚀 Guide de Démarrage Rapide")

tab1, tab2, tab3 = st.tabs(["📖 Pour Commencer", "🔧 Configuration", "❓ FAQ"])

with tab1:
    st.markdown("""
    ### Comment utiliser cette plateforme?
    
    1. **Explorez les modules** dans la barre latérale gauche
    2. **Commencez par l'Assistant RAG** pour poser des questions
    3. **Testez les prédictions ML** pour voir les capacités d'analyse
    4. **Essayez le système multi-agents** pour l'optimisation de flotte
    
    ### Cas d'usage principaux
    
    🎯 **Opérateurs Symone**
    - Optimisation des plannings
    - Prédiction de la demande
    - Gestion de la flotte
    
    🎯 **Équipe Commerciale**
    - Tarification dynamique
    - Analyse d'impact écologique
    - Arguments de vente
    
    🎯 **Direction**
    - Tableaux de bord décisionnels
    - KPIs environnementaux
    - Stratégie de déploiement
    """)

with tab2:
    st.markdown("""
    ### ⚙️ Configuration Requise
    
    **Clés API nécessaires** (dans `.env`) :
    ```
    OPENAI_API_KEY=sk-...           # Pour GPT-4 (payant)
    GOOGLE_API_KEY=AIza...          # Pour Gemini (gratuit)
    ANTHROPIC_API_KEY=sk-ant-...    # Pour Claude (optionnel)
    ```
    
    **Dépendances Python** :
    ```bash
    pip install -r requirements.txt
    ```
    
    **Données** :
    - Les datasets synthétiques sont générés automatiquement
    - Utilisez `utils/data_generator.py` pour créer plus de données
    """)

with tab3:
    st.markdown("""
    ### ❓ Questions Fréquentes
    
    **Q: Les modèles ML sont-ils entraînés sur données réelles?**
    R: Non, pour le hackathon nous utilisons des données synthétiques réalistes. En production, ils seraient entraînés sur données réelles.
    
    **Q: Quel est le meilleur modèle de prédiction?**
    R: XGBoost offre généralement les meilleures performances (R² > 0.85), mais Random Forest est plus rapide.
    
    **Q: Comment fonctionne le système RAG?**
    R: Il utilise des embeddings pour rechercher dans la documentation, puis un LLM génère une réponse contextuelle.
    
    **Q: Le système peut-il fonctionner en temps réel?**
    R: Oui, tous les modules sont conçus pour des réponses < 5 secondes.
    
    **Q: Les calculs CO2 sont-ils certifiés?**
    R: Les facteurs d'émission sont basés sur des normes européennes (ADEME). Certifications ISO 14064 à venir.
    """)

st.markdown("---")

# Footer
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p><strong>Symone AI Platform</strong> - Hackathon Environnement × IA 2026</p>
    <p>Développé avec ❤️ en Python • Streamlit • LangChain • Scikit-learn</p>
    <p style="font-size: 0.8rem;">🌱 Chaque trajet Symone contribue à la décarbonation du transport</p>
</div>
""", unsafe_allow_html=True)

# Sidebar avec informations utiles
with st.sidebar:
    st.markdown("## 📌 Navigation")
    st.info("""
    Utilisez les pages dans la barre latérale pour accéder aux différents modules.
    """)
    
    st.markdown("## 📊 Statistiques Temps Réel")
    st.markdown(f"""
    - **Routes actives**: {len(config.ROUTES)}
    - **Capacité/Symone**: {config.SYMONE_CAPACITY['passengers']} passagers
    - **Véhicules/Symone**: {config.SYMONE_CAPACITY['cars']} voitures
    """)
    
    st.markdown("## 🔗 Liens Utiles")
    st.markdown("""
    - [Documentation](https://docs.symone.fr)
    - [API Reference](https://api.symone.fr)
    - [Support](mailto:support@symone.fr)
    """)
    
    st.markdown("---")
    st.markdown("### 🎨 Thème")
    st.selectbox("Mode d'affichage", ["Clair", "Sombre"], key="theme")