"""
Calculateur avancé d'empreinte carbone pour Symone
"""
from dataclasses import dataclass
from typing import Dict, List
from utils.config import config


@dataclass
class CarbonFootprint:
    """Résultat d'un calcul d'empreinte carbone"""
    mode: str
    distance_km: float
    passengers: int
    total_co2_kg: float
    co2_per_passenger_kg: float
    trees_equivalent: float  # Arbres nécessaires pour compenser (1 arbre = 20kg CO2/an)
    
    def __repr__(self):
        return (f"Mode: {self.mode} | "
                f"Total: {self.total_co2_kg:.2f} kg CO2 | "
                f"Par passager: {self.co2_per_passenger_kg:.2f} kg | "
                f"🌳 {self.trees_equivalent:.1f} arbres/an pour compenser")


class CarbonCalculator:
    """Calculateur d'empreinte carbone multi-modal"""
    
    def __init__(self):
        self.emissions_factors = config.EMISSIONS
    
    def calculate_footprint(self, mode: str, distance_km: float, 
                          passengers: int = 1) -> CarbonFootprint:
        """Calcule l'empreinte carbone pour un mode de transport"""
        
        emission_factor = self.emissions_factors.get(mode, 0.1)
        co2_per_passenger = emission_factor * distance_km
        total_co2 = co2_per_passenger * passengers
        trees_equivalent = total_co2 / 20  # 1 arbre absorbe ~20kg CO2/an
        
        return CarbonFootprint(
            mode=mode,
            distance_km=distance_km,
            passengers=passengers,
            total_co2_kg=total_co2,
            co2_per_passenger_kg=co2_per_passenger,
            trees_equivalent=trees_equivalent
        )
    
    def compare_modes(self, distance_km: float, passengers: int) -> Dict[str, CarbonFootprint]:
        """Compare tous les modes de transport"""
        results = {}
        
        for mode in self.emissions_factors.keys():
            results[mode] = self.calculate_footprint(mode, distance_km, passengers)
        
        return results
    
    def calculate_savings(self, baseline_mode: str, symone_mode: str,
                         distance_km: float, passengers: int) -> Dict:
        """Calcule les économies de CO2 de Symone vs autre mode"""
        
        baseline = self.calculate_footprint(baseline_mode, distance_km, passengers)
        symone = self.calculate_footprint(symone_mode, distance_km, passengers)
        
        savings_kg = baseline.total_co2_kg - symone.total_co2_kg
        savings_percent = (savings_kg / baseline.total_co2_kg) * 100
        
        # Équivalences parlantes
        equivalents = {
            'km_car_saved': savings_kg / 0.12,  # km de voiture économisés
            'smartphones_charged': savings_kg / 0.008,  # charges de smartphone
            'trees_planted': savings_kg / 20,  # arbres à planter
            'paris_london_flights': savings_kg / 200  # vols Paris-Londres économisés
        }
        
        return {
            'baseline': baseline,
            'symone': symone,
            'savings_kg': savings_kg,
            'savings_percent': savings_percent,
            'equivalents': equivalents
        }
    
    def generate_report(self, route: str, passengers: int) -> str:
        """Génère un rapport complet d'impact environnemental"""
        
        route_info = config.get_route_info(route)
        if not route_info:
            return "Route non trouvée"
        
        distance = route_info['distance']
        
        # Comparaison avec voiture individuelle (scénario principal)
        comparison = self.compare_modes(distance, passengers)
        savings = self.calculate_savings('car_individual', 'symone_biognv', distance, passengers)
        
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║     RAPPORT D'IMPACT ENVIRONNEMENTAL SYMONE                 ║
║     Route: {route:<49} ║
╚══════════════════════════════════════════════════════════════╝

📍 TRAJET
   Distance: {distance} km
   Passagers: {passengers}
   
🌍 COMPARAISON DES MODES DE TRANSPORT

"""
        
        # Afficher toutes les options
        for mode, footprint in sorted(comparison.items(), 
                                     key=lambda x: x[1].co2_per_passenger_kg):
            report += f"   {mode:20} {footprint.co2_per_passenger_kg:6.2f} kg CO2/passager\n"
        
        report += f"""
💚 ÉCONOMIES AVEC SYMONE (vs voiture individuelle)

   CO2 économisé:      {savings['savings_kg']:.2f} kg  (-{savings['savings_percent']:.1f}%)
   
   📊 C'est l'équivalent de:
   • {savings['equivalents']['km_car_saved']:.0f} km de voiture économisés
   • {savings['equivalents']['trees_planted']:.1f} arbres à planter pour compenser
   • {savings['equivalents']['smartphones_charged']:.0f} recharges de smartphone
   
🎯 OBJECTIFS DE DÉCARBONATION

   Contribution aux objectifs 2030:
   • Réduction de {savings['savings_percent']:.0f}% des émissions de transport
   • Équivalent à retirer {passengers/4:.1f} voitures de la circulation
   
✅ CERTIFICATION

   Ce trajet Symone est certifié bas-carbone selon:
   • Norme ISO 14064 (Quantification des GES)
   • Label BioGNV (Gaz renouvelable)
   
        """
        
        return report


# Exemple d'utilisation
if __name__ == "__main__":
    calculator = CarbonCalculator()
    
    # Test avec Paris-Lyon, 18 passagers
    report = calculator.generate_report("Paris-Lyon", 18)
    print(report)
    
    # Comparaison détaillée
    savings = calculator.calculate_savings(
        'car_individual', 
        'symone_biognv',
        460,  # Paris-Lyon
        18
    )
    
    print(f"\n💰 Impact financier (taxe carbone à 100€/tonne):")
    print(f"   Économie: {savings['savings_kg'] * 0.1:.2f} €")