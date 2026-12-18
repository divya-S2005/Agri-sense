import os
import joblib
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense
from sklearn.preprocessing import MinMaxScaler

def train_arima(ts_series, order=(5,1,0), save_path=None):
    model = ARIMA(ts_series, order=order)
    res = model.fit()
    if save_path:
        joblib.dump(res, save_path)
    return res

def arima_forecast(arima_res, steps=30):
    pred = arima_res.get_forecast(steps=steps)
    df = pred.summary_frame()
    return df

def train_lstm(series, lookback=30, epochs=10, save_path=None):
    scaler = MinMaxScaler()
    arr = scaler.fit_transform(series.values.reshape(-1,1))
    X, y = [], []
    for i in range(lookback, len(arr)):
        X.append(arr[i-lookback:i,0])
        y.append(arr[i,0])
    X, y = np.array(X), np.array(y)
    X = X.reshape((X.shape[0], X.shape[1], 1))
    model = Sequential([
        LSTM(32, input_shape=(X.shape[1], 1)),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')
    model.fit(X, y, epochs=epochs, validation_split=0.1, verbose=2)
    if save_path:
        model.save(save_path)
        joblib.dump(scaler, save_path + ".scaler")
    return model

def lstm_forecast(model_path, scaler_path, series, lookback=30, steps=30):
    model = load_model(model_path)
    scaler = joblib.load(scaler_path)
    arr = scaler.transform(series.values.reshape(-1,1))
    last_seq = arr[-lookback:].reshape(1, lookback, 1)
    preds = []
    for _ in range(steps):
        p = model.predict(last_seq)[0,0]
        preds.append(p)
        last_seq = np.concatenate([last_seq[:,1:,:], p.reshape(1,1,1)], axis=1)
    preds = scaler.inverse_transform(np.array(preds).reshape(-1,1)).flatten()
    return preds
