"""
Configuration centralisée pour le projet Symone
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration globale du projet"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Paramètres Symone
    SYMONE_CAPACITY = {
        'passengers': 20,
        'cars': 10,
        'motos': 5,
        'max_weight_bottom': 15000,  # kg
        'max_weight_top': 8000,  # kg
        'length': 18,  # mètres
        'width': 2.5  # mètres
    }
    
    # Émissions CO2 (kg/km/passager)
    EMISSIONS = {
        'car_individual': 0.12,
        'symone_biognv': 0.03,
        'train': 0.05,
        'bus_standard': 0.08
    }
    
    # Routes principales
    ROUTES = {
        'Paris-Lyon': {'distance': 460, 'duration': 4.5},
        'Lyon-Marseille': {'distance': 315, 'duration': 3},
        'Paris-Bordeaux': {'distance': 580, 'duration': 5.5},
        'Lille-Lyon': {'distance': 660, 'duration': 6},
        'Paris-Marseille': {'distance': 775, 'duration': 7},
        'Lyon-Bordeaux': {'distance': 540, 'duration': 5}
    }
    
    # Tarifs dynamiques
    PRICING = {
        'base_price_per_km': 0.08,  # €/km
        'weekend_multiplier': 1.2,
        'holiday_multiplier': 1.5,
        'night_discount': 0.85,
        'early_booking_discount': 0.9  # -10% si réservation >7 jours
    }
    
    # Modèles ML
    ML_CONFIG = {
        'random_forest': {
            'n_estimators': 100,
            'max_depth': 15,
            'min_samples_split': 5,
            'random_state': 42
        },
        'xgboost': {
            'n_estimators': 200,
            'learning_rate': 0.05,
            'max_depth': 6
        }
    }
    
    # Chemins de données
    DATA_DIR = './data'
    RAW_DATA_DIR = f'{DATA_DIR}/raw'
    PROCESSED_DATA_DIR = f'{DATA_DIR}/processed'
    VECTOR_STORE_DIR = f'{DATA_DIR}/vector_stores'
    
    # LLM Configuration
    LLM_MODELS = {
        'gpt4': 'gpt-4o',
        'gpt4_mini': 'gpt-4o-mini',
        'gemini': 'gemini-1.5-flash',
        'claude': 'claude-3-5-sonnet-20241022'
    }
    
    @classmethod
    def get_route_info(cls, route_name):
        """Récupère les infos d'une route"""
        return cls.ROUTES.get(route_name, None)
    
    @classmethod
    def calculate_price(cls, distance, passengers, is_weekend=False, 
                       is_holiday=False, is_night=False, days_advance=0):
        """Calcule le prix dynamique"""
        base = distance * cls.PRICING['base_price_per_km'] * passengers
        
        if is_weekend:
            base *= cls.PRICING['weekend_multiplier']
        if is_holiday:
            base *= cls.PRICING['holiday_multiplier']
        if is_night:
            base *= cls.PRICING['night_discount']
        if days_advance > 7:
            base *= cls.PRICING['early_booking_discount']
        
        return round(base, 2)

# Instance globale
config = Config()