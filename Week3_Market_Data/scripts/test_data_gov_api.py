import os
import requests

url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

params = {
    "api-key": os.environ["DATA_GOV_API_KEY"],
    "format": "json",
    "limit": 1,
    "offset": 0
}

try:
    response = requests.get(url, params=params, timeout=90)
    print("HTTP Status:", response.status_code)
    response.raise_for_status()

    data = response.json()
    print("Dataset:", data.get("title"))
    print("Total records:", data.get("total"))
    print("Returned records:", data.get("count"))
    print("Sample:", data.get("records", []))

except requests.exceptions.Timeout:
    print("The data.gov.in server did not respond within 90 seconds.")
except requests.exceptions.RequestException as e:
    print("Request error:", e)
