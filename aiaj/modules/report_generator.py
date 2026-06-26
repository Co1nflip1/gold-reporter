import os
import re
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def safe_text(text):
    """
    Zabezpiecza tekst przed problemami w Paragraph ReportLab.

    ReportLab Paragraph interpretuje część tekstu jak XML,
    więc znaki typu &, <, > trzeba zabezpieczyć.
    """

    if text is None:
        return ""

    return escape(str(text))


def clean_ai_text(text):
    """
    Czyści prosty markdown z komentarza AI.

    Gemini często zwraca nagłówki typu:
    **1. Podsumowanie sytuacji**

    W PDF-ie bez parsera markdown wyglądałoby to brzydko,
    więc usuwamy gwiazdki i zostawiamy czysty tekst.
    """

    if text is None:
        return ""

    text = str(text)

    # Usunięcie pogrubień markdown: **tekst** -> tekst
    text = text.replace("**", "")

    # Usunięcie ewentualnych znaczników markdown typu ###
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)

    # Uporządkowanie nadmiarowych pustych linii
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def register_polish_fonts():
    """
    Rejestruje font Arial z Windowsa.

    Dzięki temu PDF poprawnie obsługuje polskie znaki:
    ą, ć, ę, ł, ń, ó, ś, ź, ż.
    """

    regular_font_path = r"C:\Windows\Fonts\arial.ttf"
    bold_font_path = r"C:\Windows\Fonts\arialbd.ttf"

    if not os.path.exists(regular_font_path):
        raise FileNotFoundError(f"Nie znaleziono fontu: {regular_font_path}")

    if not os.path.exists(bold_font_path):
        raise FileNotFoundError(f"Nie znaleziono fontu: {bold_font_path}")

    pdfmetrics.registerFont(TTFont("Arial", regular_font_path))
    pdfmetrics.registerFont(TTFont("Arial-Bold", bold_font_path))

    return "Arial", "Arial-Bold"


def apply_fonts_to_styles(styles, regular_font, bold_font):
    """
    Ustawia fonty dla głównych stylów tekstu w PDF-ie.
    """

    styles["Title"].fontName = bold_font
    styles["Heading2"].fontName = bold_font
    styles["Normal"].fontName = regular_font

    styles["Title"].fontSize = 18
    styles["Heading2"].fontSize = 13
    styles["Normal"].fontSize = 9
    styles["Normal"].leading = 12


def create_table(data, regular_font, bold_font):
    """
    Tworzy tabelę w jednolitym stylu.
    """

    table = Table(data, hAlign="LEFT")

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), bold_font),
        ("FONTNAME", (0, 1), (-1, -1), regular_font),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    return table


def generate_report_filename():
    """
    Tworzy unikalną nazwę raportu z datą i godziną.

    Przykład:
    reports/gold_report_2026-06-16_12-14-03.pdf
    """

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return f"reports/gold_report_{timestamp}.pdf"


def add_paragraph_list(story, comments, styles):
    """
    Dodaje listę komentarzy jako punkty.
    """

    for comment in comments:
        story.append(Paragraph(f"- {safe_text(comment)}", styles["Normal"]))
        story.append(Spacer(1, 4))


def add_multiline_text(story, text, styles):
    """
    Dodaje dłuższy tekst do PDF-a jako kilka akapitów.

    Dzielimy tekst po pustych liniach, żeby komentarz AI nie był jedną ścianą tekstu.
    """

    cleaned_text = clean_ai_text(text)

    if not cleaned_text:
        story.append(Paragraph("Brak komentarza AI.", styles["Normal"]))
        return

    blocks = cleaned_text.split("\n\n")

    for block in blocks:
        block = block.strip()

        if not block:
            continue

        # Zachowujemy pojedyncze linie wewnątrz bloku jako odstęp przez <br/>
        lines = [safe_text(line.strip()) for line in block.split("\n") if line.strip()]
        paragraph_text = "<br/>".join(lines)

        story.append(Paragraph(paragraph_text, styles["Normal"]))
        story.append(Spacer(1, 8))


