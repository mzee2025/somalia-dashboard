"""
Configuration file for Somalia Dashboard
Store your ONA API credentials and settings here
"""

# ONA API Configuration
ONA_API_TOKEN = "your_ona_api_token_here"  # Replace with your actual token
ONA_BASE_URL = "https://api.ona.io/api/v1"
FORM_ID = "your_form_id_here"  # Replace with your form ID

# Data Quality Thresholds
MIN_DURATION_MINUTES = 50
MAX_DURATION_MINUTES = 120
COMPLETENESS_THRESHOLD = 0.95  # 95% completion rate

# Districts to monitor
DISTRICTS = [
    "Mogadishu",
    "Baidoa",
    "Kismayo",
    "Garowe",
    "Hargeisa",
    "Bossaso",
    "Galkayo",
    "Beledweyne"
]

# Required fields for completeness check
REQUIRED_FIELDS = [
    "district",
    "enumerator_name",
    "start_time",
    "end_time",
    "respondent_consent"
]

# Output settings
OUTPUT_DIR = "reports"
DASHBOARD_TITLE = "Somalia Data Collection Quality Dashboard"
