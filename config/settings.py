"""
Konfigurasi Global Sistem EVENTFIND
Vertical Search Engine Agenda Event Kebudayaan dan Seni Hiburan
Kelompok 10 - Penelusuran Informasi
"""

from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
INDEX_DIR = DATA_DIR / "processed" / "index"

# Database Configuration
DB_PATH = DATA_DIR / "database.db"

# Web Crawler Configuration
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36 (EVENTFIND Search Engine Bot - Edu Project)"
)
REQUEST_TIMEOUT = 15
REQUEST_DELAY = 1.5  # Detik jeda antar request agar mematuhi etika crawling
MAX_DOCUMENTS_TARGET = 300

# Retrieval & Search Configuration
MAX_SEARCH_RESULTS = 10
SIMILARITY_THRESHOLD = 0.0001

# Pastikan folder esensial otomatis dibuat jika belum ada
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, INDEX_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
