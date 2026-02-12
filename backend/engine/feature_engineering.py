import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

class FeatureEngineer:
    def __init__(self, df: pd.DataFrame, target: str):
        self.df = df
        self.target = target
        self.preprocessor = None

    def process(self) -> pd.DataFrame:
        """
        Automated Feature Engineering pipeline:
        1. Impute missing values.
        2. Scale numerical features.
        3. One-Hot Encode categorical features.
        """
        X = self.df.drop(columns=[self.target])
        y = self.df[self.target]

        numeric_features = X.select_dtypes(include=['int64', 'float64']).columns
        categorical_features = X.select_dtypes(include=['object', 'category']).columns

        numeric_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', StandardScaler())
        ])

        categorical_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
            ('onehot', OneHotEncoder(handle_unknown='ignore'))
        ])

        self.preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, numeric_features),
                ('cat', categorical_transformer, categorical_features)
            ])

        X_processed = self.preprocessor.fit_transform(X)
        
        # Reconstruct DataFrame (simplified for demonstration)
        # In production, you'd handle sparse matrices and column names more robustly
        if hasattr(X_processed, "toarray"):
            X_processed = X_processed.toarray()
            
        return X_processed, y

    def save_pipeline(self, path: str):
        import joblib
        joblib.dump(self.preprocessor, path)
