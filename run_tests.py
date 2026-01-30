#!/usr/bin/env python3
"""
Script de tests rapides pour valider l'installation
Exécuter: python run_tests.py
"""
import os
import sys
from pathlib import Path
import traceback

# Couleurs pour terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_test(name):
    """Affiche le nom du test"""
    print(f"\n{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}TEST: {name}{Colors.END}")
    print(f"{Colors.BLUE}{'='*70}{Colors.END}")

def print_success(msg):
    """Affiche succès"""
    print(f"{Colors.GREEN}✅ {msg}{Colors.END}")

def print_error(msg):
    """Affiche erreur"""
    print(f"{Colors.RED}❌ {msg}{Colors.END}")

def print_warning(msg):
    """Affiche warning"""
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.END}")

def print_info(msg):
    """Affiche info"""
    print(f"   {msg}")


# =============================================================================
# TESTS
# =============================================================================

def test_imports():
    """Test 1: Imports de base"""
    print_test("Imports de Base")
    
    errors = []
    
    # Test imports standards
    try:
        import pandas as pd
        import numpy as np
        from sklearn.ensemble import RandomForestRegressor
        print_success("Imports scientifiques (pandas, numpy, sklearn)")
    except Exception as e:
        errors.append(f"Imports scientifiques: {e}")
        print_error(f"Imports scientifiques: {e}")
    
    # Test imports LangChain
    try:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI
        from langchain_google_genai import ChatGoogleGenerativeAI
        print_success("Imports LangChain")
    except Exception as e:
        errors.append(f"LangChain: {e}")
        print_error(f"LangChain: {e}")
    
    # Test imports Streamlit
    try:
        import streamlit as st
        print_success("Import Streamlit")
    except Exception as e:
        errors.append(f"Streamlit: {e}")
        print_error(f"Streamlit: {e}")
    
    return len(errors) == 0


def test_config():
    """Test 2: Configuration"""
    print_test("Configuration")
    
    try:
        from utils.config import config
        
        # Vérifier routes
        routes = config.ROUTES
        print_success(f"Routes configurées: {len(routes)}")
        print_info(f"Exemples: {list(routes.keys())[:3]}")
        
        # Vérifier capacité
        capacity = config.SYMONE_CAPACITY
        print_success(f"Capacité Symone: {capacity['passengers']} passagers, {capacity['cars']} voitures")
        
        # Test calcul prix
        price = config.calculate_price(460, 2, is_weekend=False)
        print_success(f"Calcul prix: {price:.2f}€ pour Paris-Lyon (2 pers.)")
        
        return True
        
    except Exception as e:
        print_error(f"Config: {e}")
        traceback.print_exc()
        return False


def test_carbon_calculator():
    """Test 3: Calculateur CO2"""
    print_test("Calculateur CO2")
    
    try:
        from utils.carbon_calculator import CarbonCalculator
        
        calc = CarbonCalculator()
        
        # Test calcul simple
        result = calc.calculate_footprint('symone_biognv', 460, 2)
        print_success(f"Calcul empreinte: {result.total_co2_kg:.2f} kg CO2")
        print_info(f"Par passager: {result.co2_per_passenger_kg:.2f} kg")
        
        # Test comparaison
        savings = calc.calculate_savings('car_individual', 'symone_biognv', 460, 2)
        print_success(f"Économie CO2: {savings['savings_kg']:.2f} kg ({savings['savings_percent']:.1f}%)")
        
        # Test rapport
        report = calc.generate_report('Paris-Lyon', 18)
        print_success(f"Rapport généré ({len(report)} caractères)")
        
        return True
        
    except Exception as e:
        print_error(f"Carbon Calculator: {e}")
        traceback.print_exc()
        return False


