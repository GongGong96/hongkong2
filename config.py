import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = "randomness-analisis-hk-sgp-sdy-2026"
DATABASE_PATH = os.path.join(BASE_DIR, "data.db")

# Konfigurasi kategori
CATEGORIES = ["HK", "HK_LOTTO", "SGP", "SDY_LOTTO"]

# Format nomor: 4D (0000-9999), 10000 kemungkinan
NUMBER_RANGE = 10000   # untuk Chi-square Ei
NUMBER_FORMAT = "4D"

# Weighted frequency: decay factor (lebih baru = lebih berbobot)
DECAY_FACTOR = 0.9

# Google Sheets Data URL (Published as CSV)
GSHEETS_URL = "https://docs.google.com/spreadsheets/d/1Cm25q8SKvFnYK7H77fonyIxuMs4-C4M7y3YoPzZVaJ0/export?format=csv"
