import os
import urllib.request
import json
import ssl
from datetime import datetime, timedelta, timezone

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = "7327733803"
STATE_FILE = "rotation_index.txt"

ssl_context = ssl._create_unverified_context()

# لامحدود روٹیشن پول — آپ یہاں جتنے چاہیں نئے پیئرز شامل کر سکتے ہیں
UNLIMITED_PAIRS_POOL = [
    "EUR/USD OTC (Wick Rejection Core)",
    "USD/INR OTC (Refined Deep Shadow)",
    "USD/JPY OTC (Deep Shadow Rotation)",
    "GBP/USD OTC (Wick Rejection Core)",
    "AUD/USD OTC (Refined Deep Shadow)",
    "USD/CAD OTC (Deep Shadow Rotation)",
    "EUR/JPY OTC (Wick Rejection Core)",
    "GBP/JPY OTC (Refined Deep Shadow)",
    "AUD/JPY OTC (Deep Shadow Rotation)",
    "EUR/GBP OTC (Wick Rejection Core)",
    "NZD/USD OTC (Refined Deep Shadow)",
    "USD/CHF OTC (Deep Shadow Rotation)",
    "EUR/AUD OTC (Wick Rejection Core)",
    "GBP/AUD OTC (Refined Deep Shadow)",
    "CAD/JPY OTC (Deep Shadow Rotation)"
]

def get_next_unlimited_pair():
    pairs = [p.strip() for p in UNLIMITED_PAIRS_POOL if p.strip()]
    if not pairs:
        return "EUR/USD OTC (Default Pair)"

    current_index = 0
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content.isdigit():
                current_index = int(content) % len(pairs)

    selected_pair = pairs[current_index]

    # اگلے رن کے لیے انڈیکس آگے بڑھائیں (لسٹ کتنی بھی لمبی ہو، خود بخود ایڈجسٹ ہوگا)
    next_index = (current_index + 1) % len(pairs)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(str(next_index))

    return selected_pair

def send_signal():
    selected_pair = get_next_unlimited_pair()

    # UTC +6 time zone set karna (Chart ke mutabiq)
    chart_zone = timezone(timedelta(hours=6))
    now_chart = datetime.now(chart_zone)

    # Agle minute ka signal aur expiry time banana
    next_minute = (now_chart + timedelta(minutes=1)).replace(second=0, microsecond=0)
    signal_time_str = next_minute.strftime("%H:%M:%S")
    expiry_dt = next_minute + timedelta(minutes=1)
    expiry_time_str = expiry_dt.strftime("%H:%M:%S")

    message = (
        f"🚨 *V18.0 DEEP SHADOW SIGNAL ALERT* ⚡\n\n"
        f"• *Core Pair:* `{selected_pair}`\n"
        f"• *Action:* DOWN (Put) 🔴\n"
        f"• *Signal Time:* `{signal_time_str}`\n"
        f"• *Entry / Expiry:* `{signal_time_str} to {expiry_time_str}` (1 Minute Window)\n"
        f"• *Probability:* 88%\n"
        f"• *Instruction:* Check 50% Upper Wick Rejection & Lock Call!\n\n"
        f"👑 *Status:* Sovereign Pool Synchronized & Locked (UTC+6 Unlimited Rotation)"
    )

    send_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }

    try:
        data = json.dumps(payload).encode('utf-8')
        send_req = urllib.request.Request(send_url, data=data, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(send_req, context=ssl_context) as response:
            print(f"✅ Signal bhej diya gaya ({selected_pair}) waqt: {signal_time_str}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    send_signal()