def test_data_generator():
    """Test 4: Générateur de données"""
    print_test("Générateur de Données")
    
    try:
        from utils.data_generator import SymoneDataGenerator
        import pandas as pd
        
        generator = SymoneDataGenerator()
        
        # Test génération réservations
        print_info("Génération données historiques...")
        df = generator.generate_historical_bookings('data/processed/test_bookings.csv')
        
        print_success(f"Dataset généré: {len(df)} lignes")
        print_info(f"Réservations moyennes: {df['bookings'].mean():.1f}")
        print_info(f"CO2 total économisé: {df['co2_saved_kg'].sum():.0f} kg")
        
        # Vérifier format
        assert 'date' in df.columns
        assert 'bookings' in df.columns
        assert df['date'].dtype == 'datetime64[ns]' or df['date'].dtype == 'object'
        
        print_success("Format de données valide")
        
        return True
        
    except Exception as e:
        print_error(f"Data Generator: {e}")
        traceback.print_exc()
        return False


def test_route_optimizer():
    """Test 5: Optimiseur de routes"""
    print_test("Optimiseur de Routes")
    
    try:
        from models.route_optimizer import RouteOptimizer
        from datetime import datetime
        
        optimizer = RouteOptimizer()
        
        # Test recherche options
        print_info("Recherche options Paris-Lyon...")
        options = optimizer.find_optimal_routes(
            'Paris',
            'Lyon',
            datetime(2026, 2, 15),
            passengers=2,
            preferences={'priority': 'eco'}
        )
        
        print_success(f"{len(options)} options trouvées")
        
        if options:
            best = options[0]
            print_info(f"Meilleure option: {best.departure_time.strftime('%H:%M')}")
            print_info(f"Prix: {best.price_euros:.2f}€")
            print_info(f"CO2 économisé: {best.co2_saved_kg:.1f} kg")
            
            # Test comparaison
            comparison = optimizer.compare_with_alternatives(best)
            print_success(f"Comparaison avec {len(comparison)} modes de transport")
        
        return True
        
    except Exception as e:
        print_error(f"Route Optimizer: {e}")
        traceback.print_exc()
        return False


def test_ml_forecaster():
    """Test 6: Prédicteur ML"""
    print_test("Prédicteur ML (Demand Forecasting)")
    
    try:
        from models.demand_forecasting_ml_llm import SymoneDemandForecaster
        import pandas as pd
        import numpy as np
        
        print_info("Création données synthétiques...")
        dates = pd.date_range('2025-06-01', '2025-12-31', freq='D')
        bookings = np.random.poisson(15, len(dates)) + 5 * np.sin(np.arange(len(dates)) / 7)
        bookings = np.maximum(0, bookings).astype(int)
        
        historical = pd.DataFrame({
            'date': dates,
            'bookings': bookings
        })
        
        print_info("Initialisation modèle...")
        forecaster = SymoneDemandForecaster(
            model_type='random_forest',
            use_openai=False  # Gemini
        )
        
        print_info("Entraînement...")
        metrics = forecaster.train(historical, test_size=0.2)
        
        print_success(f"Modèle entraîné!")
        print_info(f"R² Test: {metrics['test']['r2']:.3f}")
        print_info(f"MAE Test: {metrics['test']['mae']:.2f} réservations")
        
        # Test prédiction (sans LLM pour être plus rapide)
        future_dates = pd.date_range('2026-01-01', periods=7)
        print_info("Prédiction 7 jours...")
        
        # Prédiction simple sans explanation LLM
        future_df = pd.DataFrame({'date': future_dates})
        future_df['bookings'] = 0
        future_df = forecaster.create_features(future_df)
        
        X_future = future_df[forecaster.feature_names].fillna(
            future_df[forecaster.feature_names].mean()
        )
        X_future_scaled = forecaster.scaler.transform(X_future)
        predictions = forecaster.model.predict(X_future_scaled)
        
        print_success(f"Prédictions générées: {predictions.round().astype(int)}")
        
        return True
        
    except Exception as e:
        print_error(f"ML Forecaster: {e}")
        traceback.print_exc()
        return False


