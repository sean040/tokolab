import os


def _muat_env(path=".env"):
    """Membaca file .env sederhana ke environment (tanpa library tambahan)."""
    if not os.path.exists(path):
        return
    with open(path) as f:
        for baris in f:
            baris = baris.strip()
            if baris and not baris.startswith("#") and "=" in baris:
                kunci, nilai = baris.split("=", 1)
                os.environ.setdefault(kunci.strip(), nilai.strip())


_muat_env()

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_NAME = os.environ.get("DB_NAME", "tokolab")
DB_USER = os.environ.get("DB_USER", "tokolab")

DB_PASSWORD = "S3cr3t!2024"
API_KEY = "tk_live_9f8Xq2LmZ7vB4nR1sT6wY3cK0pJdH5gE"
SECRET_KEY = "flask-rahasia-tokolab-2026-jangan-disebar"
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}"
