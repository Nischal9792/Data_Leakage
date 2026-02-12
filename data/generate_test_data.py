import pandas as pd
import numpy as np

def generate_leaky_data():
    print("Generating Leaky Dataset...")
    n_samples = 1000
    
    # Normal features
    age = np.random.randint(18, 80, n_samples)
    income = np.random.randint(20000, 150000, n_samples)
    
    # Target: Credit Approved (0 or 1)
    target = np.random.randint(0, 2, n_samples)
    
    # Planted Leakage 1: High Correlation (Direct copy of target with tiny noise)
    leaky_score = target + np.random.normal(0, 0.01, n_samples)
    
    # Planted Leakage 2: Temporal (A feature that 'knows' the final result)
    # e.g. "Account_Closed_By_System" happens AFTER approval/denial
    after_event_feature = target * 1.5 
    
    df = pd.DataFrame({
        'age': age,
        'income': income,
        'leaky_score': leaky_score,
        'final_action_status': after_event_feature, # Temporal leakage
        'target': target
    })
    
    df.to_csv("leaky_finance_data.csv", index=False)
    print("Dataset 'leaky_finance_data.csv' created.")

if __name__ == "__main__":
    generate_leaky_data()
