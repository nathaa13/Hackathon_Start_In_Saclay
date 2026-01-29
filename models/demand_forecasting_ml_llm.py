# demand_forecasting_ml_llm.py
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from langchain.chat_models import ChatOpenAI
import json

class SymoneDemandForecaster:
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.llm = ChatOpenAI(temperature=0.2, model="gpt-4")
        
    def create_features(self, df):
        """Crée features temporelles et contextuelles"""
        df = df.copy()
        
        # Features temporelles
        df['day_of_week'] = df['date'].dt.dayofweek
        df['month'] = df['date'].dt.month
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_holiday'] = df['date'].isin(self.get_french_holidays()).astype(int)
        
        # Features de tendance
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['days_to_holiday'] = df.apply(
            lambda x: self.days_to_next_holiday(x['date']), axis=1
        )
        
        # Features lag
        df['bookings_lag_7'] = df['bookings'].shift(7)
        df['bookings_lag_14'] = df['bookings'].shift(14)
        df['bookings_rolling_mean_7'] = df['bookings'].rolling(7).mean()
        
        return df
    
    def get_french_holidays(self):
        """Retourne jours fériés français 2026"""
        holidays = pd.to_datetime([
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
    
    def train(self, historical_data):
        """Entraîne le modèle"""
        df = self.create_features(historical_data)
        df = df.dropna()
        
        feature_cols = [
            'day_of_week', 'month', 'is_weekend', 'is_holiday',
            'week_of_year', 'days_to_holiday', 'bookings_lag_7',
            'bookings_lag_14', 'bookings_rolling_mean_7'
        ]
        
        X = df[feature_cols]
        y = df['bookings']
        
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        
        return self.model.score(X_scaled, y)
    
    def predict_with_explanation(self, future_dates, route_info):
        """Prédiction + explication LLM"""
        
        # Prédiction ML
        future_df = pd.DataFrame({'date': future_dates})
        future_df['bookings'] = 0  # placeholder
        future_df = self.create_features(future_df)
        
        feature_cols = [
            'day_of_week', 'month', 'is_weekend', 'is_holiday',
            'week_of_year', 'days_to_holiday', 'bookings_lag_7',
            'bookings_lag_14', 'bookings_rolling_mean_7'
        ]
        
        X_future = future_df[feature_cols].fillna(future_df[feature_cols].mean())
        X_future_scaled = self.scaler.transform(X_future)
        
        predictions = self.model.predict(X_future_scaled)
        
        # Feature importance
        importances = pd.DataFrame({
            'feature': feature_cols,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        # Explication LLM
        explanation_prompt = f"""
        Analyse ces prédictions de demande pour Symone:
        
        Route: {route_info['route']}
        
        Prédictions:
        {pd.DataFrame({'date': future_dates, 'predicted_bookings': predictions}).to_string()}
        
        Top features influentes:
        {importances.head(5).to_string()}
        
        Explique de manière claire:
        1. Pourquoi ces variations de demande
        2. Facteurs clés identifiés
        3. Recommandations opérationnelles (tarifs, capacité)
        4. Opportunités commerciales
        
        Sois concret et actionnable pour l'équipe Symone.
        """
        
        explanation = self.llm.predict(explanation_prompt)
        
        return {
            'predictions': predictions,
            'dates': future_dates,
            'feature_importance': importances,
            'explanation': explanation
        }

# Utilisation
forecaster = SymoneDemandForecaster()

# Créer données historiques simulées
historical = pd.DataFrame({
    'date': pd.date_range('2025-06-01', '2026-01-28', freq='D'),
    'bookings': np.random.poisson(15, 242) + np.sin(np.arange(242)/7) * 5
})

# Entraîner
score = forecaster.train(historical)
print(f"R² Score: {score:.3f}")

# Prédire prochaines 2 semaines
future_dates = pd.date_range('2026-01-29', '2026-02-11', freq='D')
results = forecaster.predict_with_explanation(
    future_dates,
    {'route': 'Paris-Lyon', 'capacity': 20}
)

print("\n📈 PRÉDICTIONS:")
print(pd.DataFrame({
    'Date': results['dates'],
    'Réservations prévues': results['predictions'].round()
}))

print("\n🤖 ANALYSE IA:")
print(results['explanation'])