def test_env_api_keys():
    """Test 7: Clés API"""
    print_test("Clés API")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    has_key = False
    
    # Check OpenAI
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key and openai_key.startswith('sk-'):
        print_success("OpenAI API Key configurée")
        has_key = True
    else:
        print_warning("OpenAI API Key non configurée (optionnel)")
    
    # Check Google
    google_key = os.getenv('GOOGLE_API_KEY')
    if google_key and google_key.startswith('AIza'):
        print_success("Google API Key configurée (Gemini)")
        has_key = True
    else:
        print_warning("Google API Key non configurée")
    
    # Check Anthropic
    anthropic_key = os.getenv('ANTHROPIC_API_KEY')
    if anthropic_key and anthropic_key.startswith('sk-ant-'):
        print_success("Anthropic API Key configurée (Claude)")
        has_key = True
    else:
        print_warning("Anthropic API Key non configurée (optionnel)")
    
    if not has_key:
        print_error("Aucune clé API configurée!")
        print_info("Ajoutez au moins GOOGLE_API_KEY dans .env (GRATUIT)")
        print_info("Obtenir sur: https://makersuite.google.com/app/apikey")
        return False
    
    return True


def test_file_structure():
    """Test 8: Structure des fichiers"""
    print_test("Structure des Fichiers")
    
    required_files = [
        'requirements.txt',
        'README.md',
        '.env.example',
        'utils/config.py',
        'utils/carbon_calculator.py',
        'utils/data_generator.py',
        'models/route_optimizer.py',
        'models/demand_forecasting_ml_llm.py',
        'demo/app.py'
    ]
    
    required_dirs = [
        'data',
        'data/processed',
        'models',
        'utils',
        'demo',
        'demo/pages'
    ]
    
    all_good = True
    
    # Check files
    for file in required_files:
        if Path(file).exists():
            print_success(f"✓ {file}")
        else:
            print_error(f"✗ {file} MANQUANT")
            all_good = False
    
    # Check dirs
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print_success(f"✓ {dir_path}/")
        else:
            print_error(f"✗ {dir_path}/ MANQUANT")
            all_good = False
    
    return all_good


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Fonction principale"""
    print(f"\n{Colors.BOLD}{'='*70}")
    print("🧪 SYMONE AI PLATFORM - TESTS RAPIDES")
    print(f"{'='*70}{Colors.END}\n")
    
    results = {}
    
    # Exécuter tous les tests
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Calculateur CO2", test_carbon_calculator),
        ("Générateur Données", test_data_generator),
        ("Optimiseur Routes", test_route_optimizer),
        ("Prédicteur ML", test_ml_forecaster),
        ("Clés API", test_env_api_keys),
        ("Structure Fichiers", test_file_structure),
    ]
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print_error(f"Test {test_name} a planté: {e}")
            results[test_name] = False
    
    # Résumé
    print(f"\n{Colors.BOLD}{'='*70}")
    print("📊 RÉSUMÉ DES TESTS")
    print(f"{'='*70}{Colors.END}\n")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, success in results.items():
        status = f"{Colors.GREEN}✅ PASSÉ{Colors.END}" if success else f"{Colors.RED}❌ ÉCHOUÉ{Colors.END}"
        print(f"{test_name:.<50} {status}")
    
    print(f"\n{Colors.BOLD}Score: {passed}/{total} tests passés{Colors.END}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{'='*70}")
        print("🎉 TOUS LES TESTS SONT PASSÉS!")
        print(f"{'='*70}{Colors.END}")
        print(f"\n{Colors.GREEN}✅ Votre environnement est prêt pour le hackathon!{Colors.END}")
        print(f"\n🚀 Pour démarrer l'application:")
        print(f"   {Colors.BOLD}streamlit run demo/app.py{Colors.END}")
    else:
        print(f"\n{Colors.YELLOW}{'='*70}")
        print(f"⚠️  {total - passed} test(s) ont échoué")
        print(f"{'='*70}{Colors.END}")
        print(f"\n💡 Consultez {Colors.BOLD}TROUBLESHOOTING.md{Colors.END} pour résoudre les problèmes")
        print(f"   ou lancez: {Colors.BOLD}python quickstart.py{Colors.END}")
    
    print()
    return passed == total


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠️  Tests interrompus{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{Colors.RED}❌ Erreur inattendue: {e}{Colors.END}")
        traceback.print_exc()
        sys.exit(1)