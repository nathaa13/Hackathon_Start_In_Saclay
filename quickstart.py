#!/usr/bin/env python3
"""
Script de démarrage rapide pour Symone AI Platform
Exécuter: python quickstart.py
"""
import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Affiche un header stylisé"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def check_python_version():
    """Vérifie la version de Python"""
    print("🔍 Vérification version Python...")
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ requis")
        print(f"   Version actuelle: {sys.version_info.major}.{sys.version_info.minor}")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")


def create_directories():
    """Crée les dossiers nécessaires"""
    print("\n📁 Création des dossiers...")
    
    dirs = [
        'data/raw',
        'data/processed',
        'data/vector_stores',
        'models/saved',
        'logs',
        'demo/pages'
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {dir_path}")


def check_env_file():
    """Vérifie le fichier .env"""
    print("\n🔐 Vérification configuration...")
    
    if not os.path.exists('.env'):
        print("⚠️  Fichier .env non trouvé")
        print("   Création depuis .env.example...")
        
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            print("   ✅ .env créé")
            print("\n⚠️  IMPORTANT: Éditez .env et ajoutez vos clés API!")
            print("   Minimum requis: GOOGLE_API_KEY (gratuit)")
            print("   Obtenir sur: https://makersuite.google.com/app/apikey")
            return False
        else:
            print("   ❌ .env.example non trouvé")
            return False
    else:
        print("   ✅ .env existe")
        
        # Vérifier si des clés sont configurées
        from dotenv import load_dotenv
        load_dotenv()
        
        has_key = any([
            os.getenv('OPENAI_API_KEY'),
            os.getenv('GOOGLE_API_KEY'),
            os.getenv('ANTHROPIC_API_KEY')
        ])
        
        if not has_key:
            print("\n⚠️  Aucune clé API détectée dans .env")
            print("   Ajoutez au moins GOOGLE_API_KEY (gratuit)")
            return False
        
        print("   ✅ Clé API détectée")
        return True


def install_dependencies():
    """Installe les dépendances"""
    print("\n📦 Installation des dépendances...")
    print("   (Cela peut prendre quelques minutes...)")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            check=True,
            capture_output=True
        )
        print("   ✅ Dépendances installées")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur d'installation: {e}")
        return False


def generate_data():
    """Génère les données de test"""
    print("\n📊 Génération des données de test...")
    
    try:
        from utils.data_generator import SymoneDataGenerator
        generator = SymoneDataGenerator()
        generator.generate_all_datasets()
        print("   ✅ Données générées")
        return True
    except Exception as e:
        print(f"   ⚠️  Erreur: {e}")
        print("   Les données seront générées au premier lancement")
        return False


def run_tests():
    """Lance des tests rapides"""
    print("\n🧪 Tests rapides...")
    
    tests_passed = True
    
    # Test 1: Import des modules principaux
    print("   Test 1: Imports...")
    try:
        from utils.config import config
        from utils.carbon_calculator import CarbonCalculator
        print("      ✅ Imports OK")
    except Exception as e:
        print(f"      ❌ Erreur: {e}")
        tests_passed = False
    
    # Test 2: Calculateur CO2
    print("   Test 2: Carbon Calculator...")
    try:
        calc = CarbonCalculator()
        result = calc.calculate_footprint('symone_biognv', 460, 2)
        print(f"      ✅ Calcul OK ({result.total_co2_kg:.2f} kg CO2)")
    except Exception as e:
        print(f"      ❌ Erreur: {e}")
        tests_passed = False
    
    # Test 3: Configuration
    print("   Test 3: Configuration...")
    try:
        from utils.config import config
        routes = config.ROUTES
        print(f"      ✅ {len(routes)} routes configurées")
    except Exception as e:
        print(f"      ❌ Erreur: {e}")
        tests_passed = False
    
    return tests_passed


def main():
    """Fonction principale"""
    print_header("🚀 SYMONE AI PLATFORM - QUICKSTART")
    
    print("Bienvenue dans le setup de Symone AI Platform!")
    print("Ce script va configurer votre environnement.\n")
    
    # 1. Vérifier Python
    check_python_version()
    
    # 2. Créer dossiers
    create_directories()
    
    # 3. Vérifier .env
    env_ok = check_env_file()
    
    # 4. Demander installation dépendances
    print("\n" + "-"*70)
    install = input("\n📦 Installer les dépendances Python? (o/n): ").lower()
    
    if install == 'o':
        deps_ok = install_dependencies()
    else:
        print("   ⏭️  Installation ignorée")
        print("   Vous pouvez installer manuellement: pip install -r requirements.txt")
        deps_ok = False
    
    # 5. Générer données si possible
    if deps_ok and env_ok:
        print("\n" + "-"*70)
        gen_data = input("\n📊 Générer les données de test? (o/n): ").lower()
        
        if gen_data == 'o':
            generate_data()
        else:
            print("   ⏭️  Génération ignorée")
    
    # 6. Tests
    if deps_ok:
        run_tests()
    
    # 7. Résumé final
    print_header("📋 RÉSUMÉ")
    
    if not env_ok:
        print("⚠️  ACTION REQUISE:")
        print("   1. Éditez le fichier .env")
        print("   2. Ajoutez votre GOOGLE_API_KEY (gratuit)")
        print("   3. Obtenir sur: https://makersuite.google.com/app/apikey")
        print()
    
    if deps_ok and env_ok:
        print("✅ Configuration terminée avec succès!")
        print("\n🚀 Pour démarrer l'application:")
        print("   streamlit run demo/app.py")
        print("\n📚 Pour voir la documentation:")
        print("   cat README.md")
        print("\n🧪 Pour tester un module:")
        print("   python models/demand_forecasting_ml_llm.py")
        print("   python utils/carbon_calculator.py")
    else:
        print("⚠️  Configuration incomplète")
        print("   Suivez les instructions ci-dessus pour terminer")
    
    print("\n" + "="*70)
    print("💡 Besoin d'aide? Consultez le README.md")
    print("🌱 Bon hackathon!")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Installation interrompue")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erreur inattendue: {e}")
        sys.exit(1)