def create_pdf_report(
    analysis,
    chart_path,
    dxy_analysis=None,
    real_yields_analysis=None,
    final_score=None,
    news_analysis=None,
    ai_commentary=None,
    output_path=None
):
    """
    Tworzy raport PDF dla GoldIntel Agent.

    analysis:
        Słownik z analizy technicznej złota.

    chart_path:
        Ścieżka do wykresu PNG.

    dxy_analysis:
        Słownik z analizy złoto vs DXY.

    real_yields_analysis:
        Słownik z analizy złoto vs realne rentowności.

    final_score:
        Słownik z końcową oceną rynku złota.

    news_analysis:
        Słownik z analizą newsów.

    ai_commentary:
        Finalny komentarz AI po pętli:
        Gemini -> SiliconFlow krytyk -> Gemini poprawka.

    output_path:
        Ścieżka zapisu PDF.
        Jeżeli None, program sam tworzy nazwę z datą i godziną.
    """

    regular_font, bold_font = register_polish_fonts()

    if output_path is None:
        output_path = generate_report_filename()

    output_dir = os.path.dirname(output_path)

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    apply_fonts_to_styles(styles, regular_font, bold_font)

    story = []

    story.append(Paragraph("GoldIntel Agent - dzienny raport złota", styles["Title"]))
    story.append(Spacer(1, 12))

    # ==========================================================
    # 1. PODSUMOWANIE TECHNICZNE
    # ==========================================================

    story.append(Paragraph("1. Podsumowanie techniczne", styles["Heading2"]))

    technical_table_data = [
        ["Parametr", "Wartość"],
        ["Cena zamknięcia", f"{analysis['close']:.2f} USD"],
        ["SMA 50", f"{analysis['sma50']:.2f}"],
        ["SMA 200", f"{analysis['sma200']:.2f}"],
        ["RSI 14", f"{analysis['rsi']:.2f}"],
        ["Technical Score", str(analysis["score"])],
    ]

    story.append(create_table(technical_table_data, regular_font, bold_font))
    story.append(Spacer(1, 16))

    # ==========================================================
    # 2. INTERPRETACJA TECHNICZNA
    # ==========================================================

    story.append(Paragraph("2. Interpretacja techniczna", styles["Heading2"]))
    add_paragraph_list(story, analysis["comments"], styles)

    # ==========================================================
    # 3. ANALIZA ZŁOTO VS DXY
    # ==========================================================

    if dxy_analysis is not None:
        story.append(Spacer(1, 16))
        story.append(Paragraph("3. Analiza złoto vs DXY", styles["Heading2"]))

        dxy_table_data = [
            ["Parametr", "Wartość"],
            ["Zmiana złota 7D", f"{dxy_analysis['gold_change_7d']:.2f}%"],
            ["Zmiana DXY 7D", f"{dxy_analysis['dxy_change_7d']:.2f}%"],
            ["Sygnał DXY", safe_text(dxy_analysis["signal"])],
        ]

        story.append(create_table(dxy_table_data, regular_font, bold_font))
        story.append(Spacer(1, 12))

        add_paragraph_list(story, dxy_analysis["comments"], styles)

    # ==========================================================
    # 4. ANALIZA ZŁOTO VS REALNE RENTOWNOŚCI
    # ==========================================================

    if real_yields_analysis is not None:
        story.append(Spacer(1, 16))
        story.append(Paragraph("4. Analiza złoto vs realne rentowności USA 10Y", styles["Heading2"]))

        real_yields_table_data = [
            ["Parametr", "Wartość"],
            ["Zmiana złota 7D", f"{real_yields_analysis['gold_change_7d']:.2f}%"],
            ["Ostatnia realna rentowność 10Y", f"{real_yields_analysis['real_yield_last']:.2f}%"],
            ["Zmiana realnej rentowności 7D", f"{real_yields_analysis['real_yield_change_7d']:.2f} p.p."],
            ["Sygnał rentowności", safe_text(real_yields_analysis["signal"])],
        ]

        story.append(create_table(real_yields_table_data, regular_font, bold_font))
        story.append(Spacer(1, 12))

        add_paragraph_list(story, real_yields_analysis["comments"], styles)

    # ==========================================================
    # 5. KOŃCOWA OCENA RYNKU ZŁOTA
    # ==========================================================

    if final_score is not None:
        story.append(Spacer(1, 16))
        story.append(Paragraph("5. Końcowa ocena rynku złota", styles["Heading2"]))

        final_score_table_data = [
            ["Składnik", "Punkty / wartość"],
            ["Technical Score", str(final_score["technical_score"])],
            ["DXY Score", str(final_score["dxy_score"])],
            ["Real Yields Score", str(final_score["real_yields_score"])],
            ["Market Score bez newsów", str(final_score["market_score"])],
            ["Market Signal bez newsów", safe_text(final_score["market_signal"])],
            ["News Score surowy", str(final_score["raw_news_score"])],
            ["News Score ograniczony", str(final_score["news_score"])],
            ["Final Agent Score", str(final_score["final_agent_score"])],
            ["Sygnał końcowy agenta", safe_text(final_score["final_signal"])],
        ]

        story.append(create_table(final_score_table_data, regular_font, bold_font))
        story.append(Spacer(1, 12))

        add_paragraph_list(story, final_score["comments"], styles)

    # ==========================================================
    # 6. ANALIZA NEWSÓW O ZŁOCIE
    # ==========================================================

    if news_analysis is not None:
        story.append(Spacer(1, 16))
        story.append(Paragraph("6. Analiza newsów o złocie", styles["Heading2"]))

        news_table_data = [
            ["Parametr", "Wartość"],
            ["News Score", str(news_analysis["news_score"])],
            ["Sygnał newsów", safe_text(news_analysis["signal"])],
            ["Liczba nagłówków", str(len(news_analysis["articles"]))],
        ]

        story.append(create_table(news_table_data, regular_font, bold_font))
        story.append(Spacer(1, 12))

        add_paragraph_list(story, news_analysis["comments"], styles)

        story.append(Spacer(1, 8))
        story.append(Paragraph("Najważniejsze nagłówki:", styles["Heading2"]))

        for article in news_analysis["articles"][:5]:
            title = safe_text(article["title"])
            source = safe_text(article["source"])
            date = safe_text(article["date"])
            score = article["score"]

            story.append(Paragraph(f"- [{score}] {title}", styles["Normal"]))
            story.append(Paragraph(f"  Źródło: {source} | Data: {date}", styles["Normal"]))

            if article["matched_keywords"]:
                keywords = safe_text(", ".join(article["matched_keywords"]))
                story.append(Paragraph(f"  Dopasowane słowa: {keywords}", styles["Normal"]))

            story.append(Spacer(1, 6))

    # ==========================================================
    # 7. KOMENTARZ AI PO REWIZJI
    # ==========================================================

    if ai_commentary is not None:
        story.append(Spacer(1, 16))
        story.append(Paragraph("7. Komentarz AI po rewizji", styles["Heading2"]))

        story.append(Paragraph(
            "Poniższy komentarz został wygenerowany po pętli: Gemini jako autor, SiliconFlow jako krytyk, Gemini jako rewizor.",
            styles["Normal"]
        ))
        story.append(Spacer(1, 8))

        add_multiline_text(story, ai_commentary, styles)

    # ==========================================================
    # 8. WYKRES CENY ZŁOTA
    # ==========================================================

    story.append(Spacer(1, 16))
    story.append(Paragraph("8. Wykres ceny złota", styles["Heading2"]))

    if os.path.exists(chart_path):
        story.append(Image(chart_path, width=480, height=240))
    else:
        story.append(Paragraph("Nie znaleziono pliku wykresu.", styles["Normal"]))

    # ==========================================================
    # 9. ZASTRZEŻENIE
    # ==========================================================

    story.append(Spacer(1, 16))
    story.append(Paragraph("9. Zastrzeżenie", styles["Heading2"]))
    story.append(Paragraph(
        "Raport ma charakter edukacyjno-analityczny i nie stanowi rekomendacji inwestycyjnej. "
        "Wyniki scoringu oraz komentarz AI nie powinny być traktowane jako porada finansowa.",
        styles["Normal"]
    ))

    doc.build(story)

    return output_path