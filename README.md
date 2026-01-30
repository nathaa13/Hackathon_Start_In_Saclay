# 🚌 Symone AI Platform - Hackathon Environnement × IA 2026

> Système intelligent de gestion et optimisation pour le transport écologique nouvelle génération

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.34-red.svg)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1-green.svg)](https://langchain.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table des Matières

- [À Propos](#-à-propos)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Modules](#-modules)
- [Configuration](#-configuration)
- [Workflows N8N](#-workflows-n8n)
- [Données](#-données)
- [Performance](#-performance)
- [Contribution](#-contribution)

---

## 🎯 À Propos

**Symone AI Platform** est une suite complète d'outils d'intelligence artificielle conçus pour optimiser les opérations du service de transport écologique Symone.

### Qu'est-ce que Symone?

Symone propose un service **unique au monde** : transportez votre véhicule (voiture ou moto) sur l'autoroute **sans le conduire**, dans un autocar 2 niveaux fonctionnant au **BioGNV**.

**Avantages:**
- 🌱 **75% de réduction des émissions CO2** vs voiture individuelle
- 🚗 **Vous gardez votre véhicule** à destination
- 😴 **Arrivez reposé(e)** : travaillez, dormez ou profitez en famille
- ⚡ **20 passagers + 10 véhicules** par Symone

---

## 🏗️ Architecture

```
hackathon-symone/
├── 📁 data/                    # Données et bases vectorielles
│   ├── raw/                    # Données brutes
│   ├── processed/              # Données traitées
│   └── vector_stores/          # Embeddings ChromaDB
│
├── 📁 models/                  # Modèles AI/ML
│   ├── rag_system.py           # RAG Assistant
│   ├── multi_agent_fleet_system.py  # Système multi-agents
│   ├── demand_forecasting_ml_llm.py # Prédictions ML
│   ├── conversational_assistant.py  # Chatbot
│   ├── vision_system.py        # Vision par ordinateur
│   └── route_optimizer.py      # Optimiseur de routes
│
├── 📁 utils/                   # Utilitaires
│   ├── config.py               # Configuration centralisée
│   ├── carbon_calculator.py    # Calculateur CO2
│   └── data_generator.py       # Générateur de données
│
├── 📁 demo/                    # Interface Streamlit
│   ├── app.py                  # Page principale
│   └── pages/                  # Pages multi-modules
│       ├── 1_🔍_RAG_Assistant.py
│       ├── 2_🤖_Multi_Agents.py
│       ├── 3_📊_Predictions_ML.py
│       ├── 4_💬_Chatbot.py
│       └── 5_📸_Vision_System.py
│
├── 📁 workflows/               # Automatisation
│   └── n8n_workflows/          # Workflows N8N
│
├── .env                        # Variables d'environnement
├── requirements.txt            # Dépendances Python
└── README.md                   # Ce fichier
```

---

## 🚀 Installation

### Prérequis

- Python 3.10+
- pip
- (Optionnel) API Keys pour OpenAI/Google/Anthropic

### Installation Rapide

```bash
# 1. Cloner le repository
git clone https://github.com/votre-repo/symone-ai-platform.git
cd symone-ai-platform

# 2. Créer environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# 3. Installer dépendances
pip install -r requirements.txt

# 4. Configuration
cp .env.example .env
# Éditer .env avec vos clés API

# 5. Générer données de test
python utils/data_generator.py

# 6. Lancer l'application
streamlit run demo/app.py
```

### Configuration `.env`

```env
# LLM APIs (au moins une requise)
OPENAI_API_KEY=sk-...                    # GPT-4 (payant)
GOOGLE_API_KEY=AIza...                   # Gemini (GRATUIT)
ANTHROPIC_API_KEY=sk-ant-...             # Claude (optionnel)

# Autres configurations
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=...
```

💡 **Recommandation:** Utilisez **Google Gemini** (gratuit) pour débuter !

---

## 🎮 Utilisation

### Démarrage Rapide

```bash
# Lancer l'interface Streamlit
streamlit run demo/app.py

# Ou lancer directement un module
python models/demand_forecasting_ml_llm.py
python models/route_optimizer.py
```

### Interface Web

L'application sera disponible sur `http://localhost:8501`

**Navigation:**
1. Page d'accueil : Vue d'ensemble
2. 🔍 RAG Assistant : Questions et optimisation trajets
3. 🤖 Multi-Agents : Orchestration intelligente
4. 📊 Prédictions ML : Forecasting avancé
5. 💬 Chatbot : Assistant conversationnel
6. 📸 Vision : Analyse de chargement

---

## 📦 Modules

### 1. 🔍 **RAG Assistant** (`rag_system.py`)

Assistant intelligent basé sur Retrieval-Augmented Generation.

**Fonctionnalités:**
- Recherche sémantique dans documentation Symone
- Optimisation de trajets personnalisée
- Calcul d'impact environnemental

**Utilisation:**
```python
from models.rag_system import SymoneRAGAssistant

assistant = SymoneRAGAssistant()
assistant.load_symone_data()

result = assistant.optimize_route(
    "Paris", 
    "Lyon",
    "voyage en famille, préférence nocturne"
)
print(result)
```

---

### 2. 🤖 **Système Multi-Agents** (`multi_agent_fleet_system.py`)

Orchestration de plusieurs agents IA spécialisés.

**Agents:**
- **FleetOptimizationAgent**: Optimise chargement Symones
- **EmissionsAnalysisAgent**: Calcule impact CO2
- **DemandPredictionAgent**: Prédit la demande
- **OrchestratorAgent**: Coordonne les décisions

**Utilisation:**
```python
from models.multi_agent_fleet_system import OrchestratorAgent
from datetime import datetime

orchestrator = OrchestratorAgent()

situation = {
    'date': datetime(2026, 7, 15),
    'route': 'Paris-Lyon',
    'vehicles': [...],
    'capacity': {'voitures': 10, 'motos': 5},
    'route_data': {...}
}

decision = orchestrator.make_decision(situation)
print(decision['final_decision'])
```

---

### 3. 📊 **Prédictions ML** (`demand_forecasting_ml_llm.py`)

Modèles de Machine Learning pour prévisions de demande.

**Modèles supportés:**
- Random Forest (rapide, R² ~0.80)
- Gradient Boosting (équilibré, R² ~0.83)
- XGBoost (meilleur, R² ~0.87)

**Features:**
- 23+ features engineered
- Intervalles de confiance
- Explications LLM
- Cross-validation

**Utilisation:**
```python
from models.demand_forecasting_ml_llm import SymoneDemandForecaster
import pandas as pd

forecaster = SymoneDemandForecaster(
    model_type='xgboost',
    use_openai=False  # Gemini gratuit
)

# Entraîner
historical = pd.read_csv('data/processed/symone_historical.csv')
historical['date'] = pd.to_datetime(historical['date'])
forecaster.train(historical)

# Prédire
future_dates = pd.date_range('2026-02-01', periods=14)
results = forecaster.predict_with_explanation(
    future_dates,
    {'route': 'Paris-Lyon', 'capacity': 20}
)

print(results['predictions_df'])
print(results['explanation'])
```

---

### 4. 🗺️ **Optimiseur de Routes** (`route_optimizer.py`)

Algorithmes d'optimisation multi-critères.

**Critères:**
- Prix
- Écologie (CO2)
- Confort
- Temps de trajet

**Utilisation:**
```python
from models.route_optimizer import RouteOptimizer
from datetime import datetime

optimizer = RouteOptimizer()

options = optimizer.find_optimal_routes(
    'Paris',
    'Lyon',
    datetime(2026, 2, 15),
    passengers=2,
    preferences={'priority': 'eco'}
)

for opt in options:
    print(opt)

# Comparaison avec alternatives
comparison = optimizer.compare_with_alternatives(options[0])
print(comparison)
```

---

### 5. 📸 **Vision System** (`vision_system.py`)

Analyse par vision par ordinateur (nécessite GPT-4 Vision).

**Fonctionnalités:**
- Détection type de véhicule
- Estimation dimensions/poids
- Optimisation chargement 2 niveaux
- Assistance temps réel

⚠️ **Note:** Nécessite images et GPT-4 Vision (payant)

---

## ⚙️ Configuration

### Fichier `utils/config.py`

Configuration centralisée du projet:

```python
from utils.config import config

# Accès aux paramètres
print(config.SYMONE_CAPACITY)
# {'passengers': 20, 'cars': 10, ...}

# Routes disponibles
routes = config.ROUTES
# {'Paris-Lyon': {'distance': 460, 'duration': 4.5}, ...}

# Calcul prix dynamique
price = config.calculate_price(
    distance=460,
    passengers=2,
    is_weekend=True
)
print(f"Prix: {price}€")
```

### Calculateur CO2

```python
from utils.carbon_calculator import CarbonCalculator

calc = CarbonCalculator()

# Rapport complet
report = calc.generate_report("Paris-Lyon", passengers=18)
print(report)

# Économies vs voiture
savings = calc.calculate_savings(
    'car_individual',
    'symone_biognv',
    distance=460,
    passengers=18
)
print(f"Économie: {savings['savings_kg']:.1f} kg CO2")
```

---

## 🔄 Workflows N8N

### Automatisation avec N8N

N8N permet d'automatiser des workflows complexes.

**Exemples de workflows:**

#### 1. **Notification Prédictions Demande**
```
Cron (chaque jour 6h)
  → Python: Prédictions ML
  → Condition: Si demande > seuil
  → Slack/Email: Notification équipe
```

#### 2. **Pipeline Complet Réservation**
```
Webhook (nouvelle réservation)
  → RAG: Optimisation trajet
  → Multi-Agents: Allocation Symone
  → Base de données: Enregistrement
  → Email: Confirmation client
  → Dashboard: Mise à jour KPIs
```

#### 3. **Monitoring CO2**
```
Cron (chaque heure)
  → Fetch: Données trajets du jour
  → Carbon Calculator: Calcul économies
  → Condition: Si milestone atteint (ex: 1 tonne économisée)
  → Social Media: Post automatique
```

**Installation N8N:**
```bash
npx n8n
# Accès: http://localhost:5678
```

---

## 📊 Données

### Génération de Données Synthétiques

```bash
python utils/data_generator.py
```

**Génère:**
- `data/processed/symone_historical.csv` : 7+ mois de réservations
- `data/processed/vehicle_fleet.csv` : 500 véhicules
- `data/processed/customer_profiles.csv` : 1000 profils clients

### Structure des Données

**symone_historical.csv:**
```csv
date,route,bookings,distance_km,co2_saved_kg,revenue_euros,capacity_used_percent
2025-06-01,Paris-Lyon,15,460,621.0,540.0,75.0
```

**Format attendu pour l'entraînement:**
- `date`: pd.Timestamp
- `bookings`: int (variable cible)
- `route`: str (optionnel)

---

## 🚀 Performance

### Benchmarks

**Prédictions ML** (14 jours, 1 route):
- Random Forest: ~0.5s | R² = 0.80
- XGBoost: ~0.8s | R² = 0.87
- Gradient Boosting: ~0.7s | R² = 0.83

**RAG System:**
- Query temps: ~2-3s
- Précision: Dépend de la qualité des embeddings

**Multi-Agents:**
- Décision complète: ~5-8s
- Peut être parallélisé

### Optimisations Recommandées

Pour production:
1. **Caching**: Redis pour résultats RAG
2. **Batch Processing**: Prédictions groupées
3. **Model Serving**: FastAPI/TensorFlow Serving
4. **GPU**: Pour modèles lourds
5. **Async**: Agents en parallèle

---

## 🎯 Cas d'Usage Production

### 1. **Dashboard Opérationnel**
- Prédictions demande J+14
- Alertes capacité
- KPIs temps réel

### 2. **API REST**
```python
# demo/api.py
from fastapi import FastAPI
from models.route_optimizer import RouteOptimizer

app = FastAPI()
optimizer = RouteOptimizer()

@app.post("/optimize")
def optimize_route(departure: str, arrival: str, passengers: int):
    options = optimizer.find_optimal_routes(...)
    return options
```

### 3. **Intégrations**
- **CRM**: Salesforce/HubSpot pour réservations
- **ERP**: SAP pour gestion flotte
- **BI**: Tableau/PowerBI pour analytics
- **Mobile**: API pour app iOS/Android

---

## 🛠️ Développement

### Tests

```bash
# Lancer tous les tests
pytest

# Test spécifique
pytest tests/test_rag_system.py
```

### Linting

```bash
# Format code
black .

# Vérification
flake8 .
mypy .
```

---

## 📈 Améliorations Futures

### Court Terme
- [ ] Intégration données météo (impact demande)
- [ ] API REST complète
- [ ] Tests unitaires complets
- [ ] CI/CD pipeline

### Moyen Terme
- [ ] Deep Learning (LSTM) pour séries temporelles
- [ ] Reinforcement Learning pour optimisation dynamique
- [ ] NLP avancé pour analyse feedbacks clients
- [ ] Mobile app

### Long Terme
- [ ] Digital Twin de la flotte Symone
- [ ] Optimisation quantique (routes complexes)
- [ ] Blockchain pour traçabilité CO2
- [ ] Expansion internationale

---

## 🤝 Contribution

Contributions bienvenues! Voir [CONTRIBUTING.md](CONTRIBUTING.md)

**Guidelines:**
1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

---

## 📝 License

MIT License - voir [LICENSE](LICENSE)

---

## 👥 Équipe

Développé avec ❤️ pour le **Hackathon Environnement × IA 2026**

**Contact:**
- 📧 Email: contact@symone.fr
- 🌐 Web: https://symone.fr
- 💬 Slack: symone-ai.slack.com

---

## 🙏 Remerciements

- **Symone** pour le partenariat
- **Anthropic** / **OpenAI** / **Google** pour les LLMs
- **LangChain** pour le framework
- **Streamlit** pour l'interface
- **Communauté Open Source**

---

<p align="center">
  <b>🌱 Chaque trajet Symone contribue à la décarbonation du transport</b>
  <br>
  <i>Made with ❤️ and 🤖 in France</i>
</p>