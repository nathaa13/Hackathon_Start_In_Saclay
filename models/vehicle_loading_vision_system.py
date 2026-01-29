# vehicle_loading_vision_system.py
from langchain.chat_models import ChatOpenAI
from langchain.schema.messages import HumanMessage
import base64
from PIL import Image
import io

class VehicleLoadingVisionSystem:
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-vision-preview",
            max_tokens=1024
        )
    
    def encode_image(self, image_path):
        """Encode image en base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_vehicle_dimensions(self, vehicle_image_path):
        """Analyse dimensions véhicule depuis photo"""
        
        image_base64 = self.encode_image(vehicle_image_path)
        
        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": """
                    Analyse ce véhicule pour chargement dans une Symone:
                    
                    1. Type de véhicule (citadine, berline, SUV, moto, etc.)
                    2. Dimensions estimées (L x l x h)
                    3. Poids estimé
                    4. Particularités (galerie, remorque, dimensions hors normes)
                    5. Recommandations de placement (niveau haut/bas, position)
                    
                    Contexte: Symone charge sur 2 niveaux
                    - Niveau bas: véhicules lourds/volumineux
                    - Niveau haut: véhicules légers/compacts
                    
                    Sois précis et orienté sécurité.
                    """
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_base64}"
                    }
                }
            ]
        )
        
        response = self.llm.invoke([message])
        return response.content
    
    def optimize_loading_layout(self, vehicle_analyses, symone_layout_image=None):
        """Optimise disposition dans Symone"""
        
        vehicles_summary = "\n".join([
            f"Véhicule {i+1}: {analysis}"
            for i, analysis in enumerate(vehicle_analyses)
        ])
        
        optimization_prompt = f"""
        Optimise le chargement de cette Symone avec ces véhicules:
        
        {vehicles_summary}
        
        Contraintes Symone:
        - Niveau bas: 5 places, charge max 15 tonnes
        - Niveau haut: 5 places, charge max 8 tonnes
        - Longueur totale: 18m
        - Largeur: 2.5m
        
        Objectifs:
        1. Équilibrage poids (sécurité)
        2. Maximisation espace utilisé
        3. Facilité accès (chargement/déchargement)
        4. Stabilité en roulement
        
        Propose:
        - Plan de chargement détaillé (schéma textuel)
        - Répartition niveau haut/bas
        - Ordre de chargement optimal
        - Points de vigilance
        """
        
        response = self.llm.predict(optimization_prompt)
        return response
    
    def real_time_loading_assistance(self, current_state_image):
        """Assistance temps réel pendant chargement"""
        
        image_base64 = self.encode_image(current_state_image)
        
        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": """
                    Analyse l'état actuel du chargement de cette Symone:
                    
                    1. Espaces restants disponibles
                    2. Équilibre actuel de la charge
                    3. Prochain véhicule recommandé (type, position)
                    4. Ajustements si nécessaire
                    5. Alertes sécurité
                    
                    Donne instructions claires pour opérateur.
                    """
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_base64}"
                    }
                }
            ]
        )
        
        response = self.llm.invoke([message])
        return response.content

# Utilisation (simulation)
vision_system = VehicleLoadingVisionSystem()

# Analyser véhicules individuels
# analyses = []
# for vehicle_img in ['vehicle1.jpg', 'vehicle2.jpg', 'vehicle3.jpg']:
#     analysis = vision_system.analyze_vehicle_dimensions(vehicle_img)
#     analyses.append(analysis)
#     print(f"\n📸 Analyse {vehicle_img}:")
#     print(analysis)

# Optimiser chargement
# loading_plan = vision_system.optimize_loading_layout(analyses)
# print("\n🚛 PLAN DE CHARGEMENT OPTIMAL:")
# print(loading_plan)

# Assistance temps réel
# assistance = vision_system.real_time_loading_assistance('current_loading.jpg')
# print("\n⚡ ASSISTANCE TEMPS RÉEL:")
# print(assistance)