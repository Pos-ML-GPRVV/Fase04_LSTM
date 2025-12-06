from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import DATABASE_URL

# cria o engine (conexão com o banco)
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}  # necessário pro SQLite
)

# fábrica de sessões: cada requisição da API usa uma sessão
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# classe base para os modelos (tabelas)
Base = declarative_base()


# dependência do FastAPI para abrir/fechar sessão a cada request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
