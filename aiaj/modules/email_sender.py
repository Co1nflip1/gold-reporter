import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path


# ==========================================================
# KONFIGURACJA E-MAIL
# ==========================================================

# Najbezpieczniej używać zmiennych środowiskowych:
# EMAIL_SENDER
# EMAIL_PASSWORD
# EMAIL_RECIPIENT
#
# Na start możesz wpisać dane bezpośrednio w miejsca:
# "TU_WPISZ_EMAIL_NADAWCY"
# "TU_WPISZ_HASLO_APLIKACJI"
# "TU_WPISZ_EMAIL_ODBIORCY"
#
# Nie wpisuj zwykłego hasła do Gmaila.
# Dla Gmaila użyj HASŁA APLIKACJI.
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "gold.agent.mail@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "Jolo2003")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "marcinkaiser.mail@gmail.com")


# Gmail SMTP:
# SSL: smtp.gmail.com, port 465
# TLS: smtp.gmail.com, port 587
#
# Używamy SSL na porcie 465, bo jest prostsze w kodzie.
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))


def validate_email_config():
    """
    Sprawdza, czy dane e-mail zostały ustawione.

    Zwraca:
    - None, jeśli konfiguracja wygląda poprawnie,
    - tekst błędu, jeśli czegoś brakuje.
    """

    if not EMAIL_SENDER or EMAIL_SENDER == "TU_WPISZ_EMAIL_NADAWCY":
        return "Nie ustawiono EMAIL_SENDER, czyli adresu e-mail nadawcy."

    if not EMAIL_PASSWORD or EMAIL_PASSWORD == "TU_WPISZ_HASLO_APLIKACJI":
        return "Nie ustawiono EMAIL_PASSWORD, czyli hasła aplikacji do poczty."

    if not EMAIL_RECIPIENT or EMAIL_RECIPIENT == "TU_WPISZ_EMAIL_ODBIORCY":
        return "Nie ustawiono EMAIL_RECIPIENT, czyli adresu odbiorcy."

    return None


def build_email_message(pdf_path):
    """
    Buduje wiadomość e-mail z raportem PDF jako załącznikiem.

    pdf_path:
        Ścieżka do raportu PDF wygenerowanego przez program.
    """

    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"Nie znaleziono raportu PDF: {pdf_path}")

    today = datetime.now().strftime("%Y-%m-%d %H:%M")

    message = EmailMessage()

    message["From"] = EMAIL_SENDER
    message["To"] = EMAIL_RECIPIENT
    message["Subject"] = f"GoldIntel Agent - raport złota {today}"

    body = f"""
Cześć,

w załączniku znajduje się automatycznie wygenerowany raport GoldIntel Agent.

Raport zawiera:
- analizę techniczną złota,
- analizę DXY,
- analizę realnych rentowności USA 10Y,
- analizę newsów,
- końcowy scoring,
- komentarz AI po rewizji.

Plik raportu:
{pdf_file.name}

Uwaga:
Raport ma charakter edukacyjno-analityczny i nie stanowi rekomendacji inwestycyjnej.
"""

    message.set_content(body)

    with open(pdf_file, "rb") as file:
        pdf_data = file.read()

    message.add_attachment(
        pdf_data,
        maintype="application",
        subtype="pdf",
        filename=pdf_file.name
    )

    return message


def send_report_email(pdf_path):
    """
    Wysyła raport PDF na e-mail.

    Funkcja jest wywoływana w main.py po wygenerowaniu raportu PDF.

    Zwraca tekstowy status:
    - sukces,
    - albo opis błędu.
    """

    config_error = validate_email_config()

    if config_error:
        return (
            "Raport PDF nie został wysłany e-mailem.\n"
            f"Powód: {config_error}\n\n"
            "Ustaw dane w modules/email_sender.py albo jako zmienne środowiskowe."
        )

    try:
        message = build_email_message(pdf_path)

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp.send_message(message)

        return (
            "Raport PDF został wysłany e-mailem.\n"
            f"Nadawca: {EMAIL_SENDER}\n"
            f"Odbiorca: {EMAIL_RECIPIENT}\n"
            f"Załącznik: {pdf_path}"
        )

    except Exception as error:
        return (
            "Raport PDF nie został wysłany e-mailem z powodu błędu.\n"
            f"Szczegóły techniczne: {error}\n\n"
            "Sprawdź: adres e-mail, hasło aplikacji, SMTP, port oraz połączenie internetowe."
        )