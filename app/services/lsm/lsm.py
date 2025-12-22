import numpy as np
import joblib
import os
import datetime
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dropout, Dense
from sklearn.metrics import mean_absolute_error, mean_squared_error
import yfinance as yf

class LSM:
    def __init__(self, tickers, prediction_days: int):
        self.tickers = tickers
        self.prediction_days = prediction_days
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.model_path = f"app/services/lsm/model/{self.tickers}_lstm.keras"
        self.scaler_path = f"app/services/lsm/scaler/{self.tickers}_scaler.pkl"

    def __train_model(self):
        print(f"--- Iniciando Treinamento para {self.tickers} ---")
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=730)
        data = yf.download(self.tickers, start=start_date, end=end_date)
        
        if data.empty:
            raise ValueError(f"Não foi possível baixar dados do {self.tickers} no Yahoo Finance.")

        prices = data['Close'].values.reshape(-1, 1)
        scaled_data = self.scaler.fit_transform(prices)

        x, y = [], []
        for i in range(self.prediction_days, len(scaled_data)):
            x.append(scaled_data[i-self.prediction_days:i, 0])
            y.append(scaled_data[i, 0])

        x, y = np.array(x), np.array(y)
        x = np.reshape(x, (x.shape[0], x.shape[1], 1))

        split = int(len(x) * 0.8)
        x_train, x_test = x[:split], x[split:]
        y_train, y_test = y[:split], y[split:]

        model = Sequential([
            LSTM(units=50, return_sequences=True, input_shape=(x_train.shape[1], 1)),
            Dropout(0.2),
            LSTM(units=50, return_sequences=False),
            Dropout(0.2),
            Dense(units=1)
        ])

        model.compile(optimizer='adam', loss='mean_squared_error')
        
        model.fit(x_train, y_train, epochs=25, batch_size=32, verbose=1)

        self._evaluate_performance(model, x_test, y_test)

        model.save(self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        print("--- Treino concluído e arquivos salvos ---")
        return model, self.scaler

    def predict_tomorrow(self):
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            print(f"Carregando modelo existente para {self.tickers}...")
            model = load_model(self.model_path)
            scaler = joblib.load(self.scaler_path)
        else:
            print("Modelo não encontrado...")
            model, scaler = self.__train_model()

        recent_data = yf.download(self.tickers, period=f'{self.prediction_days}d')
        precos_recentes = recent_data['Close'].values[-self.prediction_days:].reshape(-1, 1)
        
        input_scaled = scaler.transform(precos_recentes)
        input_reshaped = np.reshape(input_scaled, (1, input_scaled.shape[0], 1))

        pred_scaled = model.predict(input_reshaped, verbose=0)
        pred_final = scaler.inverse_transform(pred_scaled)

        return pred_final[0][0]
    
    def predict_future_sequence(self, days_to_forecast: int):
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            model = load_model(self.model_path)
            scaler = joblib.load(self.scaler_path)
        else:
            model, scaler = self.__train_model()
            
        recent_data = yf.download(self.tickers, period='100d')
        current_price = recent_data['Close'].values[-self.prediction_days:].reshape(-1, 1)
        
        input_sequence = scaler.transform(current_price)
        
        final_previsions = []

        for _ in range(days_to_forecast):
            current_batch = np.reshape(input_sequence, (1, self.prediction_days, 1))
            
            pred_scaled = model.predict(current_batch, verbose=0)
            
            final_previsions.append(pred_scaled[0])
            
            input_sequence = np.append(input_sequence[1:], pred_scaled, axis=0)

        final_previsions = scaler.inverse_transform(final_previsions)
        
        return final_previsions.flatten().tolist()
    
    def _evaluate_performance(self, model, x_test, y_test_scaled):
        predictions_scaled = model.predict(x_test, verbose=0)

        y_real = self.scaler.inverse_transform(y_test_scaled.reshape(-1, 1))
        y_pred = self.scaler.inverse_transform(predictions_scaled)

        mae = mean_absolute_error(y_real, y_pred)
        rmse = np.sqrt(mean_squared_error(y_real, y_pred))
        mape = np.mean(np.abs((y_real - y_pred) / y_real)) * 100

        real_diff = np.diff(y_real.flatten())
        pred_diff = np.diff(y_pred.flatten())
        directional_acc = np.mean((real_diff > 0) == (pred_diff > 0)) * 100

        print(f"\n--- Relatório de Performance: {self.tickers} ---")
        print(f"Erro Médio (MAE): R$ {mae:.2f}")
        print(f"Erro Quadrático (RMSE): R$ {rmse:.2f}")
        print(f"Erro Percentual (MAPE): {mape:.2f}%")
        print(f"Acerto de Direção: {directional_acc:.2f}%")
        print("-------------------------------------------\n")
        
        return {"mae": mae, "rmse": rmse, "mape": mape, "da": directional_acc}