#multi_agent_fleet_system.py
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Import spécifique pour Google Gemini
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# Charger la clé API du fichier .env
load_dotenv()

class FleetOptimizationAgent:
    def __init__(self):
        # Passage à Gemini 1.5 Flash (Gratuit et rapide)
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
        
    def calculate_optimal_loading(self, vehicles, symone_capacity):
        prompt = f"""
        Optimise le chargement de cette Symone:
        - Capacité: {symone_capacity['voitures']} voitures, {symone_capacity['motos']} motos
        - Véhicules en attente: {vehicles}
        
        Objectifs: Maximiser le remplissage, équilibrer le poids, minimiser l'attente.
        Retourne un plan de chargement clair.
        """
        response = self.llm.invoke(prompt)
        return response.content

class EmissionsAnalysisAgent:
    def __init__(self):
        # Utilisation de Gemini pour l'analyse
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
        
    def analyze_carbon_savings(self, route_data):
        car_emissions = 0.12  
        symone_emissions = 0.03  
        
        distance = route_data['distance_km']
        passengers = route_data['passengers']
        
        classic_emissions = car_emissions * distance * passengers
        symone_emissions_total = symone_emissions * distance * passengers
        savings = classic_emissions - symone_emissions_total
        
        analysis = f"""
        📊 Analyse d'impact - Trajet {route_data['route']}
        Distance: {distance} km | Passagers: {passengers}
        Économie réalisée: {savings:.2f} kg CO2 ({(savings/classic_emissions*100):.1f}%)
        """
        return analysis

class DemandPredictionAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.3)
    
    def predict_demand(self, historical_data, date, route):
        context_prompt = f"""
        Analyse la demande prévisible pour Symone:
        Route: {route} | Date: {date}
        Données historiques: {historical_data}
        Estime le nombre de réservations et le niveau de confiance.
        """
        prediction = self.llm.invoke(context_prompt)
        return prediction.content

class OrchestratorAgent:
    def __init__(self):
        self.fleet_agent = FleetOptimizationAgent()
        self.emissions_agent = EmissionsAnalysisAgent()
        self.demand_agent = DemandPredictionAgent()
        # Orchestrateur sous Gemini
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    
    def make_decision(self, situation):
        # 1. Prédire demande
        demand = self.demand_agent.predict_demand(
            situation['historical'],
            situation['date'],
            situation['route']
        )
        
        # 2. Optimiser flotte
        loading = self.fleet_agent.calculate_optimal_loading(
            situation['vehicles'],
            situation['capacity']
        )
        
        # 3. Analyser impact
        emissions = self.emissions_agent.analyze_carbon_savings(
            situation['route_data']
        )
        
        # 4. Synthèse finale
        synthesis_prompt = f"""
        Synthétise ces analyses pour Symone:
        DEMANDE: {demand}
        CHARGEMENT: {loading}
        IMPACT: {emissions}
        
        Donne une recommandation stratégique finale.
        """
        decision = self.llm.invoke(synthesis_prompt)
        
        return {
            'demand_forecast': demand,
            'loading_plan': loading,
            'emissions_analysis': emissions,
            'final_decision': decision.content
        }

# --- TEST ---
if __name__ == "__main__":
    orchestrator = OrchestratorAgent()

    situation = {
        'date': datetime(2026, 7, 15),
        'route': 'Paris-Lyon',
        'historical': "Moyenne de 20 réservations par jour sur ce trajet.",
        'vehicles': [
            {'type': 'voiture', 'size': 'berline'},
            {'type': 'voiture', 'size': 'SUV'}
        ],
        'capacity': {'voitures': 10, 'motos': 5},
        'route_data': {
            'route': 'Paris-Lyon',
            'distance_km': 460,
            'passengers': 18
        }
    }

    decision = orchestrator.make_decision(situation)
    print("=== DÉCISION FINALE ===")
    print(decision['final_decision'])