import os
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv


CHANNEL_ID = "GFEDXNR2T"
URL = "http://vending.psiugt.com/"
TARGET = "down"

def check_internet():
    try:
        response = requests.get(URL,timeout = 10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text,"html.parser")
        text = soup.get_text(separator= " ", strip=True)


        if TARGET.lower() in text.lower():
            return True
    except requests.RequestException as e:
        print("error checking site")
    return False

def monitor(client):
    outage_detected = False
    while True:
        report = check_internet()
        if report and not outage_detected:
            client.chat_postMessage(channel = CHANNEL_ID, text="internet's out")
            outage_detected = True
        elif not report and outage_detected:
            client.chat_postMessage(channel = CHANNEL_ID, text="internet is back")
            outage_detected = False
        time.sleep(60)