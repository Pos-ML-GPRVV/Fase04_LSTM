from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .database import Base, engine, get_db
from . import models, schemas
from .services.finance_service import fetch_prices_from_yfinance, save_prices_to_db

# cria as tabelas no banco (se ainda não existirem)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock Collector API", version="0.1.0")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "API de coleta de dados de ações"}


@app.post("/collect", response_model=List[schemas.PriceResponse])
def collect_prices(
    request: schemas.CollectRequest,
    db: Session = Depends(get_db),
):
    """
    Endpoint que:
    - recebe symbol, data inicial, data final, intervalo
    - baixa os dados no yfinance
    - grava no banco
    - retorna as linhas gravadas
    """
    df = fetch_prices_from_yfinance(
        symbol=request.symbol,
        start_date=request.start_date,
        end_date=request.end_date,
        interval=request.interval,
    )

    if df.empty:
        raise HTTPException(status_code=404, detail="Nenhum dado retornado pelo yfinance")

    records = save_prices_to_db(db, request.symbol, df)

    return records


@app.get("/prices/{symbol}", response_model=List[schemas.PriceResponse])
def get_prices(
    symbol: str,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Retorna os últimos 'limit' registros de um símbolo no banco.
    """
    query = (
        db.query(models.Price)
        .filter(models.Price.symbol == symbol)
        .order_by(models.Price.date.desc())
        .limit(limit)
    )

    return list(query)
