def calculate_technical_score(last_row):
    close = float(last_row["Close"])
    sma50 = float(last_row["SMA_50"])
    sma200 = float(last_row["SMA_200"])
    rsi = float(last_row["RSI_14"])

    score = 0
    comments = []

    if close > sma200:
        score += 2
        comments.append("Cena jest powyżej SMA200 — trend długoterminowy wygląda wzrostowo.")
    else:
        score -= 2
        comments.append("Cena jest poniżej SMA200 — trend długoterminowy wygląda słabo.")

    if close > sma50:
        score += 1
        comments.append("Cena jest powyżej SMA50 — średni trend jest pozytywny.")
    else:
        score -= 1
        comments.append("Cena jest poniżej SMA50 — średni trend jest negatywny.")

    if 50 <= rsi <= 70:
        score += 1
        comments.append("RSI jest w strefie pozytywnego momentum.")
    elif rsi > 70:
        score -= 1
        comments.append("RSI jest powyżej 70 — rynek może być krótkoterminowo wykupiony.")
    elif rsi < 30:
        comments.append("RSI jest poniżej 30 — rynek może być wyprzedany.")

    return {
        "close": close,
        "sma50": sma50,
        "sma200": sma200,
        "rsi": rsi,
        "score": score,
        "comments": comments
    }