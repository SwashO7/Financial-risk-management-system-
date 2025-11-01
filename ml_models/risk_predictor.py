"""
XGBoost-based risk prediction model for credit risk assessment.
Combines structured financial data with RAG-derived sentiment features.
"""

import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import config


class RiskPredictor:
    """
    Credit risk prediction using XGBoost classifier.
    Predicts risk levels: Low, Medium, High.
    """
    
    def __init__(self, model_path: Optional[Path] = None):
        """
        Initialize the risk predictor.
        
        Args:
            model_path: Path to saved model. If None, uses config path.
        """
        self.model_path = model_path or config.XGBOOST_MODEL_PATH
        self.model = None
        self.scaler = None
        self.feature_columns = config.FEATURE_COLUMNS
        self.thresholds = config.RISK_THRESHOLDS
        
        # Try to load existing model
        self._load_model()
    
    def _load_model(self) -> bool:
        """
        Load pre-trained model and scaler from disk.
        
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    saved_data = pickle.load(f)
                    self.model = saved_data['model']
                    self.scaler = saved_data['scaler']
                    print(f"Model loaded from {self.model_path}")
                    return True
        except Exception as e:
            print(f"Could not load model: {e}")
        
        return False
    
    def train_model(self, data_path: Optional[Path] = None) -> Dict:
        """
        Train XGBoost model on Lending Club style data.
        
        Args:
            data_path: Path to training data CSV
            
        Returns:
            Training metrics dictionary
        """
        # Generate synthetic training data if no path provided
        if data_path is None or not data_path.exists():
            print("Generating synthetic training data...")
            X, y = self._generate_synthetic_data(n_samples=5000)
        else:
            # Load real data
            df = pd.read_csv(data_path)
            X = df[self.feature_columns]
            y = df['default']  # 1 = default, 0 = no default
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train XGBoost model
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='logloss'
        )
        
        self.model.fit(
            X_train_scaled, y_train,
            eval_set=[(X_test_scaled, y_test)],
            verbose=False
        )
        
        # Evaluate
        train_accuracy = self.model.score(X_train_scaled, y_train)
        test_accuracy = self.model.score(X_test_scaled, y_test)
        
        # Save model
        self._save_model()
        
        return {
            "train_accuracy": round(train_accuracy, 4),
            "test_accuracy": round(test_accuracy, 4),
            "n_samples": len(X),
            "n_features": len(self.feature_columns)
        }
    
    def _generate_synthetic_data(self, n_samples: int = 5000) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Generate synthetic Lending Club style data for training.
        
        Args:
            n_samples: Number of samples to generate
            
        Returns:
            Tuple of (features DataFrame, labels array)
        """
        np.random.seed(42)
        
        # Generate features
        data = {
            "loan_amount": np.random.uniform(1000, 40000, n_samples),
            "annual_income": np.random.lognormal(10.5, 0.7, n_samples),
            "dti": np.random.uniform(0, 45, n_samples),
            "credit_score": np.random.normal(700, 80, n_samples),
            "employment_length": np.random.randint(0, 30, n_samples),
            "loan_term": np.random.choice([36, 60], n_samples),
            "interest_rate": np.random.uniform(5, 25, n_samples),
            "sentiment_score": np.random.uniform(-0.5, 0.5, n_samples)
        }
        
        X = pd.DataFrame(data)
        
        # Generate labels based on risk factors
        risk_score = (
            (X['dti'] / 45) * 0.3 +
            ((800 - X['credit_score']) / 200) * 0.35 +
            (X['interest_rate'] / 25) * 0.2 +
            ((X['loan_amount'] / X['annual_income']) * 2) * 0.1 +
            ((-X['sentiment_score'] + 0.5) / 1.0) * 0.05
        )
        
        # Convert to binary labels with some randomness
        threshold = risk_score.median()
        y = (risk_score > threshold).astype(int)
        
        # Add some noise
        noise_idx = np.random.choice(n_samples, size=int(n_samples * 0.1), replace=False)
        y[noise_idx] = 1 - y[noise_idx]
        
        return X, y
    
    def predict_risk(self, features: Dict) -> Dict:
        """
        Predict risk level for given financial features.
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with risk_level, probability, and confidence
        """
        if self.model is None:
            # Train model if not loaded
            print("No model found. Training new model...")
            self.train_model()
        
        # Prepare features
        X = pd.DataFrame([features])[self.feature_columns]
        X_scaled = self.scaler.transform(X)
        
        # Get prediction probability
        proba = self.model.predict_proba(X_scaled)[0]
        default_probability = proba[1]  # Probability of default
        
        # Determine risk level
        if default_probability < self.thresholds["low"]:
            risk_level = "Low"
            color = "#4CAF50"
        elif default_probability < self.thresholds["medium"]:
            risk_level = "Medium"
            color = "#FF9800"
        else:
            risk_level = "High"
            color = "#f44336"
        
        # Get feature importance for top factors
        feature_importance = dict(zip(
            self.feature_columns,
            self.model.feature_importances_
        ))
        top_factors = sorted(
            feature_importance.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        return {
            "risk_level": risk_level,
            "probability": round(float(default_probability), 4),
            "confidence": round(float(max(proba)), 4),
            "color": color,
            "top_factors": [
                {"name": self._format_feature_name(name), "importance": round(float(imp), 3)}
                for name, imp in top_factors
            ],
            "recommendation": self._get_recommendation(risk_level, features)
        }
    
    def _format_feature_name(self, feature: str) -> str:
        """Convert feature name to readable format."""
        name_map = {
            "loan_amount": "Loan Amount",
            "annual_income": "Annual Income",
            "dti": "Debt-to-Income Ratio",
            "credit_score": "Credit Score",
            "employment_length": "Employment Length",
            "loan_term": "Loan Term",
            "interest_rate": "Interest Rate",
            "sentiment_score": "Market Sentiment"
        }
        return name_map.get(feature, feature.replace("_", " ").title())
    
    def _get_recommendation(self, risk_level: str, features: Dict) -> str:
        """Generate recommendation based on risk level and features."""
        if risk_level == "Low":
            return "Application approved. Low risk profile with favorable financial metrics."
        elif risk_level == "Medium":
            return "Further review recommended. Consider additional collateral or co-signer."
        else:
            recommendations = []
            if features.get("credit_score", 700) < 650:
                recommendations.append("improve credit score")
            if features.get("dti", 0) > 35:
                recommendations.append("reduce debt-to-income ratio")
            if features.get("sentiment_score", 0) < -0.3:
                recommendations.append("wait for improved market conditions")
            
            if recommendations:
                return f"High risk. Suggest: {', '.join(recommendations)}."
            return "High risk profile. Application requires substantial review or denial."
    
    def _save_model(self):
        """Save trained model and scaler to disk."""
        # Create directory if it doesn't exist
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler
            }, f)
        print(f"Model saved to {self.model_path}")


# Singleton instance
_risk_predictor = None

def get_risk_predictor() -> RiskPredictor:
    """Get or create the RiskPredictor singleton instance."""
    global _risk_predictor
    if _risk_predictor is None:
        _risk_predictor = RiskPredictor()
    return _risk_predictor
