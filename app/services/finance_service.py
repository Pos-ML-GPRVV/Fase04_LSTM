from typing import List
from datetime import datetime

import yfinance as yf
import pandas as pd
from sqlalchemy.orm import Session

from .. import models, schemas


def fetch_prices_from_yfinance(
    symbol: str, start_date: datetime, end_date: datetime, interval: str = "1d"
) -> pd.DataFrame:
    """
    Baixa dados do Yahoo Finance usando yfinance e devolve um DataFrame.

    Cada linha do DF representa um dia (ou intervalo) com:
    [Date, Open, High, Low, Close, Adj Close, Volume]
    """
    df = yf.download(
        tickers=symbol,
        start=start_date,
        end=end_date,
        interval=interval,
        auto_adjust=False,
        progress=False,
    )

    # garante que temos uma coluna 'Date' para facilitar
    df = df.reset_index()

    # renomeia colunas pro padrão que definimos no modelo
    df = df.rename(
        columns={
            "Date": "date",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Adj Close": "adj_close",
            "Volume": "volume",
        }
    )

    return df


def save_prices_to_db(
    db: Session, symbol: str, df: pd.DataFrame
) -> List[models.Price]:
    """
    Recebe um DataFrame com preços e grava cada linha na tabela prices.
    """
    records = []

    for _, row in df.iterrows():
        price = models.Price(
            symbol=symbol,
            date=row["date"],
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            adj_close=float(row["adj_close"]),
            volume=float(row["volume"]),
        )
        db.add(price)
        records.append(price)

    db.commit()

    # recarrega os objetos já com IDs preenchidos
    for r in records:
        db.refresh(r)

    return records
