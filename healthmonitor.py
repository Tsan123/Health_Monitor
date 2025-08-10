import requests
import json
from datetime import datetime

# Disable warnings for unverified HTTPS requests (for ThingsBoard demo)
requests.packages.urllib3.disable_warnings()

def login():
    print("Logging in to ThingsBoard...")
    url = "https://demo.thingsboard.io/api/auth/login"
    headers = {"Content-Type": "application/json"}
    data = {
        "username": "sd2602959@gmail.com",  # Replace with your ThingsBoard account email
        "password": "qwerty@1234"            # Replace with your password
    }

    response = requests.post(url, headers=headers, data=json.dumps(data), verify=False)
    if response.status_code == 200:
        token = response.json()["token"]
        print("Login successful!")
        return token
    else:
        print("Login failed: {response.status_code} - {response.text}")
        return None

def get_device_id(token):
    print("Getting device ID...")
    url = "https://demo.thingsboard.io/api/tenant/devices?pageSize=10&page=0"
    headers = {
        "X-Authorization": f"Bearer {token}"
    }
    response = requests.get(url, headers=headers, verify=False)
    if response.status_code == 200:
        devices = response.json()["data"]
        if devices:
            device = devices[0]  # Taking the first device
            print(f"Found Device: {device['name']}")
            return device["id"]["id"]
        else:
            print("No devices found.")
            return None
    else:
        print("Failed to get devices: {response.status_code} - {response.text}")
        return None

def get_device_token(token, device_id):
    print("Getting device token...")
    url = f"https://demo.thingsboard.io/api/device/{device_id}/credentials"
    headers = {
        "X-Authorization": f"Bearer {token}"
    }
    response = requests.get(url, headers=headers, verify=False)
    if response.status_code == 200:
        credentials = response.json()
        device_token = credentials["credentialsId"]
        print(f"Device Token: {device_token}")
        return device_token
    else:
        print(" Failed to get device token: {response.status_code} - {response.text}")
        return None

def push_patient_data(device_token, patient_data):
    print("\n Pushing data to cloud...")
    url = f"https://demo.thingsboard.io/api/v1/{device_token}/telemetry"
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "patient_name": patient_data["name"],
        "heart_rate": patient_data["heart_rate"],
        "blood_pressure": patient_data["blood_pressure"],
        "lipid_profile": patient_data["lipid_profile"],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    response = requests.post(url, headers=headers, data=json.dumps(payload), verify=False)
    if response.status_code in [200, 204]:
        print("Data pushed to cloud successfully!")
        print("--- Patient Data Sent ---")
        for key, value in payload.items():
            print(f"{key}: {value}")
        print("--------------------------")
    else:
        print("Failed to push data: {response.status_code} - {response.text}")

def get_latest_telemetry(token, device_id):
    print(" Getting latest telemetry data...")
    url = f"https://demo.thingsboard.io/api/plugins/telemetry/DEVICE/{device_id}/values/timeseries"
    headers = {
        "X-Authorization": f"Bearer {token}"
    }
    response = requests.get(url, headers=headers, verify=False)
    if response.status_code == 200:
        data = response.json()
        print("\n--- Latest Telemetry Data ---")
        for key, entries in data.items():
            latest = entries[-1]
            print(f"{key}: {latest['value']} (at {datetime.fromtimestamp(latest['ts']/1000)})")
        print("------------------------------")
    else:
        print(" Failed to fetch telemetry: {response.status_code} - {response.text}")

def main():
    token = login()
    if not token:
        return

    device_id = get_device_id(token)
    if not device_id:
        return

    device_token = get_device_token(token, device_id)
    if not device_token:
        return

    print("\n--- Enter Patient Health Data ---")
    patient_data = {
        "name": input("Enter patient name: "),
        "heart_rate": input("Enter heart rate (bpm): "),
        "blood_pressure": input("Enter blood pressure (e.g., 120/80): "),
        "lipid_profile": input("Enter lipid profile result: ")
    }

    push_patient_data(device_token, patient_data)

    choice = input("\n Do you want to fetch the patient details from the cloud? (yes/no): ").strip().lower()
    if choice == "yes":
        get_latest_telemetry(token, device_id)
    else:
        print(" Exiting without fetching telemetry.")

if __name__ == "__main__":
    main()
    input("\nPress Enter to exit...")
