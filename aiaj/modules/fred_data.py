import os
import requests
import pandas as pd


# Tutaj wpisujesz swoj prawdziwy klucz FRED API.
# Klucz ma byc tylko w tym jednym miejscu.
FRED_API_KEY = os.getenv("FRED_API_KEY", "92c4d958ddb801f9a979f47b3e44ff2c")


def get_real_yields_data(series_id="DFII10"):
    """
    Pobiera realne rentownosci USA z oficjalnego FRED API.

    DFII10 = 10-letnia realna rentownosc obligacji USA indeksowanych inflacja.
    """

    # Tutaj NIE wpisujesz prawdziwego klucza.
    # To jest tylko kontrola, czy uzytkownik nie zostawil placeholdera.
    if not FRED_API_KEY or FRED_API_KEY == "WKLEJ_TUTAJ_SWOJ_KLUCZ":
        raise ValueError(
            "Brak klucza FRED API. Wklej klucz w modules/fred_data.py "
            "w zmiennej FRED_API_KEY."
        )

    url = "https://api.stlouisfed.org/fred/series/observations"

    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
    }

    response = requests.get(url, params=params, timeout=20)

    if response.status_code != 200:
        raise ValueError(
            f"Blad FRED API. Status: {response.status_code}. Tresc: {response.text}"
        )

    data = response.json()

    if "observations" not in data:
        raise ValueError(f"Niepoprawna odpowiedz FRED API: {data}")

    rows = []

    for item in data["observations"]:
        date = item.get("date")
        value = item.get("value")

        # FRED czasem zwraca "." gdy dla danej daty nie ma wartosci.
        if value == ".":
            continue

        rows.append({
            "Date": date,
            "Real_Yield": float(value)
        })

    df = pd.DataFrame(rows)

    if df.empty:
        raise ValueError(f"Brak danych dla serii FRED: {series_id}")

    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date")
    df = df.sort_index()

    return df