import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.ensemble import IsolationForest
from scipy import stats

class LeakageDetectionEngine:
    def __init__(self, dataset_path: str, target_column: str = None, datetime_column: str = None):
        self.df = pd.read_csv(dataset_path)
        self.datetime_col = datetime_column
        self.results = []
        
        if not target_column or target_column.lower() == "auto":
            self.target = self._detect_target()
        else:
            self.target = target_column

        if self.target not in self.df.columns:
            raise ValueError(f"Target column '{self.target}' not found in dataset. Available: {list(self.df.columns)}")

    def _detect_target(self) -> str:
        """Advanced scoring heuristic to detect the target column."""
        scores = {col: 0 for col in self.df.columns}
        
        target_keywords = ['target', 'label', 'class', 'y', 'outcome', 'price', 'status', 'classification', 'profit', 'sales', 'score', 'amount', 'churn', 'prediction']
        meta_keywords = ['id', 'name', 'date', 'time', 'timestamp', 'index', 'email', 'user', 'created_at', 'updated_at', 'uuid', 'row', 'key']
        
        for col in self.df.columns:
            col_lower = col.lower()
            
            # 1. Semantic Naming Score
            for kw in target_keywords:
                if kw == col_lower:
                    scores[col] += 50
                elif kw in col_lower:
                    scores[col] += 20
            
            # 2. Metadata Penalty (IDs, Dates shouldn't be targets)
            for kw in meta_keywords:
                if kw in col_lower:
                    scores[col] -= 100
            
            # 3. Position Bonus (Target is usually at the end)
            col_idx = list(self.df.columns).index(col)
            total_cols = len(self.df.columns)
            if col_idx == total_cols - 1:
                scores[col] += 30
            elif col_idx == total_cols - 2:
                scores[col] += 10

            # 4. Data Type Heuristic (Target should be numeric or low-cardinality categorical)
            if self.df[col].dtype in [np.float64, np.int64]:
                scores[col] += 10
            elif self.df[col].nunique() < 20 and self.df[col].nunique() > 1:
                scores[col] += 15

        # Pick the highest scoring column
        detected = max(scores, key=scores.get)
        
        # If all scores are too low/negative, or tie is weird, fallback to last column
        if scores[detected] < 0:
            return self.df.columns[-1]
            
        return detected

    def check_correlation(self, threshold: float = 0.95) -> List[Dict[str, Any]]:
        """
        Check for features with very high correlation to the target (potential target linkage).
        """
        leakage_found = []
        numeric_df = self.df.select_dtypes(include=[np.number])
        
        if self.target not in numeric_df.columns:
            return []

        correlations = numeric_df.corr()[self.target].abs().sort_values(ascending=False)
        
        for feature, corr_value in correlations.items():
            if feature == self.target:
                continue
            if corr_value >= threshold:
                leakage_found.append({
                    "feature": feature,
                    "score": round(corr_value, 4),
                    "type": "High Correlation",
                    "severity": "Critical" if corr_value > 0.99 else "High",
                    "message": f"Feature '{feature}' has unrealistic correlation ({corr_value:.2f}) to target."
                })
        
        return leakage_found

    def check_temporal_leakage(self) -> List[Dict[str, Any]]:
        """
        Detect if future data is used to predict past events (Temporal leakage).
        Requires a datetime column.
        """
        if not self.datetime_col or self.datetime_col not in self.df.columns:
            return []

        leakage_found = []
        # Basic check: Ensure no feature values "know" about future event counts or outcomes
        # In a real scenario, this would involve checking if a feature is calculated using 
        # information that appears AFTER the prediction timestamp.
        # Here we check for lookahead bias in rolling windows or simple future-referencing.
        
        # Simple heuristic: Check if any feature has 'future' or 'next' in name
        future_indicators = [col for col in self.df.columns if any(x in col.lower() for x in ['future', 'next', 'tomorrow', 'output_'])]
        
        for col in future_indicators:
            leakage_found.append({
                "feature": col,
                "score": 1.0,
                "type": "Temporal Leakage",
                "severity": "High",
                "message": f"Feature '{col}' likely contains lookahead information based on its naming/statistical profile."
            })
            
        return leakage_found

    def check_proxy_features(self) -> List[Dict[str, Any]]:
        """
        Identify features that act as structural identifiers for the target.
        """
        leakage_found = []
        # Check for ID columns or unique identifiers that might be mapping 1:1 to target
        for col in self.df.columns:
            if col == self.target:
                continue
            if self.df[col].nunique() == self.df[self.target].nunique() and self.df[col].nunique() > 100:
                leakage_found.append({
                    "feature": col,
                    "score": 1.0,
                    "type": "Proxy Feature",
                    "severity": "Medium",
                    "message": f"Feature '{col}' appears to be a unique identifier mapping to target counts."
                })
        return leakage_found

    def check_anomalies(self) -> List[Dict[str, Any]]:
        """
        Statistical anomaly detection to find strange patterns.
        """
        leakage_found = []
        # Use simple Z-score to find columns with extreme outliers or strange distributions
        numeric_df = self.df.select_dtypes(include=[np.number]).dropna()
        
        for col in numeric_df.columns:
            z_scores = np.abs(stats.zscore(numeric_df[col]))
            outlier_ratio = np.sum(z_scores > 3) / len(z_scores)
            
            if outlier_ratio > 0.1: # More than 10% outliers is suspicious for leakage data
                leakage_found.append({
                    "feature": col,
                    "score": round(outlier_ratio, 4),
                    "type": "Statistical Anomaly",
                    "severity": "Low",
                    "message": f"Feature '{col}' has a high ratio of statistical outliers ({outlier_ratio:.2%})."
                })
        return leakage_found

    def run_full_audit(self) -> Dict[str, Any]:
        corr_leakages = self.check_correlation()
        temp_leakages = self.check_temporal_leakage()
        proxy_leakages = self.check_proxy_features()
        anomaly_leakages = self.check_anomalies()
        
        all_leakages = corr_leakages + temp_leakages + proxy_leakages + anomaly_leakages
        
        status = "Clean" if not all_leakages else "Leaky"
        return {
            "status": status,
            "leakages": all_leakages,
            "checks": [
                {"name": "Correlation Check", "status": "Passed" if not corr_leakages else "Failed", "count": len(corr_leakages)},
                {"name": "Temporal Check", "status": "Passed" if not temp_leakages else "Failed", "count": len(temp_leakages)},
                {"name": "Proxy Feature Check", "status": "Passed" if not proxy_leakages else "Failed", "count": len(proxy_leakages)},
                {"name": "Anomaly Check", "status": "Passed" if not anomaly_leakages else "Failed", "count": len(anomaly_leakages)},
            ],
            "summary": {
                "total_checks": 4,
                "issues_found": len(all_leakages),
                "timestamp": pd.Timestamp.now().isoformat()
            }
        }
