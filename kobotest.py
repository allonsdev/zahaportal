# kobotest.py

import requests

API_TOKEN = "Token eab679c75db2c09d51531690d822360a45f5358e"
ASSET_UID = "asNYaaSuoN6VmydHX86YJ7"
KOBO_DATA_URL = f"https://kf.kobotoolbox.org/api/v2/assets/{ASSET_UID}/data.json"

headers = {
    "Authorization": API_TOKEN
}

def print_kobo_data():
    print("🔄 Fetching data from KoboToolbox...")

    response = requests.get(KOBO_DATA_URL, headers=headers)

    if response.status_code == 200:
        results = response.json().get("results", [])
        print(f"\n✅ {len(results)} submissions found.\n")

        # Get the full set of field names from all entries
        all_fields = set()
        for entry in results:
            all_fields.update(entry.keys())

        sorted_fields = sorted(all_fields)

        for idx, entry in enumerate(results, start=1):
            print(f"--- Submission {idx} ---")
            for field in sorted_fields:
                value = entry.get(field, "")  # Print empty if not present
                print(f"{field}: {value}")
            print("---------------------------\n")

    else:
        print(f"❌ Failed to fetch data. Status code: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    print_kobo_data()
