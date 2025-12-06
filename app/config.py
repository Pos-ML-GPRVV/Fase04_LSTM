from pathlib import Path

# pasta base do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# banco SQLite dentro da pasta data
DATABASE_URL = f"sqlite:///{BASE_DIR / 'data' / 'prices.db'}"
