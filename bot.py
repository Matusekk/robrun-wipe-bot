import os
import re
import requests
from datetime import datetime, timezone

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
MESSAGE_ID = os.environ.get("DISCORD_MESSAGE_ID", "").strip()

SERVER_ID = "EU 5504"
QUERY_CODE = "5504"
METAFORGE_URL = f"https://metaforge.app/rob-run/servers?region=eu&q={QUERY_CODE}"


def fetch_metaforge_info():
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; Matusekk0-RobRunTracker/1.0)",
        "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    }
    try:
        r = requests.get(METAFORGE_URL, headers=headers, timeout=15)
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}"

        text = r.text
        lifetime_match = re.search(r"\b\d+d\s*\d+h\b", text)
        pop_match = re.search(r"\b(Low|Medium|High|Full)\b", text)

        info = {}
        if lifetime_match:
            info["lifetime"] = lifetime_match.group(0)
        if pop_match:
            info["population"] = pop_match.group(1)

        return (info if info else None), "OK"
    except Exception as e:
        return None, str(e)


def build_payload():
    now_unix = int(datetime.now(timezone.utc).timestamp())
    info, status = fetch_metaforge_info()

    if info:
        lifetime_txt = info.get("lifetime", "brak w podglądzie")
        pop_txt = info.get("population", "brak w podglądzie")
        extra_lines = (
            f"**Lifetime (z podglądu):** `{lifetime_txt}`\n"
            f"**Populacja:** `{pop_txt}`\n"
        )
    else:
        extra_lines = (
            f"**Lifetime:** *sprawdź na live trackerze* (źródło: `{status}`)\n"
        )

    embed = {
        "title": f"Status serwera {SERVER_ID} — Silver Plains",
        "description": (
            f"{extra_lines}"
            f"**Ostatnie sprawdzenie:** <t:{now_unix}:R> (<t:{now_unix}:T>)\n"
            f"**Live lista serwerów:** [Otwórz MetaForge]({METAFORGE_URL})\n\n"
            f"*Auto-aktualizacja co 10 min (edycja jednej wiadomości).*"
        ),
        "color": 0xF59E0B,
        "footer": {"text": "ROB RUN • Auto Wipe Tracker"},
    }
    return {"embeds": [embed]}


def send_or_update():
    payload = build_payload()

    if MESSAGE_ID:
        edit_url = f"{WEBHOOK_URL.rstrip('/')}/messages/{MESSAGE_ID}"
        r = requests.patch(edit_url, json=payload, timeout=15)
        print("PATCH status:", r.status_code)
        if r.status_code in (200, 204):
            return
        print("PATCH response:", r.text[:300])

    r = requests.post(WEBHOOK_URL, json=payload, timeout=15)
    print("POST status:", r.status_code)
    if r.status_code in (200, 204):
        try:
            data = r.json()
            print("Nowe MESSAGE_ID (wrzuć w secret DISCORD_MESSAGE_ID):", data.get("id"))
        except Exception:
            pass


if __name__ == "__main__":
    send_or_update()
