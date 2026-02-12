import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, f1_score, mean_squared_error
import joblib
import os
import models

class ModelTrainer:
    def __init__(self, dataset_path: str, target_column: str, model_type: str = "classification"):
        self.df = pd.read_csv(dataset_path)
        self.target = target_column
        self.model_type = model_type
        self.artifacts_dir = "data/artifacts"
        os.makedirs(self.artifacts_dir, exist_ok=True)

    def train(self) -> dict:
        X = self.df.drop(columns=[self.target])
        y = self.df[self.target]
        
        # Simple Feature Engineering: Fill NA
        X = X.select_dtypes(include=['number']).fillna(0)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        if self.model_type == "classification":
            model = RandomForestClassifier(n_estimators=100)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            metrics = {
                "accuracy": accuracy_score(y_test, y_pred),
                "f1_score": f1_score(y_test, y_pred, average='weighted'),
                "auc_roc": 0.0 # Placeholder
            }
        else:
            from sklearn.metrics import r2_score, mean_squared_error
            model = RandomForestRegressor(n_estimators=100)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            metrics = {
                "r2_score": r2_score(y_test, y_pred),
                "mse": mean_squared_error(y_test, y_pred),
                "accuracy": r2_score(y_test, y_pred) # Map R2 to accuracy for UI display fallback
            }
            
        # Save Artifacts
        model_name = f"model_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.joblib"
        model_path = os.path.join(self.artifacts_dir, model_name)
        joblib.dump(model, model_path)
        
        return {
            "metrics": metrics,
            "artifact_path": model_path
        }
