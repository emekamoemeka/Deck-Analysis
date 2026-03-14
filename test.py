import requests

API_KEY = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlcmNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6ImMzYjE2ODAzLTU2OTAtNGQ2Mi04MjcyLWI5NzA4ZTExM2Y1OSIsImlhdCI6MTc3Mjc3MjI4Mywic3ViIjoiZGV2ZWxvcGVyLzc2NzQ1N2Y3LTRjOTctYjkyNi1jMzA0LWI0YThlYTZkMGNmNSIsInNjb3BlcyI6WyJyb3lhbGUiXSwibGltaXRzIjpbeyJ0aWVyIjoiZGV2ZWxvcGVyL3NpbHZlciIsInR5cGUiOiJ0aHJvdHRsaW5nIn0seyJjaWRycyI6WyI0NS43OS4yMTguNzkiLCI5OC4xNzIuNy4xMTUiXSwidHlwZSI6ImNsaWVudCJ9XX0.eQVj6mXkNVM7t3aR2XVXMbmNyWQKCNm7JrmKZOrK7e25esnyB-ISbdySpDaEJGs_qw1xQN1pLh1Dnr4I3WvztA"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

url = "https://api.clashroyale.com/v1/locations"

response = requests.get(url, headers=headers)

print("status:", response.status_code)

data = response.json()

for loc in data["items"]:
    print(loc["id"], "-", loc["name"])