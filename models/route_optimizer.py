"""
Optimiseur de routes intelligent pour Symone
Combine ML, heuristiques et LLM pour l'optimisation
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from dataclasses import dataclass
from utils.config import config
from utils.carbon_calculator import CarbonCalculator


@dataclass
class RouteOption:
    """Représente une option de trajet"""
    departure: str
    arrival: str
    departure_time: datetime
    arrival_time: datetime
    duration_hours: float
    distance_km: float
    price_euros: float
    co2_saved_kg: float
    capacity_available: int
    comfort_score: float  # 0-10
    eco_score: float  # 0-10
    
    def __repr__(self):
        return (f"🚌 {self.departure} → {self.arrival}\n"
                f"   ⏰ {self.departure_time.strftime('%H:%M')} - {self.arrival_time.strftime('%H:%M')}\n"
                f"   💰 {self.price_euros:.2f}€ | 🌱 {self.co2_saved_kg:.1f}kg CO2 économisés\n"
                f"   🪑 {self.capacity_available} places disponibles")


class RouteOptimizer:
    """Optimiseur de routes multi-critères"""
    
    def __init__(self):
        self.carbon_calc = CarbonCalculator()
        
    def find_optimal_routes(self, 
                           departure: str,
                           arrival: str,
                           date: datetime,
                           passengers: int = 1,
                           preferences: Dict = None) -> List[RouteOption]:
        """
        Trouve les meilleures options de trajet selon préférences
        
        Args:
            departure: Ville de départ
            arrival: Ville d'arrivée
            date: Date du voyage
            passengers: Nombre de passagers
            preferences: Dict avec 'priority' (price/eco/comfort/time)
        """
        
        # Route directe
        route_key = f"{departure}-{arrival}"
        route_info = config.get_route_info(route_key)
        
        if not route_info:
            # Chercher route inverse
            route_key = f"{arrival}-{departure}"
            route_info = config.get_route_info(route_key)
            
        if not route_info:
            return []
        
        options = []
        
        # Générer plusieurs créneaux horaires
        time_slots = [
            ('06:00', 'morning', 1.0),    # Matin
            ('09:00', 'morning', 1.1),    # Matinée
            ('14:00', 'afternoon', 1.05), # Après-midi
            ('18:00', 'evening', 1.15),   # Soirée (plus demandé)
            ('22:00', 'night', 0.85),     # Nuit (moins cher)
        ]
        
        for time_str, period, price_mult in time_slots:
            departure_time = datetime.combine(date, 
                                            datetime.strptime(time_str, '%H:%M').time())
            arrival_time = departure_time + timedelta(hours=route_info['duration'])
            
            # Calcul du prix
            is_weekend = date.weekday() in [5, 6]
            base_price = config.calculate_price(
                route_info['distance'],
                passengers,
                is_weekend=is_weekend,
                is_night=(period == 'night')
            )
            final_price = base_price * price_mult
            
            # Calcul CO2 économisé
            savings = self.carbon_calc.calculate_savings(
                'car_individual',
                'symone_biognv',
                route_info['distance'],
                passengers
            )
            
            # Capacité disponible (simulée selon heure)
            if period == 'evening':
                capacity_available = np.random.randint(2, 8)
            elif period == 'night':
                capacity_available = np.random.randint(10, 18)
            else:
                capacity_available = np.random.randint(5, 15)
            
            # Scores
            comfort_score = self._calculate_comfort_score(period, capacity_available)
            eco_score = self._calculate_eco_score(savings['savings_kg'])
            
            option = RouteOption(
                departure=departure,
                arrival=arrival,
                departure_time=departure_time,
                arrival_time=arrival_time,
                duration_hours=route_info['duration'],
                distance_km=route_info['distance'],
                price_euros=round(final_price, 2),
                co2_saved_kg=round(savings['savings_kg'], 2),
                capacity_available=capacity_available,
                comfort_score=comfort_score,
                eco_score=eco_score
            )
            
            options.append(option)
        
        # Trier selon préférences
        if preferences and 'priority' in preferences:
            options = self._sort_by_preference(options, preferences['priority'])
        
        return options
    
    def _calculate_comfort_score(self, period: str, capacity: int) -> float:
        """Calcule un score de confort (0-10)"""
        base_score = 7.0
        
        # Moins de monde = plus confortable
        if capacity > 15:
            base_score += 2.0
        elif capacity > 10:
            base_score += 1.0
        
        # Nuit = moins confortable pour certains
        if period == 'night':
            base_score -= 1.0
        
        return min(10.0, base_score)
    
    def _calculate_eco_score(self, co2_saved: float) -> float:
        """Calcule un score écologique (0-10)"""
        # Normalisé: 50kg CO2 = score 10
        return min(10.0, (co2_saved / 50) * 10)
    
    def _sort_by_preference(self, options: List[RouteOption], 
                           priority: str) -> List[RouteOption]:
        """Trie les options selon la priorité"""
        
        if priority == 'price':
            return sorted(options, key=lambda x: x.price_euros)
        elif priority == 'eco':
            return sorted(options, key=lambda x: -x.eco_score)
        elif priority == 'comfort':
            return sorted(options, key=lambda x: -x.comfort_score)
        elif priority == 'time':
            return sorted(options, key=lambda x: x.duration_hours)
        else:
            # Par défaut: équilibre
            return sorted(options, 
                        key=lambda x: -(x.eco_score + x.comfort_score - x.price_euros/100))
    
    def compare_with_alternatives(self, route_option: RouteOption) -> Dict:
        """Compare une option Symone avec d'autres modes de transport"""
        
        alternatives = {}
        
        # Voiture personnelle
        car_time = route_option.duration_hours  # Même durée approximative
        car_fuel_cost = route_option.distance_km * 0.08  # 8 centimes/km essence
        car_toll = route_option.distance_km * 0.12  # Péages
        car_total = car_fuel_cost + car_toll
        
        car_co2 = route_option.distance_km * config.EMISSIONS['car_individual']
        
        alternatives['car'] = {
            'cost': car_total,
            'time_hours': car_time,
            'co2_kg': car_co2,
            'comfort': 7,  # Confort personnel
            'flexibility': 10  # Très flexible
        }
        
        # Train (si disponible - estimation)
        train_cost = route_option.price_euros * 1.2  # Souvent plus cher
        train_time = route_option.duration_hours * 0.9  # Un peu plus rapide
        train_co2 = route_option.distance_km * config.EMISSIONS['train']
        
        alternatives['train'] = {
            'cost': train_cost,
            'time_hours': train_time,
            'co2_kg': train_co2,
            'comfort': 8,
            'flexibility': 6  # Horaires fixes
        }
        
        # Bus standard
        bus_cost = route_option.price_euros * 0.7  # Moins cher
        bus_time = route_option.duration_hours * 1.1  # Plus lent
        bus_co2 = route_option.distance_km * config.EMISSIONS['bus_standard']
        
        alternatives['bus'] = {
            'cost': bus_cost,
            'time_hours': bus_time,
            'co2_kg': bus_co2,
            'comfort': 5,
            'flexibility': 6
        }
        
        # Symone
        alternatives['symone'] = {
            'cost': route_option.price_euros,
            'time_hours': route_option.duration_hours,
            'co2_kg': route_option.distance_km * config.EMISSIONS['symone_biognv'],
            'comfort': route_option.comfort_score,
            'flexibility': 7,  # Vous gardez votre véhicule
            'unique_benefit': "Vous voyagez AVEC votre véhicule sans le conduire"
        }
        
        return alternatives
    
    def generate_recommendation_text(self, options: List[RouteOption], 
                                    preferences: Dict = None) -> str:
        """Génère un texte de recommandation personnalisé"""
        
        if not options:
            return "Aucune option disponible pour ce trajet."
        
        best = options[0]
        
        text = f"""
🎯 RECOMMANDATION PERSONNALISÉE SYMONE

📍 Trajet: {best.departure} → {best.arrival}
📅 Date: {best.departure_time.strftime('%d/%m/%Y')}

╔════════════════════════════════════════════════════════════╗
║  MEILLEURE OPTION                                         ║
╚════════════════════════════════════════════════════════════╝

{best}

💡 POURQUOI CETTE OPTION ?
"""
        
        # Personnalisation selon préférences
        if preferences:
            priority = preferences.get('priority', 'balanced')
            
            if priority == 'price':
                text += f"   ✓ Prix le plus économique: {best.price_euros:.2f}€\n"
            elif priority == 'eco':
                text += f"   ✓ Impact écologique maximal: {best.co2_saved_kg:.1f}kg CO2 économisés\n"
            elif priority == 'comfort':
                text += f"   ✓ Confort optimal (score: {best.comfort_score}/10)\n"
        
        text += f"""   ✓ Vous gardez votre véhicule à destination
   ✓ Arrivez reposé(e) et prêt(e)
   ✓ Travaillez ou détendez-vous pendant le trajet

"""
        
        # Autres options
        if len(options) > 1:
            text += "📋 AUTRES OPTIONS DISPONIBLES:\n\n"
            for i, opt in enumerate(options[1:3], 1):  # Max 2 autres
                text += f"{i}. Départ {opt.departure_time.strftime('%H:%M')} - {opt.price_euros:.2f}€\n"
        
        return text


# Test
if __name__ == "__main__":
    optimizer = RouteOptimizer()
    
    # Trouver options Paris-Lyon
    options = optimizer.find_optimal_routes(
        'Paris',
        'Lyon',
        datetime(2026, 2, 15),
        passengers=2,
        preferences={'priority': 'eco'}
    )
    
    print("🔍 Options trouvées:\n")
    for i, opt in enumerate(options, 1):
        print(f"{i}. {opt}\n")
    
    # Recommandation
    recommendation = optimizer.generate_recommendation_text(
        options,
        preferences={'priority': 'eco'}
    )
    print(recommendation)
    
    # Comparaison
    print("\n📊 COMPARAISON AVEC ALTERNATIVES:\n")
    comparison = optimizer.compare_with_alternatives(options[0])
    for mode, data in comparison.items():
        print(f"{mode.upper()}: {data['cost']:.2f}€ | {data['co2_kg']:.1f}kg CO2")