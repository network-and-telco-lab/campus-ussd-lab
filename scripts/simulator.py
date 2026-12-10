import os
import uuid
import requests

url = os.getenv("USSD_URL", "http://127.0.0.1:8000/ussd")
phone = os.getenv("SIM_PHONE", "+237690000001")
sid = "local-" + uuid.uuid4().hex[:10]
text = ""
print("Simulateur LOCAL (pas le simulateur officiel Africa's Talking)")
while True:
    response = requests.post(url, data={"sessionId": sid, "serviceCode": "*000#", "phoneNumber": phone, "text": text}, timeout=5)
    print("\n" + response.text)
    if response.text.startswith("END"):
        break
    choice = input("> ").strip()
    text = choice if not text else text + "*" + choice

