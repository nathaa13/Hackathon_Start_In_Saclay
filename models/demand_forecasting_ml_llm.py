# demand_forecasting_ml_llm.py - VERSION AMÉLIORÉE
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os

# Tentative d'import XGBoost (optionnel)
try:
    from xgboost import XGBRegressor
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("⚠️ XGBoost non disponible, utilisation de RandomForest")

from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()


class SymoneDemandForecaster:
    """
    Prédicteur de demande avancé avec:
    - Multiple ML models (RF, XGBoost, GradientBoosting)
    - Feature engineering avancé
    - Explications LLM détaillées
    - Métriques de performance
    """
    
    def __init__(self, model_type='random_forest', use_openai=False):
        """
        Args:
            model_type: 'random_forest', 'xgboost', ou 'gradient_boosting'
            use_openai: True pour GPT-4, False pour Gemini (gratuit)
        """
        self.model_type = model_type
        self.model = self._initialize_model()
        self.scaler = StandardScaler()
        
        # LLM pour explications
        if use_openai:
            self.llm = ChatOpenAI(temperature=0.2, model="gpt-4o")
        else:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash", 
                temperature=0.2,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )

        
        self.feature_names = []
        self.metrics = {}
        
    def _initialize_model(self):
        """Initialise le modèle ML selon le type"""
        if self.model_type == 'random_forest':
            return RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        elif self.model_type == 'gradient_boosting':
            return GradientBoostingRegressor(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=6,
                random_state=42
            )
        elif self.model_type == 'xgboost' and XGBOOST_AVAILABLE:
            return XGBRegressor(
                n_estimators=200,
                learning_rate=0.05,
                max_depth=6,
                random_state=42
            )
        else:
            print("⚠️ Modèle par défaut: RandomForest")
            return RandomForestRegressor(n_estimators=100, random_state=42)
    
    def create_features(self, df):
        """Crée features temporelles et contextuelles avancées"""
        df = df.copy()
        
        # Features temporelles de base
        df['day_of_week'] = df['date'].dt.dayofweek
        df['month'] = df['date'].dt.month
        df['day_of_month'] = df['date'].dt.day
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['quarter'] = df['date'].dt.quarter
        
        # Features booléennes
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_friday'] = (df['day_of_week'] == 4).astype(int)
        df['is_monday'] = (df['day_of_week'] == 0).astype(int)
        
        # Jours fériés français
        df['is_holiday'] = df['date'].isin(self.get_french_holidays()).astype(int)
        df['days_to_holiday'] = df.apply(
            lambda x: self.days_to_next_holiday(x['date']), axis=1
        )
        df['days_from_holiday'] = df.apply(
            lambda x: self.days_from_last_holiday(x['date']), axis=1
        )
        
        # Saison
        df['is_summer'] = df['month'].isin([6, 7, 8]).astype(int)
        df['is_winter'] = df['month'].isin([12, 1, 2]).astype(int)
        
        # Vacances scolaires (approximatif)
        df['is_school_vacation'] = df.apply(
            lambda x: self._is_school_vacation(x['date']), axis=1
        )
        
        # Features lag (historique)
        if 'bookings' in df.columns:
            df['bookings_lag_1'] = df['bookings'].shift(1)
            df['bookings_lag_7'] = df['bookings'].shift(7)
            df['bookings_lag_14'] = df['bookings'].shift(14)
            df['bookings_lag_30'] = df['bookings'].shift(30)
            
            # Moyennes mobiles
            df['bookings_rolling_mean_7'] = df['bookings'].rolling(7, min_periods=1).mean()
            df['bookings_rolling_mean_14'] = df['bookings'].rolling(14, min_periods=1).mean()
            df['bookings_rolling_mean_30'] = df['bookings'].rolling(30, min_periods=1).mean()
            
            # Std mobiles (volatilité)
            df['bookings_rolling_std_7'] = df['bookings'].rolling(7, min_periods=1).std()
            
            # Tendance
            df['bookings_trend'] = df['bookings'].rolling(14, min_periods=1).mean() - \
                                   df['bookings'].rolling(30, min_periods=1).mean()
        
        return df
    
    def _is_school_vacation(self, date):
        """Détermine si une date est en vacances scolaires"""
        vacation_periods = [
            (pd.Timestamp('2025-07-05'), pd.Timestamp('2025-09-01')),    # Été
            (pd.Timestamp('2025-10-18'), pd.Timestamp('2025-11-03')),   # Toussaint
            (pd.Timestamp('2025-12-20'), pd.Timestamp('2026-01-05')),   # Noël
            (pd.Timestamp('2026-02-14'), pd.Timestamp('2026-03-02')),   # Hiver
            (pd.Timestamp('2026-04-11'), pd.Timestamp('2026-04-27')),   # Printemps
            (pd.Timestamp('2026-07-04'), pd.Timestamp('2026-09-01')),   # Été 2026
        ]
        return any(start <= date <= end for start, end in vacation_periods)
    
    def get_french_holidays(self):
        """Retourne jours fériés français 2025-2026"""
        holidays = pd.to_datetime([
            '2025-01-01', '2025-04-21', '2025-05-01', '2025-05-08',
            '2025-05-29', '2025-06-09', '2025-07-14', '2025-08-15',
            '2025-11-01', '2025-11-11', '2025-12-25',
            '2026-01-01', '2026-04-06', '2026-05-01', '2026-05-08',
            '2026-05-14', '2026-05-25', '2026-07-14', '2026-08-15',
            '2026-11-01', '2026-11-11', '2026-12-25'
        ])
        return holidays
    
    def days_to_next_holiday(self, date):
        """Calcule jours jusqu'au prochain jour férié"""
        holidays = self.get_french_holidays()
        future_holidays = holidays[holidays > date]
        if len(future_holidays) > 0:
            return (future_holidays.min() - date).days
        return 365
    
    def days_from_last_holiday(self, date):
        """Calcule jours depuis le dernier jour férié"""
        holidays = self.get_french_holidays()
        past_holidays = holidays[holidays < date]
        if len(past_holidays) > 0:
            return (date - past_holidays.max()).days
        return 365
    
    def train(self, historical_data, test_size=0.2):
        """Entraîne le modèle avec validation"""
        print(f"🚀 Entraînement avec {self.model_type}...\n")
        
        df = self.create_features(historical_data)
        df = df.dropna()
        
        feature_cols = [
            'day_of_week', 'month', 'day_of_month', 'week_of_year', 'quarter',
            'is_weekend', 'is_friday', 'is_monday', 'is_holiday',
            'days_to_holiday', 'days_from_holiday',
            'is_summer', 'is_winter', 'is_school_vacation',
            'bookings_lag_1', 'bookings_lag_7', 'bookings_lag_14', 'bookings_lag_30',
            'bookings_rolling_mean_7', 'bookings_rolling_mean_14', 'bookings_rolling_mean_30',
            'bookings_rolling_std_7', 'bookings_trend'
        ]
        
        self.feature_names = feature_cols
        
        X = df[feature_cols]
        y = df['bookings']
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, shuffle=False
        )
        
        # Scaling
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Entraînement
        self.model.fit(X_train_scaled, y_train)
        
        # Prédictions
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Métriques
        self.metrics = {
            'train': {
                'r2': r2_score(y_train, y_pred_train),
                'mae': mean_absolute_error(y_train, y_pred_train),
                'rmse': np.sqrt(mean_squared_error(y_train, y_pred_train))
            },
            'test': {
                'r2': r2_score(y_test, y_pred_test),
                'mae': mean_absolute_error(y_test, y_pred_test),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred_test))
            }
        }
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, 
                                    cv=5, scoring='r2')
        self.metrics['cv_mean'] = cv_scores.mean()
        self.metrics['cv_std'] = cv_scores.std()
        
        print(f"📊 MÉTRIQUES D'ENTRAÎNEMENT:")
        print(f"   Train R²: {self.metrics['train']['r2']:.3f}")
        print(f"   Test R²:  {self.metrics['test']['r2']:.3f}")
        print(f"   Test MAE: {self.metrics['test']['mae']:.2f} réservations")
        print(f"   Test RMSE: {self.metrics['test']['rmse']:.2f}")
        print(f"   CV Score: {self.metrics['cv_mean']:.3f} (+/- {self.metrics['cv_std']:.3f})")
        
        return self.metrics
    
    def predict_with_explanation(self, future_dates, route_info, historical_context=None):
        """Prédiction + explication LLM détaillée"""
        
        # Prédiction ML
        future_df = pd.DataFrame({'date': future_dates})
        future_df['bookings'] = 0  # placeholder
        future_df = self.create_features(future_df)
        
        X_future = future_df[self.feature_names].fillna(
            future_df[self.feature_names].mean()
        )
        X_future_scaled = self.scaler.transform(X_future)
        
        predictions = self.model.predict(X_future_scaled)
        
        # Intervalle de confiance (approximatif)
        if hasattr(self.model, 'estimators_'):
            # Pour RandomForest et GradientBoosting
            predictions_all = np.array([
                tree.predict(X_future_scaled) 
                for tree in self.model.estimators_[:50]  # Limite à 50 pour performance
            ])
            std_predictions = predictions_all.std(axis=0)
            confidence_interval = {
                'lower': predictions - 1.96 * std_predictions,
                'upper': predictions + 1.96 * std_predictions
            }
        else:
            # Approximation simple
            confidence_interval = {
                'lower': predictions * 0.85,
                'upper': predictions * 1.15
            }
        
        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            importances = pd.DataFrame({
                'feature': self.feature_names,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
        else:
            importances = pd.DataFrame({'feature': [], 'importance': []})
        
        # Préparer données pour LLM
        predictions_df = pd.DataFrame({
            'date': future_dates,
            'predicted_bookings': predictions.round(),
            'confidence_lower': confidence_interval['lower'].round(),
            'confidence_upper': confidence_interval['upper'].round(),
            'day_name': future_dates.strftime('%A')
        })
        
        # Explication LLM
        explanation_prompt = f"""
Analyse ces prédictions de demande pour Symone:

📍 ROUTE: {route_info['route']}
📊 MODÈLE: {self.model_type} (R² = {self.metrics.get('test', {}).get('r2', 0):.3f})

PRÉDICTIONS (14 prochains jours):
{predictions_df.to_string(index=False)}

TOP 5 FACTEURS INFLUENTS:
{importances.head(5).to_string(index=False) if not importances.empty else "Non disponible"}

CONTEXTE HISTORIQUE:
{historical_context if historical_context else "Demande moyenne: 15 réservations/jour"}

📝 ANALYSE DEMANDÉE:

1. **Tendances identifiées** 
   - Quels patterns observe-t-on sur ces 14 jours?
   - Jours de forte/faible demande et pourquoi?

2. **Facteurs d'influence**
   - Quels sont les 3 facteurs les plus déterminants?
   - Impact des weekends, vacances, jours fériés?

3. **Recommandations opérationnelles**
   a) TARIFICATION: Quand appliquer prix dynamiques?
   b) CAPACITÉ: Quand déployer plusieurs Symones?
   c) MARKETING: Quels jours promouvoir les réservations?

4. **Opportunités commerciales**
   - Créneaux à fort potentiel
   - Segments clients à cibler

5. **Alertes et risques**
   - Jours de sur/sous-capacité potentielle
   - Recommandations préventives

Sois concret, chiffré et actionnable. Format en sections claires avec emojis.
"""
        
        explanation = self.llm.invoke(explanation_prompt)
        
        # Extraire le contenu selon le type de LLM
        if hasattr(explanation, 'content'):
            explanation_text = explanation.content
        else:
            explanation_text = str(explanation)
        
        return {
            'predictions': predictions,
            'predictions_df': predictions_df,
            'confidence_interval': confidence_interval,
            'dates': future_dates,
            'feature_importance': importances,
            'explanation': explanation_text,
            'metrics': self.metrics
        }
    
    def save_model(self, filepath='models/saved/demand_forecaster.pkl'):
        """Sauvegarde le modèle entraîné"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'metrics': self.metrics,
            'model_type': self.model_type
        }, filepath)
        print(f"✅ Modèle sauvegardé: {filepath}")
    
    def load_model(self, filepath='models/saved/demand_forecaster.pkl'):
        """Charge un modèle sauvegardé"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.scaler = data['scaler']
        self.feature_names = data['feature_names']
        self.metrics = data['metrics']
        self.model_type = data['model_type']
        print(f"✅ Modèle chargé: {filepath}")


# Utilisation et tests
if __name__ == "__main__":
    # Créer données historiques simulées plus réalistes
    np.random.seed(42)
    dates = pd.date_range('2025-06-01', '2026-01-28', freq='D')
    
    # Simulation avec patterns réalistes
    base = 15
    trend = np.linspace(0, 5, len(dates))  # Tendance croissante
    weekly = 5 * np.sin(np.arange(len(dates)) * 2 * np.pi / 7)  # Cycle hebdomadaire
    noise = np.random.normal(0, 2, len(dates))
    
    bookings = base + trend + weekly + noise
    bookings = np.maximum(0, bookings).astype(int)
    
    historical = pd.DataFrame({
        'date': dates,
        'bookings': bookings
    })
    
    # Test avec différents modèles
    models_to_test = ['random_forest', 'gradient_boosting']
    if XGBOOST_AVAILABLE:
        models_to_test.append('xgboost')
    
    best_model = None
    best_score = 0
    
    for model_type in models_to_test:
        print(f"\n{'='*60}")
        print(f"TEST: {model_type.upper()}")
        print(f"{'='*60}\n")
        
        forecaster = SymoneDemandForecaster(
            model_type=model_type,
            use_openai=False  # Utiliser Gemini (gratuit)
        )
        
        # Entraîner
        metrics = forecaster.train(historical)
        
        if metrics['test']['r2'] > best_score:
            best_score = metrics['test']['r2']
            best_model = forecaster
    
    print(f"\n🏆 MEILLEUR MODÈLE: {best_model.model_type} (R² = {best_score:.3f})")
    
    # Prédire avec le meilleur modèle
    future_dates = pd.date_range('2026-01-29', '2026-02-11', freq='D')
    results = best_model.predict_with_explanation(
        future_dates,
        {'route': 'Paris-Lyon', 'capacity': 20},
        historical_context=f"Demande moyenne historique: {historical['bookings'].mean():.1f} réservations/jour"
    )
    
    print("\n📈 PRÉDICTIONS AVEC INTERVALLES DE CONFIANCE:")
    print(results['predictions_df'])
    
    print("\n🔝 TOP 5 FEATURES:")
    print(results['feature_importance'].head(5))
    
    print("\n🤖 ANALYSE IA COMPLÈTE:")
    print(results['explanation'])
    
    # Sauvegarder le meilleur modèle
    best_model.save_model()