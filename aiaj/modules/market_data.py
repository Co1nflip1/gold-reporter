import yfinance as yf
import pandas as pd


def get_gold_data(period="2y", interval="1d"):
    gold = yf.download("GC=F", period=period, interval=interval, auto_adjust=False)

    if gold.empty:
        raise ValueError("Nie udało się pobrać danych złota.")

    if isinstance(gold.columns, pd.MultiIndex):
        gold.columns = gold.columns.get_level_values(0)

    return gold


def get_dxy_data(period="2y", interval="1d"):
    dxy = yf.download("DX-Y.NYB", period=period, interval=interval, auto_adjust=False)

    if dxy.empty:
        raise ValueError("Nie udało się pobrać danych DXY.")

    if isinstance(dxy.columns, pd.MultiIndex):
        dxy.columns = dxy.columns.get_level_values(0)

    return dxy