import os
import requests
from datetime import datetime, timezone

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
SERVER_ID = "EU 5504"
METAFORGE_URL = "https://metaforge.app/rob-run/servers?region=eu&q=5504"

def send_or_update():
    now_unix = int(datetime.now(timezone.utc).timestamp())
    
    # Tutaj na start wrzucamy prosty szablon statusu z żywym licznikiem Discorda.
    # Jeśli MetaForge udostępnia Ci bezpośredni endpoint API JSON, podepniemy go tutaj.
    embed = {
        "title": f" Status serwera {SERVER_ID} — Silver Plains",
        "description": (
            f"**Ostatnie sprawdzenie:** <t:{now_unix}:R> (<t:{now_unix}:T>)\n"
            f"**Link do live tracker'a:** [Zobacz na MetaForge]({METAFORGE_URL})\n\n"
            f" *Bot aktualizuje się automatycznie co 10 minut.*"
        ),
        "color": 0xF59E0B,
        "footer": {"text": "ROB RUN • Auto Wipe Tracker"}
    }

    payload = {"embeds": [embed]}
    r = requests.post(WEBHOOK_URL, json=payload, timeout=15)
    print("Status wysłania:", r.status_code)

if __name__ == "__main__":
    send_or_update()
