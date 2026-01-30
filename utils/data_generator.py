"""
Générateur de données synthétiques réalistes pour Symone
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.config import config
import os


class SymoneDataGenerator:
    """Génère des datasets réalistes pour le hackathon"""
    
    def __init__(self):
        self.routes = list(config.ROUTES.keys())
        self.start_date = datetime(2025, 6, 1)
        self.end_date = datetime(2026, 1, 28)
        
    def generate_historical_bookings(self, output_path='data/processed/symone_historical.csv'):
        """Génère un historique de réservations réaliste"""
        
        dates = pd.date_range(self.start_date, self.end_date, freq='D')
        data = []
        
        for date in dates:
            for route in self.routes:
                route_info = config.get_route_info(route)
                
                # Demande de base
                base_demand = np.random.poisson(12)
                
                # Facteurs d'influence
                # 1. Jour de la semaine
                if date.dayofweek in [4, 5, 6]:  # Vendredi-Dimanche
                    weekend_boost = np.random.randint(5, 10)
                else:
                    weekend_boost = 0
                
                # 2. Saison (été = +boost)
                if date.month in [7, 8]:
                    season_boost = 8
                elif date.month in [12, 1]:
                    season_boost = 5  # Vacances hiver
                else:
                    season_boost = 0
                
                # 3. Vacances scolaires françaises
                vacation_periods = [
                    (datetime(2025, 7, 5), datetime(2025, 9, 1)),    # Été
                    (datetime(2025, 10, 18), datetime(2025, 11, 3)), # Toussaint
                    (datetime(2025, 12, 20), datetime(2026, 1, 5)),  # Noël
                ]
                
                is_vacation = any(start <= date <= end for start, end in vacation_periods)
                vacation_boost = 6 if is_vacation else 0
                
                # 4. Événements spéciaux (simulés)
                special_events = [
                    datetime(2025, 7, 14),  # 14 juillet
                    datetime(2025, 12, 25), # Noël
                    datetime(2026, 1, 1),   # Nouvel an
                ]
                event_boost = 10 if date in special_events else 0
                
                # Demande finale
                total_demand = base_demand + weekend_boost + season_boost + vacation_boost + event_boost
                
                # Ajouter du bruit réaliste
                noise = np.random.normal(0, 2)
                bookings = max(0, int(total_demand + noise))
                
                # Limiter à la capacité
                bookings = min(bookings, config.SYMONE_CAPACITY['passengers'])
                
                # Calculer métriques
                distance = route_info['distance']
                co2_saved = bookings * distance * (config.EMISSIONS['car_individual'] - 
                                                   config.EMISSIONS['symone_biognv'])
                
                # Calcul revenu
                is_weekend = date.dayofweek in [5, 6]
                is_holiday = date in special_events
                revenue = config.calculate_price(
                    distance, 
                    bookings, 
                    is_weekend=is_weekend,
                    is_holiday=is_holiday
                )
                
                capacity_used = bookings / config.SYMONE_CAPACITY['passengers']
                
                data.append({
                    'date': date,
                    'route': route,
                    'bookings': bookings,
                    'distance_km': distance,
                    'co2_saved_kg': round(co2_saved, 2),
                    'revenue_euros': revenue,
                    'capacity_used_percent': round(capacity_used * 100, 1),
                    'day_of_week': date.strftime('%A'),
                    'is_weekend': is_weekend,
                    'is_vacation': is_vacation,
                    'month': date.month
                })
        
        df = pd.DataFrame(data)
        
        # Créer le dossier si nécessaire
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        
        print(f"✅ Dataset généré: {len(df)} entrées")
        print(f"📊 Statistiques:")
        print(f"   - Réservations moyennes: {df['bookings'].mean():.1f}")
        print(f"   - Taux remplissage moyen: {df['capacity_used_percent'].mean():.1f}%")
        print(f"   - CO2 total économisé: {df['co2_saved_kg'].sum():.0f} kg")
        print(f"   - Revenu total: {df['revenue_euros'].sum():.0f} €")
        
        return df
    
    def generate_vehicle_fleet_data(self, output_path='data/processed/vehicle_fleet.csv'):
        """Génère des données de flotte de véhicules"""
        
        vehicle_types = [
            {'type': 'citadine', 'weight_kg': 1100, 'length_m': 3.8, 'width_m': 1.7},
            {'type': 'berline', 'weight_kg': 1500, 'length_m': 4.5, 'width_m': 1.8},
            {'type': 'SUV', 'weight_kg': 2000, 'length_m': 4.8, 'width_m': 2.0},
            {'type': 'monospace', 'weight_kg': 1800, 'length_m': 4.6, 'width_m': 1.9},
            {'type': 'moto_sport', 'weight_kg': 200, 'length_m': 2.1, 'width_m': 0.8},
            {'type': 'moto_touring', 'weight_kg': 300, 'length_m': 2.3, 'width_m': 0.9},
        ]
        
        data = []
        for _ in range(500):  # 500 véhicules simulés
            vehicle = np.random.choice([v['type'] for v in vehicle_types])
            vehicle_info = next(v for v in vehicle_types if v['type'] == vehicle)
            
            # Ajouter variabilité
            weight = vehicle_info['weight_kg'] + np.random.randint(-50, 50)
            
            data.append({
                'vehicle_id': f"VEH_{_:04d}",
                'type': vehicle,
                'weight_kg': weight,
                'length_m': vehicle_info['length_m'],
                'width_m': vehicle_info['width_m'],
                'recommended_level': 'bottom' if weight > 1000 else 'top'
            })
        
        df = pd.DataFrame(data)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        
        print(f"✅ Flotte générée: {len(df)} véhicules")
        return df
    
    def generate_customer_profiles(self, output_path='data/processed/customer_profiles.csv'):
        """Génère des profils clients"""
        
        profiles = []
        for i in range(1000):
            age = np.random.randint(18, 75)
            is_family = age > 30 and np.random.random() > 0.5
            is_business = age > 25 and np.random.random() > 0.6
            
            # Préférences
            prefers_night = np.random.random() > 0.7
            eco_conscious = np.random.random() > 0.4
            price_sensitive = np.random.random() > 0.5
            
            # Fréquence
            if is_business:
                trips_per_year = np.random.randint(10, 40)
            elif is_family:
                trips_per_year = np.random.randint(3, 15)
            else:
                trips_per_year = np.random.randint(2, 10)
            
            profiles.append({
                'customer_id': f"CUST_{i:05d}",
                'age': age,
                'is_family': is_family,
                'is_business': is_business,
                'prefers_night_travel': prefers_night,
                'eco_conscious': eco_conscious,
                'price_sensitive': price_sensitive,
                'trips_per_year': trips_per_year,
                'preferred_routes': np.random.choice(self.routes, size=2, replace=False).tolist()
            })
        
        df = pd.DataFrame(profiles)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        
        print(f"✅ Profils clients générés: {len(df)} clients")
        return df
    
    def generate_all_datasets(self):
        """Génère tous les datasets nécessaires"""
        print("🚀 Génération de tous les datasets...\n")
        
        bookings = self.generate_historical_bookings()
        vehicles = self.generate_vehicle_fleet_data()
        customers = self.generate_customer_profiles()
        
        print(f"\n✅ Tous les datasets ont été générés avec succès!")
        
        return {
            'bookings': bookings,
            'vehicles': vehicles,
            'customers': customers
        }


if __name__ == "__main__":
    generator = SymoneDataGenerator()
    datasets = generator.generate_all_datasets()
    
    # Afficher quelques statistiques
    print("\n📊 Aperçu des données générées:")
    print("\nRéservations (5 premières lignes):")
    print(datasets['bookings'].head())
    print("\nFlotte de véhicules (5 premières lignes):")
    print(datasets['vehicles'].head())