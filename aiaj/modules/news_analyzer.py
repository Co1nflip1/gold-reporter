import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote

import feedparser


MAX_NEWS_AGE_DAYS = 7


def get_entry_datetime(entry):
    """
    Odczytuje datę publikacji wpisu RSS.

    Najpierw używa entry.published_parsed z feedparsera.
    Jeżeli tego nie ma, próbuje sparsować entry.published tekstowo.
    """

    if hasattr(entry, "published_parsed") and entry.published_parsed:
        return datetime.fromtimestamp(
            time.mktime(entry.published_parsed),
            tz=timezone.utc
        )

    published_text = entry.get("published", None)

    if published_text:
        try:
            parsed_date = parsedate_to_datetime(published_text)

            if parsed_date.tzinfo is None:
                parsed_date = parsed_date.replace(tzinfo=timezone.utc)

            return parsed_date.astimezone(timezone.utc)

        except Exception:
            return None

    return None


def is_fresh(entry_datetime, max_age_days=MAX_NEWS_AGE_DAYS):
    """
    Sprawdza, czy news jest świeży.

    Domyślnie zostawiamy tylko nagłówki z ostatnich 7 dni.
    """

    if entry_datetime is None:
        return False

    now = datetime.now(timezone.utc)
    oldest_allowed = now - timedelta(days=max_age_days)

    return entry_datetime >= oldest_allowed


def is_gold_related(title):
    """
    Sprawdza, czy nagłówek rzeczywiście dotyczy złota.

    To jest najważniejszy filtr.
    Bez niego agent łapie ogólne newsy o inflacji, Fedzie albo gospodarce.
    """

    title_lower = title.lower()

    gold_keywords = [
        "gold",
        "bullion",
        "xau",
        "precious metals",
        "gold futures",
        "gold price",
        "gold prices",
        "gold market",
        "gold demand",
        "gold reserves",
        "gold mining",
        "gold miners",
        "gold etf",
        "gld",
    ]

    for keyword in gold_keywords:
        if keyword in title_lower:
            return True

    return False


def is_bad_news_result(title):
    """
    Odrzuca wyniki, które często psują analizę.

    Chodzi o wyniki typu:
    - top stocks to buy,
    - crypto,
    - price prediction,
    - reklamy i clickbait.
    """

    title_lower = title.lower()

    bad_keywords = [
        "top stocks to buy",
        "stocks to buy",
        "best stocks",
        "penny stocks",
        "price prediction",
        "crypto",
        "cryptorank",
        "bitcoin",
        "ethereum",
        "meme coin",
        "sponsored",
        "advertisement",
        "affiliate",
        "tradingview",
        "seeking alpha",
    ]

    for keyword in bad_keywords:
        if keyword in title_lower:
            return True

    return False


def fetch_gold_news(max_records=10, max_age_days=MAX_NEWS_AGE_DAYS):
    """
    Pobiera świeże newsy z Google News RSS.

    Zmiana względem poprzedniej wersji:
    - query jest ostrzejsze,
    - wynik musi zawierać słowo związane ze złotem,
    - ogólna inflacja/Fed/rates bez złota odpada.
    """

    query = (
        '("gold price" OR "gold prices" OR "gold futures" OR bullion OR '
        '"gold market" OR "gold demand" OR "gold reserves" OR '
        '"central bank gold" OR "gold mining" OR "gold miners" OR '
        '"gold ETF" OR XAU) '
        '-crypto -bitcoin -ethereum -"top stocks to buy" -"price prediction"'
    )

    encoded_query = quote(query)

    rss_url = (
        "https://news.google.com/rss/search?"
        f"q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
    )

    feed = feedparser.parse(rss_url)

    results = []

    for entry in feed.entries:
        title = entry.get("title", "Brak tytułu")
        entry_datetime = get_entry_datetime(entry)

        if not is_fresh(entry_datetime, max_age_days=max_age_days):
            continue

        if is_bad_news_result(title):
            continue

        if not is_gold_related(title):
            continue

        results.append({
            "title": title,
            "url": entry.get("link", ""),
            "source": entry.get("source", {}).get("title", "Google News"),
            "date": entry.get("published", "unknown"),
        })

        if len(results) >= max_records:
            break

    return results


