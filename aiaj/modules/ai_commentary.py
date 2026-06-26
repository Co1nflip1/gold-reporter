import os
from google import genai


# ==========================================================
# KONFIGURACJA GEMINI
# ==========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"


def build_data_block(analysis, dxy_analysis, real_yields_analysis, final_score, news_analysis):
    """
    Buduje wspólny blok danych dla Gemini.
    Używamy go zarówno do pierwszego komentarza, jak i do poprawionej wersji.
    """

    news_titles = []

    for article in news_analysis["articles"][:5]:
        news_titles.append(
            f"- [{article['score']}] {article['title']} | "
            f"Źródło: {article['source']} | Data: {article['date']}"
        )

    news_block = "\n".join(news_titles) if news_titles else "Brak świeżych nagłówków."

    data_block = f"""
Dane techniczne złota:
Cena zamknięcia: {analysis['close']:.2f} USD
SMA50: {analysis['sma50']:.2f}
SMA200: {analysis['sma200']:.2f}
RSI14: {analysis['rsi']:.2f}
Technical Score: {analysis['score']}

DXY:
Zmiana złota 7D: {dxy_analysis['gold_change_7d']:.2f}%
Zmiana DXY 7D: {dxy_analysis['dxy_change_7d']:.2f}%
Sygnał DXY: {dxy_analysis['signal']}

Realne rentowności USA 10Y:
Ostatnia realna rentowność 10Y: {real_yields_analysis['real_yield_last']:.2f}%
Zmiana realnej rentowności 7D: {real_yields_analysis['real_yield_change_7d']:.2f} p.p.
Sygnał rentowności: {real_yields_analysis['signal']}

Scoring końcowy:
Technical Score: {final_score['technical_score']}
DXY Score: {final_score['dxy_score']}
Real Yields Score: {final_score['real_yields_score']}
Market Score bez newsów: {final_score['market_score']}
Market Signal bez newsów: {final_score['market_signal']}
News Score surowy: {final_score['raw_news_score']}
News Score ograniczony: {final_score['news_score']}
Final Agent Score: {final_score['final_agent_score']}
Sygnał końcowy agenta: {final_score['final_signal']}

Najważniejsze nagłówki:
{news_block}
"""

    return data_block


def build_initial_prompt(analysis, dxy_analysis, real_yields_analysis, final_score, news_analysis):
    """
    Buduje prompt do pierwszego komentarza Gemini.
    """

    data_block = build_data_block(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    prompt = f"""
Jesteś modułem komentarza analitycznego w projekcie edukacyjnym GoldIntel Agent.

Twoje zadanie:
- opisz sytuację na rynku złota na podstawie danych,
- nie dawaj rekomendacji kupna ani sprzedaży,
- nie obiecuj zysku,
- nie używaj zdań typu „należy kupić” albo „należy sprzedać”,
- pisz po polsku,
- styl: rzeczowy, analityczny, zrozumiały dla studenta,
- długość: około 180-250 słów.

{data_block}

Wygeneruj komentarz w strukturze:

1. Podsumowanie sytuacji
2. Główne czynniki wpływające na złoto
3. Ryzyka i ograniczenia analizy
4. Wniosek edukacyjny

Pamiętaj: to nie jest rekomendacja inwestycyjna.
"""

    return prompt


def build_revision_prompt(
    initial_commentary,
    critique,
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    """
    Buduje prompt do poprawienia komentarza Gemini na podstawie krytyki SiliconFlow.
    """

    data_block = build_data_block(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    prompt = f"""
Jesteś modułem rewizji komentarza analitycznego w systemie GoldIntel Agent.

Masz poprawić wcześniejszy komentarz Gemini na podstawie krytyki drugiego modelu AI.

Zasady:
- popraw komentarz zgodnie z krytyką,
- nie dodawaj faktów spoza danych,
- nie zmieniaj scoringu,
- nie dawaj rekomendacji kupna ani sprzedaży,
- nie obiecuj zysku,
- nie używaj zdań typu „należy kupić”, „należy sprzedać”, „otworzyć long/short”,
- pisz po polsku,
- styl: ostrożny, analityczny, edukacyjny,
- długość: około 180-250 słów,
- wygeneruj wyłącznie poprawioną wersję komentarza, bez omawiania procesu poprawy.

Dane źródłowe:
{data_block}

Pierwszy komentarz Gemini:
\"\"\"
{initial_commentary}
\"\"\"

Krytyka SiliconFlow:
\"\"\"
{critique}
\"\"\"

Wygeneruj poprawiony komentarz w strukturze:

1. Podsumowanie sytuacji
2. Główne czynniki wpływające na złoto
3. Ryzyka i ograniczenia analizy
4. Wniosek edukacyjny

Pamiętaj: to nie jest rekomendacja inwestycyjna.
"""

    return prompt


def generate_initial_commentary(
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    """
    Gemini generuje pierwszy komentarz analityczny.
    """

    if not GEMINI_API_KEY or GEMINI_API_KEY == "TU_WKLEJ_SWOJ_KLUCZ_GEMINI":
        return (
            "Komentarz Gemini nie został wygenerowany, ponieważ nie ustawiono klucza GEMINI_API_KEY."
        )

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = build_initial_prompt(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        return response.text

    except Exception as error:
        return (
            "Komentarz Gemini nie został wygenerowany z powodu błędu Gemini API.\n"
            f"Szczegóły techniczne: {error}"
        )


def revise_commentary_with_critique(
    initial_commentary,
    critique,
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    """
    Gemini poprawia swój komentarz na podstawie krytyki SiliconFlow.
    """

    if not GEMINI_API_KEY or GEMINI_API_KEY == "TU_WKLEJ_SWOJ_KLUCZ_GEMINI":
        return (
            "Poprawiony komentarz Gemini nie został wygenerowany, ponieważ nie ustawiono klucza GEMINI_API_KEY."
        )

    if not critique or "nie została wygenerowana" in critique.lower():
        return (
            "Poprawiony komentarz Gemini nie został wygenerowany, ponieważ krytyka nie była dostępna.\n\n"
            "Zwracam pierwszy komentarz Gemini:\n\n"
            f"{initial_commentary}"
        )

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = build_revision_prompt(
        initial_commentary,
        critique,
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        return response.text

    except Exception as error:
        return (
            "Poprawiony komentarz Gemini nie został wygenerowany z powodu błędu Gemini API.\n"
            f"Szczegóły techniczne: {error}\n\n"
            "Zwracam pierwszy komentarz Gemini:\n\n"
            f"{initial_commentary}"
        )


# Zostawiamy starą nazwę funkcji, żeby wcześniejszy main.py się nie wysypał.
# Teraz ta funkcja oznacza pierwszy komentarz Gemini.
def generate_ai_commentary(
    analysis,
    dxy_analysis,
    real_yields_analysis,
    final_score,
    news_analysis
):
    return generate_initial_commentary(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )