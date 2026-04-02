import requests
import json

try:
    login_res = requests.post(
        'http://127.0.0.1:8000/api/auth/login', 
        data={'username': 'admin@swaplens.io', 'password': 'Admin@123'}
    )
    token = login_res.json()['access_token']

    query_res = requests.post(
        'http://127.0.0.1:8000/api/swap/query', 
        json={'base_token': 'ETH', 'quote_token': 'USDC', 'amount': 1, 'max_hops': 3}, 
        headers={'Authorization': f'Bearer {token}'}
    )
    print(json.dumps(query_res.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
