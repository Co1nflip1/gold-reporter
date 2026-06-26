from modules.market_data import get_gold_data, get_dxy_data
from modules.indicators import add_indicators
from modules.chart_generator import create_gold_chart
from modules.scoring import calculate_technical_score
from modules.report_generator import create_pdf_report
from modules.dxy_analyzer import analyze_gold_vs_dxy
from modules.fred_data import get_real_yields_data
from modules.real_yields_analyzer import analyze_gold_vs_real_yields
from modules.final_score import generate_final_score
from modules.news_analyzer import analyze_gold_news
from modules.ai_commentary import (
    generate_initial_commentary,
    revise_commentary_with_critique
)
from modules.ai_critic import critique_ai_commentary
from modules.email_sender import send_report_email


def main():
    """
    Główna funkcja programu GoldIntel Agent.

    Aktualna architektura:
    1. Python pobiera dane rynkowe i makro.
    2. Python liczy wskaźniki i scoring.
    3. Gemini generuje pierwszy komentarz.
    4. SiliconFlow krytykuje komentarz Gemini.
    5. Gemini poprawia komentarz według krytyki.
    6. Program generuje wykres i PDF.
    7. Program wysyła gotowy PDF na e-mail.
    """

    print("GoldIntel Agent - start")

    # ==========================================================
    # 1. POBIERANIE DANYCH RYNKOWYCH I MAKRO
    # ==========================================================

    gold = get_gold_data()
    dxy = get_dxy_data()
    real_yields = get_real_yields_data()

    # ==========================================================
    # 2. ANALIZA TECHNICZNA ZŁOTA
    # ==========================================================

    gold = add_indicators(gold)
    last = gold.iloc[-1]
    analysis = calculate_technical_score(last)

    # ==========================================================
    # 3. ANALIZA DXY I REALNYCH RENTOWNOŚCI
    # ==========================================================

    dxy_analysis = analyze_gold_vs_dxy(gold, dxy)
    real_yields_analysis = analyze_gold_vs_real_yields(gold, real_yields)

    # ==========================================================
    # 4. ANALIZA NEWSÓW
    # ==========================================================

    news_analysis = analyze_gold_news(max_records=10)

    # ==========================================================
    # 5. KOŃCOWY SCORING AGENTA
    # ==========================================================

    final_score = generate_final_score(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        news_analysis
    )

    # ==========================================================
    # 6. GEMINI — PIERWSZY KOMENTARZ
    # ==========================================================

    initial_ai_commentary = generate_initial_commentary(
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    # ==========================================================
    # 7. SILICONFLOW — KRYTYKA KOMENTARZA GEMINI
    # ==========================================================

    ai_critique = critique_ai_commentary(
        initial_ai_commentary,
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    # ==========================================================
    # 8. GEMINI — POPRAWIONY KOMENTARZ PO KRYTYCE
    # ==========================================================

    final_ai_commentary = revise_commentary_with_critique(
        initial_ai_commentary,
        ai_critique,
        analysis,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis
    )

    # ==========================================================
    # 9. GENEROWANIE WYKRESU
    # ==========================================================

    chart_path = create_gold_chart(gold)

    # ==========================================================
    # 10. WYNIKI W TERMINALU — ANALIZA TECHNICZNA
    # ==========================================================

    print("\nAnaliza techniczna złota")
    print("------------------------")
    print(f"Cena zamknięcia: {analysis['close']:.2f} USD")
    print(f"SMA50: {analysis['sma50']:.2f}")
    print(f"SMA200: {analysis['sma200']:.2f}")
    print(f"RSI14: {analysis['rsi']:.2f}")
    print(f"Technical Score: {analysis['score']}")

    print("\nInterpretacja techniczna:")
    for comment in analysis["comments"]:
        print(f"- {comment}")

    # ==========================================================
    # 11. WYNIKI W TERMINALU — DXY
    # ==========================================================

    print("\nAnaliza złoto vs DXY")
    print("--------------------")
    print(f"Zmiana złota 7D: {dxy_analysis['gold_change_7d']:.2f}%")
    print(f"Zmiana DXY 7D: {dxy_analysis['dxy_change_7d']:.2f}%")
    print(f"Sygnał DXY: {dxy_analysis['signal']}")

    print("\nInterpretacja DXY:")
    for comment in dxy_analysis["comments"]:
        print(f"- {comment}")

    # ==========================================================
    # 12. WYNIKI W TERMINALU — REALNE RENTOWNOŚCI
    # ==========================================================

    print("\nAnaliza złoto vs realne rentowności USA 10Y")
    print("------------------------------------------")
    print(f"Zmiana złota 7D: {real_yields_analysis['gold_change_7d']:.2f}%")
    print(f"Ostatnia realna rentowność 10Y: {real_yields_analysis['real_yield_last']:.2f}%")
    print(
        f"Zmiana realnej rentowności 7D: "
        f"{real_yields_analysis['real_yield_change_7d']:.2f} p.p."
    )
    print(f"Sygnał rentowności: {real_yields_analysis['signal']}")

    print("\nInterpretacja realnych rentowności:")
    for comment in real_yields_analysis["comments"]:
        print(f"- {comment}")

    # ==========================================================
    # 13. WYNIKI W TERMINALU — NEWS SCORE
    # ==========================================================

    print("\nAnaliza newsów o złocie")
    print("-----------------------")
    print(f"News Score surowy: {final_score['raw_news_score']}")
    print(f"News Score ograniczony: {final_score['news_score']}")
    print(f"Sygnał newsów: {news_analysis['signal']}")
    print(f"Liczba pobranych nagłówków: {len(news_analysis['articles'])}")

    print("\nInterpretacja newsów:")
    for comment in news_analysis["comments"]:
        print(f"- {comment}")

    print("\nNajważniejsze nagłówki:")
    for article in news_analysis["articles"][:5]:
        print(f"- [{article['score']}] {article['title']}")
        print(f"  Źródło: {article['source']}")
        print(f"  Data: {article['date']}")

        if article["matched_keywords"]:
            print(f"  Dopasowane słowa: {', '.join(article['matched_keywords'])}")

    # ==========================================================
    # 14. WYNIKI W TERMINALU — FINAL AGENT SCORE
    # ==========================================================

    print("\nKońcowa ocena agenta")
    print("--------------------")
    print(f"Technical Score: {final_score['technical_score']}")
    print(f"DXY Score: {final_score['dxy_score']}")
    print(f"Real Yields Score: {final_score['real_yields_score']}")
    print(f"Market Score bez newsów: {final_score['market_score']}")
    print(f"Market Signal bez newsów: {final_score['market_signal']}")
    print(f"News Score surowy: {final_score['raw_news_score']}")
    print(f"News Score ograniczony: {final_score['news_score']}")
    print(f"Final Agent Score: {final_score['final_agent_score']}")
    print(f"Sygnał końcowy agenta: {final_score['final_signal']}")

    print("\nInterpretacja końcowa:")
    for comment in final_score["comments"]:
        print(f"- {comment}")

    # ==========================================================
    # 15. WYNIKI W TERMINALU — GEMINI PIERWSZA WERSJA
    # ==========================================================

    print("\nKomentarz Gemini - wersja pierwsza")
    print("----------------------------------")
    print(initial_ai_commentary)

    # ==========================================================
    # 16. WYNIKI W TERMINALU — SILICONFLOW KRYTYK
    # ==========================================================

    print("\nKrytyka SiliconFlow")
    print("-------------------")
    print(ai_critique)

    # ==========================================================
    # 17. WYNIKI W TERMINALU — GEMINI POPRAWIONA WERSJA
    # ==========================================================

    print("\nKomentarz Gemini - wersja poprawiona")
    print("------------------------------------")
    print(final_ai_commentary)

    # ==========================================================
    # 18. GENEROWANIE RAPORTU PDF
    # ==========================================================

    print(f"\nWykres zapisany jako: {chart_path}")

    pdf_path = create_pdf_report(
        analysis,
        chart_path,
        dxy_analysis,
        real_yields_analysis,
        final_score,
        news_analysis,
        final_ai_commentary
    )

    print(f"Raport PDF zapisany jako: {pdf_path}")

    # ==========================================================
    # 19. WYSYŁANIE RAPORTU PDF NA E-MAIL
    # ==========================================================

    email_status = send_report_email(pdf_path)

    print("\nWysyłka e-mail")
    print("--------------")
    print(email_status)


if __name__ == "__main__":
    main()