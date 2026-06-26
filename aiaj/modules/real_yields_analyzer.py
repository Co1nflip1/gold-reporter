def calculate_real_yield_change(real_yields_data, days=7):
    """
    Oblicza zmiane realnych rentownosci w punktach procentowych.
    Przyklad:
    2.10% -> 2.25% = +0.15 p.p.
    """
    if len(real_yields_data) < days + 1:
        raise ValueError("Za malo danych do obliczenia zmiany realnych rentownosci.")

    last_value = float(real_yields_data["Real_Yield"].iloc[-1])
    previous_value = float(real_yields_data["Real_Yield"].iloc[-days - 1])

    change = last_value - previous_value

    return {
        "last_value": last_value,
        "previous_value": previous_value,
        "change": change
    }


def analyze_gold_vs_real_yields(gold_data, real_yields_data):
    """
    Analizuje relacje miedzy zlotem a realnymi rentownosciami USA.

    Logika:
    - realne rentownosci rosna, zloto spada = presja na zloto
    - realne rentownosci spadaja, zloto rosnie = uklad wspierajacy zloto
    - realne rentownosci rosna, zloto rosnie = zloto silne mimo presji
    - realne rentownosci spadaja, zloto spada = zloto slabe mimo wsparcia
    """

    if len(gold_data) < 8:
        raise ValueError("Za malo danych zlota do analizy 7D.")

    gold_last = float(gold_data["Close"].iloc[-1])
    gold_previous = float(gold_data["Close"].iloc[-8])
    gold_change_7d = ((gold_last - gold_previous) / gold_previous) * 100

    real_yield_info = calculate_real_yield_change(real_yields_data, days=7)

    real_yield_last = real_yield_info["last_value"]
    real_yield_change = real_yield_info["change"]

    comments = []

    if real_yield_change > 0 and gold_change_7d < 0:
        signal = "negatywny dla zlota"
        comments.append(
            "Realne rentownosci rosna, a zloto spada - to klasyczny uklad presji rentownosci na zloto."
        )

    elif real_yield_change < 0 and gold_change_7d > 0:
        signal = "pozytywny dla zlota"
        comments.append(
            "Realne rentownosci spadaja, a zloto rosnie - to uklad wspierajacy scenariusz wzrostowy dla zlota."
        )

    elif real_yield_change > 0 and gold_change_7d > 0:
        signal = "mieszany, ale zloto pokazuje sile"
        comments.append(
            "Zloto rosnie mimo wzrostu realnych rentownosci - moze to oznaczac silny popyt lub przewage innych czynnikow."
        )

    elif real_yield_change < 0 and gold_change_7d < 0:
        signal = "ostrzegawczy"
        comments.append(
            "Zloto spada mimo spadku realnych rentownosci - to moze wskazywac na slabosc popytu na zloto."
        )

    else:
        signal = "neutralny"
        comments.append(
            "Brak jednoznacznej relacji miedzy zlotem a realnymi rentownosciami w ostatnich 7 dniach."
        )

    return {
        "gold_change_7d": gold_change_7d,
        "real_yield_last": real_yield_last,
        "real_yield_change_7d": real_yield_change,
        "signal": signal,
        "comments": comments
    }