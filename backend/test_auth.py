"""Quick test script to verify authentication"""
import requests

# Test the token endpoint
url = "http://localhost:8000/token"
data = {
    "username": "admin",
    "password": "admin123"
}

try:
    response = requests.post(url, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        print("\n Authentication WORKS!")
        print(f"Token: {response.json()['access_token'][:50]}...")
    else:
        print("\n Authentication FAILED")
        print(f"Error: {response.json()}")
except Exception as e:
    print(f" Error: {e}")
