# Open Company Monitor

**Ein local-first MVP fuer quellenorientiertes, rechtlich vorsichtiges Unternehmensmonitoring in Deutschland.**

Open Company Monitor ist ein Open-Source-Starter-Kit fuer die strukturierte Pruefung von Unternehmensdokumenten. Die Demo arbeitet lokal mit Demo-Daten oder nutzerbereitgestellten Dokumenten, extrahiert einfache Unternehmens- und Finanzindikatoren und zeigt Risikosignale, Quellenhinweise und Limitationen transparent an.

## Zielgruppen

- Restrukturierung.
- Kreditrisiko.
- Legal und Compliance.
- Wirtschaftspruefung.
- Unternehmensrecherche.

## Was enthalten ist

- Demo-Unternehmenssuche mit lokalen Beispieldaten.
- Dokument-Upload oder Texteingabe.
- Einfache Extraktion von Finanz- und Unternehmensindikatoren.
- Heuristische Risikosignale.
- Nachvollziehbare Quellen- und Limitationen-Hinweise.

## Abgrenzung

- Kein Scraper.
- Kein Schattenregister.
- Kein Umgehen von Logins, Paywalls, Captchas oder Zugriffsbeschraenkungen.
- Keine Massenkopie geschuetzter Registerdaten.
- Keine Rechts-, Kredit-, Anlage-, Audit- oder Steuerberatung.

Die Ergebnisse sind nur ein Hilfsmittel fuer menschliche Pruefung und muessen anhand der Originaldokumente, Quellenbedingungen und fachlichen Anforderungen bewertet werden.

## Lokaler Start

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8010
```

Healthcheck:

```bash
curl http://127.0.0.1:8010/api/health
```

Danach im Browser oeffnen:

```text
http://127.0.0.1:8010
```

Feedback, Issues und Gespraeche zu Pilotprojekten sind willkommen.
