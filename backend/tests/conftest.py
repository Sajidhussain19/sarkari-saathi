import os
import tempfile

# Isolated database for every test run; no cloud keys, so everything uses the rule path.
os.environ["SEED_DEMO"] = "0"
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="saathi-test-")
for k in ("SARVAM_API_KEY", "OPENAI_API_KEY", "ADMIN_TOKEN", "OPERATOR_TOKEN", "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN"):
    os.environ.pop(k, None)
