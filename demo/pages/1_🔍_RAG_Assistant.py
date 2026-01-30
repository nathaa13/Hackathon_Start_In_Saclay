# demo/pages/1_🔍_RAG_Assistant.py
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.rag_system import SymoneRAGAssistant
from utils.carbon_calculator import CarbonCalculator
from utils.config import config
import pandas as pd

st.set_page_config(page_title="RAG Assistant", page_icon="🔍", layout="wide")

# CSS
st.markdown("""
<style>
    .response-box {
        background-color: #f0f7ff;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1e88e5;
        margin: 10px 0;
    }
    .source-box {
        background-color: #fff3cd;
        padding: 10px;
        border-radius: 5px;
        font-size: 0.9em;
    }
</style>
""", unsafe_allow_html=True)

st.title("🔍 Assistant RAG Symone")
st.markdown("Assistant intelligent basé sur la base de connaissances Symone")

# Initialisation
if 'rag_assistant' not in st.session_state:
    with st.spinner("Initialisation du système RAG..."):
        try:
            st.session_state.rag_assistant = SymoneRAGAssistant()
            st.session_state.rag_assistant.load_symone_data()
            st.success("✅ Système RAG initialisé")
        except Exception as e:
            st.error(f"❌ Erreur d'initialisation: {e}")
            st.info("💡 Assurez-vous d'avoir les fichiers de données ou générez-les avec utils/data_generator.py")

if 'carbon_calc' not in st.session_state:
    st.session_state.carbon_calc = CarbonCalculator()

# Sidebar: Options rapides
with st.sidebar:
    st.markdown("## ⚡ Questions Rapides")
    
    quick_questions = [
        "Comment fonctionne Symone?",
        "Quel est l'impact écologique?",
        "Quelles sont les capacités d'une Symone?",
        "Quels trajets sont disponibles?",
        "Comment est calculée la réduction CO2?",
    ]
    
    selected_quick = st.selectbox(
        "Choisir une question:",
        [""] + quick_questions
    )
    
    st.markdown("---")
    st.markdown("## 📋 Mode")
    mode = st.radio(
        "Type de recherche:",
        ["Question simple", "Optimisation trajet", "Analyse CO2"]
    )

# Interface principale
tab1, tab2, tab3 = st.tabs(["💬 Questions", "🗺️ Optimisation Trajet", "📊 Analyse CO2"])

with tab1:
    st.markdown("### Posez vos questions sur Symone")
    
    question = st.text_input(
        "Votre question:",
        value=selected_quick if selected_quick else "",
        placeholder="Ex: Comment Symone réduit-il les émissions de CO2?"
    )
    
    col1, col2 = st.columns([3, 1])
    with col1:
        search_button = st.button("🔍 Rechercher", type="primary", use_container_width=True)
    with col2:
        clear_button = st.button("🗑️ Effacer", use_container_width=True)
    
    if search_button and question:
        with st.spinner("Recherche en cours..."):
            try:
                if 'rag_assistant' in st.session_state:
                    result = st.session_state.rag_assistant.optimize_route(
                        "",  # pas de départ spécifique pour une question générale
                        "",
                        question
                    )
                    
                    st.markdown('<div class="response-box">', unsafe_allow_html=True)
                    st.markdown("#### 📝 Réponse")
                    st.markdown(result['result'])
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                else:
                    st.error("❌ Système RAG non initialisé")
                    
            except Exception as e:
                st.error(f"❌ Erreur: {e}")

