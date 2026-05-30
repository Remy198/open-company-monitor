# Open Company Monitor

**Ein local-first MVP fuer quellenorientiertes, rechtlich vorsichtiges Unternehmensmonitoring in Deutschland.**

Open Company Monitor ist ein Open-Source-Starter-Kit fuer die strukturierte Pruefung von Unternehmensdokumenten. Die Demo arbeitet lokal mit Demo-Daten oder nutzerbereitgestellten Dokumenten, extrahiert einfache Unternehmens- und Finanzindikatoren, zeigt Risikosignale, Quellenhinweise und Limitationen transparent an und erzeugt Risk Evidence Packs fuer die menschliche Nachpruefung.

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
- Risk Evidence Packs mit Quelle, extrahiertem Dokumentindikator, Risikosignal, Business Relevance, Confidence, Limitation und empfohlenem menschlichem Pruefschritt.
- JSON- und Markdown-Export fuer das Evidence Pack.
- Nachvollziehbare Quellen- und Limitationen-Hinweise.

## Abgrenzung

- Kein Scraper.
- Kein Schattenregister.
- Kein Umgehen von Logins, Paywalls, Captchas oder Zugriffsbeschraenkungen.
- Keine Massenkopie geschuetzter Registerdaten.
- Keine Rechts-, Kredit-, Anlage-, Audit- oder Steuerberatung.

Die Ergebnisse sind nur ein Hilfsmittel fuer menschliche Pruefung und muessen anhand der Originaldokumente, Quellenbedingungen und fachlichen Anforderungen bewertet werden.

## Use Case: Early Company Risk Screening

Ein Nutzer kann ein Unternehmensdokument hochladen oder Text einfuegen, sofern er das Dokument analysieren darf. Die Demo liefert dann nicht nur eine einfache Risikoampel, sondern ein pruefbares Risk Evidence Pack fuer Restrukturierungsberater, Insolvenzrechtler, Banken und Kreditrisiko-Teams, Legal Departments, Legal Operations, Distressed-M&A-Teams, Unternehmensanalyse und Compliance.

Das Evidence Pack verbindet Quelle, extrahierte Dokumentindikatoren, vorsichtig formulierte Risikosignale, Business Relevance, Confidence, Limitationen und empfohlene menschliche Pruefschritte. Es enthaelt ausserdem `verification_status: unverified_demo_analysis`, `human_review_required: true`, Verification Gaps und fehlende Informationen wie nicht verifizierte offizielle Jahresabschluesse, nicht gepruefte Insolvenzregister, fehlender aktueller Liquiditaetsstatus, nicht gepruefte Registerereignisse und unbekannte Dokumentvollstaendigkeit.

Der Use Case bleibt local-first und demo-basiert: keine externen Datenquellen, keine produktiven Register-Scraper, keine echten Unternehmensdaten, keine Secrets und keine Rechts-, Kredit- oder Anlageberatung. Gruen bezieht sich nur auf das bereitgestellte Demo-Dokument; externe Quellen wurden nicht geprueft.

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
