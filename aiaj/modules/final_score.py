def signal_to_score(signal):
    """
    Zamienia tekstowy sygnał z modułów analitycznych na punkty.

    Przykłady:
    - "pozytywny dla złota" -> +2
    - "negatywny dla złota" -> -2
    - "neutralny" -> 0
    """

    signal = signal.lower()

    if "silnie pozytywny" in signal:
        return 3

    if "pozytywny" in signal:
        return 2

    if "mieszany" in signal:
        return 0

    if "neutralny" in signal:
        return 0

    if "ostrzegawczy" in signal:
        return -1

    if "silnie negatywny" in signal:
        return -3

    if "negatywny" in signal:
        return -2

    return 0


def limit_score(score, minimum=-3, maximum=3):
    """
    Ogranicza wpływ jednego modułu na wynik końcowy.

    Po co?
    News Score może mieć np. +8 lub -7, jeśli wiele nagłówków pasuje do słów kluczowych.
    To mogłoby zdominować analizę techniczną, DXY i realne rentowności.
    Dlatego ograniczamy wpływ newsów do zakresu -3 do +3.
    """

    if score < minimum:
        return minimum

    if score > maximum:
        return maximum

    return score


def classify_market_score(score):
    """
    Klasyfikuje wynik bez newsów:
    Technical Score + DXY Score + Real Yields Score.
    """

    if score >= 5:
        return "silnie pozytywny dla złota"

    if score >= 2:
        return "pozytywny dla złota"

    if -1 <= score <= 1:
        return "neutralny"

    if score <= -5:
        return "silnie negatywny dla złota"

    return "negatywny dla złota"


def classify_agent_score(score):
    """
    Klasyfikuje końcowy wynik agenta:
    Market Score + News Contribution.
    """

    if score >= 6:
        return "silnie pozytywny dla złota"

    if score >= 2:
        return "pozytywny dla złota"

    if -1 <= score <= 1:
        return "neutralny"

    if score <= -6:
        return "silnie negatywny dla złota"

    return "negatywny dla złota"


def generate_final_score(technical_analysis, dxy_analysis, real_yields_analysis, news_analysis=None):
    """
    Tworzy końcową ocenę rynku złota.

    Bierze pod uwagę:
    1. Technical Score
    2. DXY Score
    3. Real Yields Score
    4. News Score, jeśli został przekazany

    Zwraca słownik z wynikami:
    - technical_score
    - dxy_score
    - real_yields_score
    - market_score
    - market_signal
    - raw_news_score
    - news_score
    - final_agent_score
    - final_signal
    - comments
    """

    # 1. Wynik techniczny z modułu scoring.py
    technical_score = int(technical_analysis["score"])

    # 2. Wynik z DXY na podstawie sygnału tekstowego
    dxy_score = signal_to_score(dxy_analysis["signal"])

    # 3. Wynik z realnych rentowności na podstawie sygnału tekstowego
    real_yields_score = signal_to_score(real_yields_analysis["signal"])

    # 4. Market Score bez newsów
    market_score = technical_score + dxy_score + real_yields_score
    market_signal = classify_market_score(market_score)

    # 5. News Score
    raw_news_score = 0
    news_score = 0

    if news_analysis is not None:
        raw_news_score = int(news_analysis["news_score"])

        # Ograniczamy wpływ newsów, żeby nagłówki RSS nie zdominowały całej analizy
        news_score = limit_score(raw_news_score, minimum=-3, maximum=3)

    # 6. Final Agent Score = twarde dane + newsy
    final_agent_score = market_score + news_score
    final_signal = classify_agent_score(final_agent_score)

    # 7. Komentarze do raportu
    comments = []

    comments.append(
        f"Market Score bez newsów wynosi {market_score} punktów."
    )

    if news_analysis is not None:
        comments.append(
            f"Surowy News Score wynosi {raw_news_score}, a jego ograniczony wpływ na wynik końcowy to {news_score} punktów."
        )

    comments.append(
        f"Final Agent Score wynosi {final_agent_score} punktów."
    )

    if final_agent_score > market_score:
        comments.append(
            "Newsy poprawiają końcową ocenę względem samej analizy rynkowej."
        )

    elif final_agent_score < market_score:
        comments.append(
            "Newsy pogarszają końcową ocenę względem samej analizy rynkowej."
        )

    else:
        comments.append(
            "Newsy nie zmieniają końcowej oceny względem samej analizy rynkowej."
        )

    if final_agent_score > 0:
        comments.append(
            "Przewaga sygnałów jest pozytywna, ale wynik nie oznacza pewnego wzrostu ceny."
        )

    elif final_agent_score < 0:
        comments.append(
            "Przewaga sygnałów jest negatywna, co sugeruje ostrożność wobec pozycji długich na złocie."
        )

    else:
        comments.append(
            "Sygnały są zrównoważone, więc sytuacja rynkowa jest niejednoznaczna."
        )

    comments.append(
        "Wynik ma charakter edukacyjny i nie jest rekomendacją inwestycyjną."
    )

    return {
        "technical_score": technical_score,
        "dxy_score": dxy_score,
        "real_yields_score": real_yields_score,

        # Wynik bez newsów
        "market_score": market_score,
        "market_signal": market_signal,

        # Wynik newsów
        "raw_news_score": raw_news_score,
        "news_score": news_score,

        # Wynik końcowy agenta
        "final_agent_score": final_agent_score,
        "final_signal": final_signal,

        "comments": comments
    }