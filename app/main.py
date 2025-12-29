from fastapi import FastAPI, HTTPException
# Importação absoluta partindo da raiz 'app'
from app.services.lsm.lsm import LSM
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="LSTM Stock Predictor API", version="0.1.0")

# Instrumentar a aplicação para expor métricas Prometheus
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)

@app.get("/")
def read_root():
    return {"message": "API de Previsão LSTM está online"}

@app.get("/predict-tomorrow/{ticker}")
def get_prediction(ticker: str):
    try:
        predictor = LSM(tickers=ticker, prediction_days=60)
        
        prediction = predictor.predict_tomorrow()
        
        return {
            "ticker": ticker,
            "prediction_next_close": str(prediction),
            "currency": "BRL",
            "info": "Valor calculado usando rede neural LSTM"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar {ticker}: {str(e)}")
    
@app.get("/predict-future-sequence/{ticker}/{days_to_forecast}")
def get_prediction(ticker: str, days_to_forecast: int):
    try:
        predictor = LSM(tickers=ticker, prediction_days=60)
        
        prediction = predictor.predict_future_sequence(days_to_forecast)
        
        return {
            "ticker": ticker,
            "prediction_next_close": str(prediction),
            "currency": "BRL",
            "info": "Valor calculado usando rede neural LSTM"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar {ticker}: {str(e)}")