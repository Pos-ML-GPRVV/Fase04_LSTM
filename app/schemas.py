from pydantic import BaseModel, ConfigDict
from datetime import datetime, date

class PriceBase(BaseModel):
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    adj_close: float
    volume: float


class PriceCreate(PriceBase):
    pass


class PriceResponse(PriceBase):
    id: int

    # Pydantic v2 – substitui orm_mode=True
    model_config = ConfigDict(from_attributes=True)


class CollectRequest(BaseModel):
    symbol: str          # ex: "DIS"
    start_date: date
    end_date: date
    interval: str = "1d"
