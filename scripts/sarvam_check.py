"""One Sarvam API call to confirm the key works. Run: python scripts/sarvam_check.py
Reads SARVAM_API_KEY from the environment or the project's .env (never commit .env)."""
import os
from pathlib import Path

from sarvamai import SarvamAI

env = Path(__file__).resolve().parent.parent / ".env"
if "SARVAM_API_KEY" not in os.environ and env.exists():
    for line in env.read_text().splitlines():
        if line.startswith("SARVAM_API_KEY="):
            os.environ["SARVAM_API_KEY"] = line.split("=", 1)[1].strip()

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])
response = client.chat.completions_v2(
    model="sarvam-105b",
    messages=[{"role": "user", "content": "నమస్కారం! ఒక్క వాక్యంలో మీ గురించి చెప్పండి."}],
    max_tokens=200,
)
print(response.choices[0].message.content)
