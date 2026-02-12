import requests
import pandas as pd
import os

# 1. Clean data (remove leaky columns)
print("Creating clean dataset for testing...")
df = pd.read_csv("d:/Data_Leakage/data/leaky_finance_data.csv")
clean_df = df.drop(columns=['leaky_score', 'final_action_status'])
clean_df.to_csv("d:/Data_Leakage/data/clean_finance_data.csv", index=False)

API_URL = "http://localhost:8000/audit/upload"

def test_upload(filename, target="target"):
    print(f"\n--- Testing Upload: {filename} ---")
    files = {'file': open(f"d:/Data_Leakage/data/{filename}", 'rb')}
    data = {'target': target}
    response = requests.post(API_URL, files=files, data=data)
    print("Status Code:", response.status_code)
    print("Response:", response.json().get("message"))
    print("Audit Status:", response.json().get("status"))
    if response.json().get("results"):
        print("Issues Found:", len(response.json()["results"].get("leakages", [])))

if __name__ == "__main__":
    # Test 1: Leaky Data
    test_upload("leaky_finance_data.csv")
    
    # Test 2: Clean Data
    test_upload("clean_finance_data.csv")
