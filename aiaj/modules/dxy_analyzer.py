def calculate_percent_change(data, days=7):
    if len(data) < days + 1:
        raise ValueError("Za mało danych do obliczenia zmiany procentowej.")

    last_close = float(data["Close"].iloc[-1])
    previous_close = float(data["Close"].iloc[-days - 1])

    change = ((last_close - previous_close) / previous_close) * 100

    return change


def analyze_gold_vs_dxy(gold_data, dxy_data):
    gold_change_7d = calculate_percent_change(gold_data, days=7)
    dxy_change_7d = calculate_percent_change(dxy_data, days=7)

    comments = []

    if gold_change_7d < 0 and dxy_change_7d > 0:
        comments.append("Dolar rośnie, a złoto spada — klasyczny układ presji dolara na złoto.")
        signal = "negatywny dla złota"

    elif gold_change_7d > 0 and dxy_change_7d < 0:
        comments.append("Dolar spada, a złoto rośnie — układ wspierający scenariusz wzrostowy dla złota.")
        signal = "pozytywny dla złota"

    elif gold_change_7d > 0 and dxy_change_7d > 0:
        comments.append("Złoto rośnie mimo rosnącego dolara — może to oznaczać silny popyt na złoto.")
        signal = "mieszany, ale interesujący"

    elif gold_change_7d < 0 and dxy_change_7d < 0:
        comments.append("Złoto spada mimo słabszego dolara — to może wskazywać na słabość popytu na złoto.")
        signal = "ostrzegawczy"

    else:
        comments.append("Brak jednoznacznej relacji między złotem i DXY w ostatnich 7 dniach.")
        signal = "neutralny"

    return {
        "gold_change_7d": gold_change_7d,
        "dxy_change_7d": dxy_change_7d,
        "signal": signal,
        "comments": comments
    }