with tab2:
    st.markdown("### Optimisation de Trajet Personnalisée")
    
    col1, col2 = st.columns(2)
    
    with col1:
        departure = st.selectbox(
            "🚩 Ville de départ",
            ["Paris", "Lyon", "Marseille", "Bordeaux", "Lille"]
        )
        
        date = st.date_input("📅 Date du voyage")
        
        passengers = st.number_input(
            "👥 Nombre de passagers",
            min_value=1,
            max_value=20,
            value=2
        )
    
    with col2:
        arrival = st.selectbox(
            "🏁 Ville d'arrivée",
            ["Lyon", "Marseille", "Bordeaux", "Paris", "Lille"]
        )
        
        time_pref = st.selectbox(
            "⏰ Préférence horaire",
            ["Matin", "Après-midi", "Soirée", "Nuit", "Flexible"]
        )
        
        priority = st.selectbox(
            "🎯 Priorité",
            ["Équilibré", "Prix", "Écologie", "Confort", "Rapidité"]
        )
    
    constraints = st.text_area(
        "📝 Contraintes supplémentaires",
        placeholder="Ex: Voyage en famille, besoin de travailler pendant le trajet..."
    )
    
    if st.button("🚀 Optimiser Mon Trajet", type="primary", use_container_width=True):
        with st.spinner("Optimisation en cours..."):
            try:
                full_query = f"""
                Optimise mon trajet de {departure} à {arrival} pour {passengers} personnes.
                Préférence: {time_pref}
                Priorité: {priority}
                Contraintes: {constraints}
                """
                
                if 'rag_assistant' in st.session_state:
                    result = st.session_state.rag_assistant.optimize_route(
                        departure,
                        arrival,
                        full_query
                    )
                    
                    # Affichage des résultats
                    st.success("✅ Optimisation terminée!")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    # Calcul estimatif
                    route_key = f"{departure}-{arrival}"
                    route_info = config.get_route_info(route_key)
                    
                    if route_info:
                        with col1:
                            st.metric(
                                "📏 Distance",
                                f"{route_info['distance']} km"
                            )
                        with col2:
                            st.metric(
                                "⏱️ Durée",
                                f"{route_info['duration']:.1f}h"
                            )
                        with col3:
                            price = config.calculate_price(
                                route_info['distance'],
                                passengers
                            )
                            st.metric(
                                "💰 Prix estimé",
                                f"{price:.2f}€"
                            )
                    
                    st.markdown("---")
                    st.markdown("### 📋 Recommandation Détaillée")
                    st.markdown(result['result'])
                    
                    # Impact CO2
                    if route_info:
                        st.markdown("---")
                        st.markdown("### 🌱 Impact Environnemental")
                        
                        savings = st.session_state.carbon_calc.calculate_savings(
                            'car_individual',
                            'symone_biognv',
                            route_info['distance'],
                            passengers
                        )
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric(
                                "CO2 Économisé",
                                f"{savings['savings_kg']:.1f} kg",
                                f"-{savings['savings_percent']:.0f}%"
                            )
                        with col2:
                            st.metric(
                                "Équivalent Arbres",
                                f"{savings['equivalents']['trees_planted']:.1f}",
                                "arbres/an"
                            )
                        with col3:
                            st.metric(
                                "Km Voiture Économisés",
                                f"{savings['equivalents']['km_car_saved']:.0f} km"
                            )
                
            except Exception as e:
                st.error(f"❌ Erreur: {e}")

with tab3:
    st.markdown("### Analyse Complète d'Impact CO2")
    
    route_select = st.selectbox(
        "🗺️ Choisir un trajet",
        list(config.ROUTES.keys())
    )
    
    passengers_co2 = st.slider(
        "👥 Nombre de passagers",
        1, 20, 15
    )
    
    if st.button("📊 Analyser Impact", type="primary", use_container_width=True):
        route_info = config.get_route_info(route_select)
        
        if route_info:
            # Rapport complet
            report = st.session_state.carbon_calc.generate_report(
                route_select,
                passengers_co2
            )
            
            st.code(report, language=None)
            
            # Comparaison graphique
            st.markdown("### 📊 Comparaison Visuelle")
            
            comparison = st.session_state.carbon_calc.compare_modes(
                route_info['distance'],
                passengers_co2
            )
            
            # Créer DataFrame pour graphique
            df = pd.DataFrame([
                {
                    'Mode': mode.replace('_', ' ').title(),
                    'CO2 par passager (kg)': footprint.co2_per_passenger_kg
                }
                for mode, footprint in comparison.items()
            ])
            
            st.bar_chart(df.set_index('Mode'))
            
            # Détails
            st.markdown("### 📋 Détails par Mode de Transport")
            
            for mode, footprint in comparison.items():
                with st.expander(f"🚗 {mode.replace('_', ' ').title()}"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total CO2", f"{footprint.total_co2_kg:.2f} kg")
                    with col2:
                        st.metric("Par passager", f"{footprint.co2_per_passenger_kg:.2f} kg")
                    with col3:
                        st.metric("Arbres nécessaires", f"{footprint.trees_equivalent:.1f}")

# Info footer
st.markdown("---")
st.info("""
💡 **Comment ça marche?**
Le système RAG (Retrieval-Augmented Generation) combine:
1. 🔍 Recherche sémantique dans la base de connaissances Symone
2. 🤖 Génération de réponses contextuelles avec LLM
3. 📊 Calculs précis d'impact environnemental
""")