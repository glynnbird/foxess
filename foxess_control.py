#!/usr/bin/env python3
"""
FoxESS Work Mode Control Script

See README.md for full documentation, setup instructions, and usage.
"""

import hashlib
import time
import requests
import sys
import json

# Configuration - Replace with your actual values
API_KEY = "xxxx"  # Get from FoxESS personal center -> API Management
INVERTER_SN = "yyyy"  # Your inverter's serial number

# API Configuration
DOMAIN = "https://www.foxesscloud.com"
LANG = "en"

def md5c(text="", _type="lower"):
    res = hashlib.md5(text.encode(encoding="UTF-8")).hexdigest()
    if _type.__eq__("lower"):
        return res
    else:
        return res.upper()

def get_signature(path: str, token: str) -> tuple[str, str]:
    """Generate API signature for authentication."""
    timestamp = round(time.time() * 1000)
    signature_string = rf"{path}\r\n{token}\r\n{timestamp}"
    signature = md5c(text=signature_string)
    return signature, str(timestamp)


def get_headers(path: str) -> dict:
    """Generate request headers with authentication."""
    signature, timestamp = get_signature(path, API_KEY)
    return {
        "Content-Type": "application/json",
        "token": API_KEY,
        "timestamp": timestamp,
        "signature": signature,
        "lang": LANG
    }

def get_schedule() -> dict:
    """Get the current schedule of the inverter."""
    path = "/op/v3/device/scheduler/get"
    url = DOMAIN + path
    payload = {"deviceSN": INVERTER_SN}
    response = requests.post(url, json=payload, headers=get_headers(path))
    return response.json() 

def force_charge() -> dict:
    """Set the inverter to ForceCharge mode."""
    path = "/op/v2/device/scheduler/enable"
    url = DOMAIN + path
    with open("forcecharge.json", "r") as f:
        payload = json.load(f)
    response = requests.post(url, json=payload, headers=get_headers(path))
    return response.json()

def normal() -> dict:
    """Set the inverter to Normal mode."""
    path = "/op/v2/device/scheduler/enable"
    url = DOMAIN + path
    with open("normal.json", "r") as f:
        payload = json.load(f)
    response = requests.post(url, json=payload, headers=get_headers(path))
    return response.json()


def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print("Usage: foxess_control.py <command>")
        print("Commands: get, selfuse, backup, feedin, peakshaving")
        print("\nExample: python3 foxess_control.py get")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "force_charge":
        result = force_charge()
        print(json.dumps(result, indent=2))
    elif command == "normal":
        result = normal()
        print(json.dumps(result, indent=2))
    elif command == "get_schedule":
        result = get_schedule()
        print(json.dumps(result, indent=2))
    else:
        print("Error: Invalid command")
        print("Valid commands: force_charge, normal, get_schedule")
        sys.exit(1)

if __name__ == "__main__":
    main()