def classify_news_title(title):
    """
    Klasyfikuje jeden nagłówek.

    Ważne:
    Punkty za inflację, Fed, dolara i rentowności mają sens tylko wtedy,
    gdy nagłówek jest bezpośrednio związany ze złotem.
    """

    title_lower = title.lower()

    score = 0
    matched_keywords = []

    # Czynniki zwykle pozytywne dla złota
    positive_keywords = [
        "inflation",
        "recession",
        "crisis",
        "war",
        "conflict",
        "geopolitical",
        "uncertainty",
        "safe haven",
        "central bank buying",
        "central banks buy",
        "gold reserves",
        "rate cut",
        "rate cuts",
        "dovish",
        "weaker dollar",
        "weaker usd",
        "dollar falls",
        "mine accident",
        "supply disruption",
        "tariff",
        "sanctions",
        "demand rises",
        "surges",
        "jumps",
        "rallies",
        "record high",
        "new high",
    ]

    # Czynniki zwykle negatywne dla złota
    negative_keywords = [
        "strong dollar",
        "stronger dollar",
        "strong usd",
        "dollar rises",
        "higher yields",
        "rising yields",
        "yields rise",
        "rate hike",
        "rate hikes",
        "hawkish",
        "fed tightening",
        "low inflation",
        "risk appetite",
        "stock rally",
        "economic optimism",
        "falls",
        "declines",
        "drops",
        "slips",
        "retreats",
        "selloff",
    ]

    for keyword in positive_keywords:
        if keyword in title_lower:
            score += 1
            matched_keywords.append(f"+ {keyword}")

    for keyword in negative_keywords:
        if keyword in title_lower:
            score -= 1
            matched_keywords.append(f"- {keyword}")

    if score > 0:
        sentiment = "pozytywny dla złota"
    elif score < 0:
        sentiment = "negatywny dla złota"
    else:
        sentiment = "neutralny"

    return {
        "score": score,
        "sentiment": sentiment,
        "matched_keywords": matched_keywords,
    }


def analyze_gold_news(max_records=10, max_age_days=MAX_NEWS_AGE_DAYS):
    """
    Pobiera świeże, tematycznie dopasowane newsy i tworzy News Score.
    """

    news = fetch_gold_news(
        max_records=max_records,
        max_age_days=max_age_days
    )

    analyzed_articles = []
    total_score = 0

    for article in news:
        classification = classify_news_title(article["title"])
        total_score += classification["score"]

        analyzed_articles.append({
            "title": article["title"],
            "url": article["url"],
            "source": article["source"],
            "date": article["date"],
            "score": classification["score"],
            "sentiment": classification["sentiment"],
            "matched_keywords": classification["matched_keywords"],
        })

    if total_score >= 3:
        signal = "pozytywny dla złota"
    elif total_score <= -3:
        signal = "negatywny dla złota"
    else:
        signal = "neutralny"

    comments = []

    comments.append(
        f"News Score wynosi {total_score} punktów na podstawie "
        f"{len(analyzed_articles)} świeżych nagłówków związanych bezpośrednio ze złotem "
        f"z ostatnich {max_age_days} dni."
    )

    if len(analyzed_articles) == 0:
        comments.append(
            "Brak świeżych nagłówków spełniających kryteria tematyczne i czasowe."
        )
    elif signal == "pozytywny dla złota":
        comments.append(
            "Przewaga świeżych nagłówków bezpośrednio związanych ze złotem sugeruje czynniki potencjalnie wspierające złoto."
        )
    elif signal == "negatywny dla złota":
        comments.append(
            "Przewaga świeżych nagłówków bezpośrednio związanych ze złotem sugeruje czynniki mogące wywierać presję na złoto."
        )
    else:
        comments.append(
            "Świeże nagłówki bezpośrednio związane ze złotem nie dają jednoznacznego sygnału."
        )

    return {
        "news_score": total_score,
        "signal": signal,
        "articles": analyzed_articles,
        "comments": comments,
    }