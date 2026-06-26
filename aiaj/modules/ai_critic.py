import os
from openai import OpenAI


# ==========================================================
# KONFIGURACJA SILICONFLOW
# ==========================================================

# Najbezpieczniej trzymać klucz jako zmienną środowiskową:
# SILICONFLOW_API_KEY
#
# Na razie możesz wkleić klucz w miejsce:
# "TU_WKLEJ_SWOJ_KLUCZ_SILICONFLOW"
#
# Nie wklejaj prawdziwego klucza do czatu.
SILICONFLOW_API_KEY = os.getenv(
    "SILICONFLOW_API_KEY",
    ""
)

# Oficjalny endpoint SiliconFlow dla wersji globalnej:
# https://api.siliconflow.com/v1
#
# W chińskiej wersji dokumentacji często pojawia się:
# https://api.siliconflow.cn/v1
#
# Jeżeli twój klucz z platformy .com nie działa, zostaw .com.
# Jeżeli masz konto/klucz z platformy .cn, zmień na .cn.
SILICONFLOW_BASE_URL = "https://api.siliconflow.com/v1"

# Model krytyka.
# SiliconFlow w dokumentacji pokazuje przykładowe modele typu:
# "Qwen/Qwen3-32B" oraz endpoint /chat/completions.
#
# Jeżeli ten model nie działa na twoim koncie, wejdź w SiliconFlow Models
# i podmień nazwę na dostępny model tekstowy/chat.
SILICONFLOW_MODEL = "Qwen/Qwen3-32B"


def build_critic_prompt(
    gemini_commentary,
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    """
    Buduje prompt dla SiliconFlow-krytyka.

    Krytyk NIE pisze finalnego komentarza.
    Krytyk tylko sprawdza tekst Gemini, zwraca uwagę na błędy merytoryczne i zwraca instrukcje poprawy.
    """

    news_titles = []

    for article in news_analysis["articles"][:5]:
        news_titles.append(
            f"- [{article['score']}] {article['title']} | "
            f"Źródło: {article['source']} | Data: {article['date']}"
        )

    news_block = "\n".join(news_titles) if news_titles else "Brak świeżych nagłówków."

    prompt = f"""
Jesteś krytykiem jakości,spójności danych w systemie multi-agentowym do analizy stanu złota na rynku.

Twoja rola:
- oceniasz komentarz wygenerowany przez Gemini,
- NIE piszesz nowego komentarza końcowego,
- 
- NIE dajesz rekomendacji kupna ani sprzedaży,
- wskazujesz konkretne błędy, braki i ryzyka,
- piszesz po polsku,
- styl: techniczny, konkretny, bez lania wody.

Kontekst:
To jest projekt agenta AI do analizy rynku złota.
Python liczy wskaźniki i scoring.
Gemini tworzy komentarz tekstowy.
Ty jesteś krytykiem komentarza Gemini.

Dane wejściowe:

1. Dane techniczne złota:
Cena zamknięcia: {analysis['close']:.2f} USD
SMA50: {analysis['sma50']:.2f}
SMA200: {analysis['sma200']:.2f}
RSI14: {analysis['rsi']:.2f}
Technical Score: {analysis['score']}

2. DXY:
Zmiana złota 7D: {dxy_analysis['gold_change_7d']:.2f}%
Zmiana DXY 7D: {dxy_analysis['dxy_change_7d']:.2f}%
Sygnał DXY: {dxy_analysis['signal']}

3. Realne rentowności USA 10Y:
Ostatnia realna rentowność 10Y: {real_yields_analysis['real_yield_last']:.2f}%
Zmiana realnej rentowności 7D: {real_yields_analysis['real_yield_change_7d']:.2f} p.p.
Sygnał rentowności: {real_yields_analysis['signal']}

4. Scoring:
Technical Score: {final_score['technical_score']}
DXY Score: {final_score['dxy_score']}
Real Yields Score: {final_score['real_yields_score']}
Market Score bez newsów: {final_score['market_score']}
Market Signal bez newsów: {final_score['market_signal']}
News Score surowy: {final_score['raw_news_score']}
News Score ograniczony: {final_score['news_score']}
Final Agent Score: {final_score['final_agent_score']}
Sygnał końcowy agenta: {final_score['final_signal']}

5. Najważniejsze nagłówki:
{news_block}

Komentarz Gemini do oceny:
\"\"\"
{gemini_commentary}
\"\"\"

Oceń komentarz Gemini według poniższych punktów:

1. Zgodność z danymi liczbowymi
- Czy komentarz zgadza się z Technical Score, DXY Score, Real Yields Score i Final Agent Score?
- Czy nie przecenia wpływu newsów, jeśli News Score jest neutralny albo niski?

2. Brak rekomendacji inwestycyjnej
- Czy komentarz nie sugeruje wprost kupna, sprzedaży, long/short?
- Czy nie obiecuje zysku?

3. Halucynacje i fakty spoza danych
- Czy Gemini nie dopisał informacji, których nie ma w danych?
- Czy nie powołał się na wydarzenia, których nie było w nagłówkach?

4. Kompletność
- Czy komentarz omawia technikę, DXY, realne rentowności i newsy?
- Czy wspomina o ograniczeniach analizy?

5. Ton i bezpieczeństwo
- Czy tekst jest ostrożny, analityczny?
- Zwracaj uwage czy nie podajesz informacji z poza podanych ci danych, możesz jedynie coś zasugerować by analiza miał szerszą perspektywę.


6. Instrukcje dla Gemini
- Wypisz konkretne poprawki, które Gemini ma zastosować w drugiej wersji komentarza.

Format odpowiedzi:

OCENA:
AKCEPTUJĘ albo WYMAGA POPRAWY

PROBLEMY:
- ...

INSTRUKCJE DLA GEMINI:
- ...

KRÓTKIE UZASADNIENIE:
...
"""

    return prompt


def critique_ai_commentary(
    gemini_commentary,
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    """
    Wysyła komentarz Gemini do SiliconFlow i zwraca krytykę.

    SiliconFlow działa tutaj jako krytyk/recenzent,
    a nie jako autor finalnego raportu.
    """

    if (
        not SILICONFLOW_API_KEY
        or SILICONFLOW_API_KEY == "TU_WKLEJ_SWOJ_KLUCZ_SILICONFLOW"
    ):
        return (
            "Krytyka SiliconFlow nie została wygenerowana, ponieważ nie ustawiono klucza SILICONFLOW_API_KEY."
        )

    client = OpenAI(
        api_key=SILICONFLOW_API_KEY,
        base_url=SILICONFLOW_BASE_URL
    )

    prompt = build_critic_prompt(
        gemini_commentary,
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    try:
        response = client.chat.completions.create(
            model=SILICONFLOW_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Jesteś krytykiem jakości komentarzy analitycznych. "
                        "Nie tworzysz nowego raportu. "
                        "Oceniasz zgodność z danymi, ostrożność języka, kompletność i ryzyko halucynacji."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1200
        )

        return response.choices[0].message.content

    except Exception as error:
        return (
            "Krytyka SiliconFlow nie została wygenerowana z powodu błędu API.\n"
            f"Szczegóły techniczne: {error}\n\n"
            "Sprawdź: klucz SILICONFLOW_API_KEY, saldo konta, nazwę modelu, base_url oraz połączenie internetowe."
        )