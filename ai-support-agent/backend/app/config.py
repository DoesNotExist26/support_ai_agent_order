import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DOCS_DIR = DATA_DIR / "docs"
ORDERS_CSV = DATA_DIR / "orders.csv"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

STAFF_USERNAME = os.getenv("STAFF_USERNAME", "lena")
STAFF_PASSWORD = os.getenv("STAFF_PASSWORD", "")

# PostgreSQL URL supported by common Vercel/Neon integrations.
DATABASE_URL = next(
    (
        os.getenv(name)
        for name in (
            "DATABASE_URL",
            "POSTGRES_URL",
            "POSTGRES_PRISMA_URL",
            "POSTGRES_URL_NON_POOLING",
            "NEON_DATABASE_URL",
            "NEON_POSTGRES_URL",
        )
        if os.getenv(name)
    ),
    None,
)

TODAY = "2026-12-01"

# CORS / frontend
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
