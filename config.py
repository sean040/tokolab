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

DB_PASSWORD = os.environ["DB_PASSWORD"]
API_KEY = os.environ.get("API_KEY", "")
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}"
