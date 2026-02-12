import os

# =========================================================
# CONFIGURATION
# =========================================================

# General
MOCK_MODE = False  # Set to False only if you have verified Twilio credentials

# File Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TELEMETRY_FILE = os.path.join(BASE_DIR, "telemetry.csv")
SERVICE_CALENDAR_FILE = os.path.join(BASE_DIR, "AutoSense_ServiceCalendar.csv")
MODEL_FILE = os.path.join(BASE_DIR, "engine_model.pkl")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
VEHICLE_DB_FILE = os.path.join(DASHBOARD_DIR, "vehicle_details_v2.csv")
SCHEDULER_DATA_JS = os.path.join(DASHBOARD_DIR, "scheduler_data.js")

# Twilio Credentials (Replace with actual values if MOCK_MODE is False)
TWILIO_ACCOUNT_SID = "AC765b49aef534928131765713fb588309"
TWILIO_AUTH_TOKEN = "990b4399fc6233b064eb2b175d9b944a"
TWILIO_PHONE_NUMBER = "+12609940115"
TWILIO_CALLER_ID = TWILIO_PHONE_NUMBER
