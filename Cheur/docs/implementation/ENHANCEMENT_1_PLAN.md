# Enhancement 1 - Implementierungsplan
**Brand Scouter - Erweiterungen & Optimierungen**

*Stand: 09.02.2025*
*Version: 1.0*

---

## 📊 Status-Übersicht Enhancement 1

### ✅ Bereits implementiert (7/24)
- **#1002** - Quelldefinitions-URL (ref_url)
- **#1003** - Main Case Ausführung (BrandScouter Workflow)
- **#1004** - Identifikationslogik Wettbewerber (suggest_competitors_with_fit_scores)
- **#1017** - Unternehmensähnlichkeit (Fit-Score System: 50-100%)
- **#1020** - Farbkarten (generate_palette_view, generate_brand_universe_html)
- **#1023** - Reporting Anpassung (system_audit.md vorhanden)
- **#1024** - Technische Dokumentation (CLAUDE.md, Code-Kommentare)

### ⚠️ Teilweise implementiert (3/24)
- **#1005** - Ansicht spezifische Vergleichsobjekte (Briefings vorhanden, Kurzbeschreibung fehlt)
- **#1012** - Crawling & Sichtung (Playwright vorhanden, alternative Methoden fehlen)
- **#1016** - Wettbewerbsrecherche (AI-gestützt, Vorabanalyse fehlt)

### ❌ Nicht implementiert (14/24)
- **#1001** - Login-Funktionalität
- **#1006** - History-Layer
- **#1007** - Demo-Modus
- **#1008** - Highlight Mockups
- **#1009** - Docspace (LightTable)
- **#1010** - Miro-API
- **#1011** - Figma-API
- **#1013** - Asset-Type: Icons
- **#1014** - Asset-Type: Video
- **#1015** - Asset-Integration PPT
- **#1018** - ROI-Berechnung
- **#1019** - Vorbereitung Teilen/Vertesting
- **#1021** - Entscheidungsmodell
- **#1022** - Referenzkarte Auftraggeber

---

## 🎯 Priorisierte Arbeitspakete

Die Arbeitspakete sind nach **Impact**, **technischen Abhängigkeiten** und **Business Value** priorisiert.

---

### 📦 **Arbeitspaket 1: Core UX & Usability Improvements**
**Priorität:** 🔴 HOCH
**Dauer:** ~3-5 Tage
**Business Value:** Sofortige Verbesserung der Benutzererfahrung

#### Tickets:
- **#1007** - Demo-Modus mit vorausgefüllten Datenbereichen
- **#1005** - Ansicht spezifische Vergleichsobjekte - Kurzbeschreibungen verbessern
- **#1022** - Referenzkarte Auftraggeber (Eigene Brand in Visualisierung)

#### Technische Details:
```python
# #1007 - Demo-Modus
DEMO_BRIEFINGS = {
    "Tech Startup": {
        "briefing": "Innovative SaaS-Plattform für KI-gestützte Datenanalyse...",
        "ref_url": "https://example-saas.com",
        "industry": "Software as a Service"
    },
    # ... weitere Demo-Szenarien
}

# #1005 - Kurzbeschreibungen
# Erweitere competitor_data um "summary" Feld (max 200 Zeichen)
# AI generiert: "3-Satz-Zusammenfassung der Markenpositionierung"

# #1022 - Referenzkarte
# Füge ref_url als eigener Datenpunkt in Brand Universe hinzu
# Marker: Größerer Punkt mit Stern-Symbol
```

#### Erfolgskriterien:
- ✅ Demo-Modus: 3-5 vorkonfigurierte Szenarien, 1-Klick-Start
- ✅ Kurzbeschreibung: Unter jedem Wettbewerber-Tab sichtbar (200 Zeichen)
- ✅ Referenzkarte: Eigene Marke in Brand Universe Map visuell hervorgehoben

---

### 📦 **Arbeitspaket 2: Asset Extraction - Rich Media**
**Priorität:** 🟡 MITTEL
**Dauer:** ~4-6 Tage
**Business Value:** Vollständigere Wettbewerbsanalyse

#### Tickets:
- **#1013** - Asset-Type: Icons aufnehmen
- **#1014** - Asset-Type: Video analysieren
- **#1012** - Crawling & Sichtung (alternative Methoden testen)

#### Technische Details:
```python
# #1013 - Icons
# Playwright: Suche nach <link rel="icon">, <svg>, .icon-classes
# Speichere in: brand_folder/assets/icons/
# Clustering: Gruppiere Icons nach Farbe/Stil (k-Means)

# #1014 - Video
# Extraktion: <video>, YouTube/Vimeo iframes
# Metadaten: Dauer, Auflösung, Thumbnail-URL
# AI-Analyse: "Beschreibe den visuellen Stil der ersten 3 Sekunden"

# #1012 - Alternative Scraping
# Fallback: BeautifulSoup für statische Sites
# API-Check: Prüfe ob öffentliche API vorhanden (robots.txt, /api/*)
# Backup: WebArchive (archive.org) falls Live-Site nicht erreichbar
```

#### Erfolgskriterien:
- ✅ Icons: Favicon + mind. 5 weitere Icons pro Brand (wenn vorhanden)
- ✅ Video: Erster Hero-Video erkannt, Thumbnail gespeichert
- ✅ Crawling: 2 Fallback-Methoden implementiert (BS4 + API-Check)

---

### 📦 **Arbeitspaket 3: Export & Integration APIs**
**Priorität:** 🟡 MITTEL
**Dauer:** ~5-7 Tage
**Business Value:** Workflow-Integration in bestehende Tools

#### Tickets:
- **#1011** - Figma-API für Export und Handover
- **#1010** - Miro-API für Handover (Template)
- **#1015** - Asset-Integration PPT (automatisiert)

#### Technische Details:
```python
# #1011 - Figma Export
# POST https://api.figma.com/v1/files
# Struktur: Pro Wettbewerber = Frame mit Colors, Fonts, Images
# Berechtigung: OAuth2 + Figma Personal Access Token

# #1010 - Miro Board
# Template: "Brand Scouter Board" (Sticky Notes für jeden Competitor)
# API: POST https://api.miro.com/v2/boards
# Auto-Layout: Spalten für Competitors, Zeilen für Assets

# #1015 - PowerPoint
# python-pptx Library
# Template: brand_scouter_template.pptx
# Auto-Fill: Titel, Farben (als Swatches), Top 3 Bilder
```

#### Erfolgskriterien:
- ✅ Figma: 1-Klick-Export generiert Figma-File-URL
- ✅ Miro: Board mit allen Competitors, shareable Link
- ✅ PPT: .pptx Download mit 1 Slide pro Competitor

---

### 📦 **Arbeitspaket 4: History & Tracking Layer**
**Priorität:** 🟢 NIEDRIG
**Dauer:** ~3-4 Tage
**Business Value:** Langfristige Projekt-Management-Verbesserung

#### Tickets:
- **#1006** - Anlage History-Layer (Tracking von Studien)
- **#1008** - Highlight Mockups bei neuen Änderungen
- **#1023** - Reporting Anpassung (Loop-Feedback in Claude)

#### Technische Details:
```python
# #1006 - History Layer
# SQLite DB: history.db
# Schema:
#   - projects (id, name, timestamp, ref_url)
#   - runs (id, project_id, timestamp, model, competitors_count)
#   - competitors (id, run_id, name, url, data_snapshot)
# UI: Sidebar → "📚 Projekt-Historie" → Dropdown mit früheren Runs

# #1008 - Change Detection
# Vergleich: current_run.colors vs last_run.colors (diff)
# Highlight: Neue Farben = 🆕 Badge, geänderte Fonts = ⚡️
# Speicherung: JSON-Diff in history.db

# #1023 - AI Loop Feedback
# Nach jedem Run: "Was lief gut? Was könnte verbessert werden?"
# Claude analysiert: system_audit.md → Generiert Verbesserungsvorschläge
# UI: "💡 KI-Optimierungshinweise" in System Audit Tab
```

#### Erfolgskriterien:
- ✅ History: Zugriff auf letzte 10 Projekt-Runs
- ✅ Change Detection: Diff-View zwischen 2 Runs
- ✅ AI Feedback: 3-5 konkrete Verbesserungsvorschläge nach jedem Run

---

### 📦 **Arbeitspaket 5: Advanced Features (Optional)**
**Priorität:** 🔵 SEHR NIEDRIG
**Dauer:** ~10-15 Tage
**Business Value:** Nice-to-Have für Power-User

#### Tickets:
- **#1001** - Login-Funktionalität (Multi-User)
- **#1009** - Docspace (LightTable) Applikation
- **#1016** - Wettbewerbsrecherche & Trends (Pre-Analysis)
- **#1018** - ROI-Berechnung (Proof of Concept)
- **#1019** - Vorbereitung Teilen/Vertesting (Cloud-Hosting)
- **#1021** - Entscheidungsmodell (Staging)

#### Technische Details:
```python
# #1001 - Login
# Streamlit Authenticator (YAML-basiert)
# User Roles: Admin, Analyst, Viewer
# Session Management: st.session_state["user"]

# #1009 - Docspace
# Eigene Webapp: Flask/FastAPI
# Tabellenansicht aller Competitors + Inline-Editing
# Export: CSV, JSON, Excel

# #1016 - Pre-Analysis
# Vor Scraping: Sammle Trend-Keywords (Google Trends API)
# AI fragt: "Welche 5 Trends sind in [Branche] gerade relevant?"
# Einbindung: Trend-Score pro Competitor (Fit zu aktuellen Trends)

# #1018 - ROI
# Input: Zeit-Ersparnis (Stunden), Kosten pro Stunde
# Formel: ROI = (Zeitersparnis * Stundensatz) - Tool-Kosten
# UI: Rechner-Widget in Sidebar

# #1019 - Cloud Hosting
# Deployment: Streamlit Cloud / AWS Elastic Beanstalk
# Sharing: Generiere Share-Link (Read-Only Mode)
# Auth: Temporäre Token (24h gültig)

# #1021 - Entscheidungsmodell
# Staging Layer: Vor Finalisierung → Nutzer reviewed AI-Vorschläge
# UI: "✓ Approve" / "✗ Reject" für jeden Competitor
# Nur approved → geht in finale Analyse
```

#### Erfolgskriterien:
- ✅ Login: Funktionierende User-Verwaltung (mind. 3 Test-User)
- ✅ Docspace: Separate Webapp läuft parallel zu Streamlit
- ✅ Pre-Analysis: Trend-Score wird berechnet und angezeigt
- ✅ ROI-Rechner: Widget zeigt Zeitersparnis in €
- ✅ Cloud Hosting: Tool ist via URL erreichbar (Testumgebung)
- ✅ Entscheidungsmodell: Approve/Reject Flow funktioniert

---

## 📈 Empfohlene Reihenfolge

```mermaid
graph TD
    A[Arbeitspaket 1: Core UX] --> B[Arbeitspaket 2: Rich Media]
    B --> C[Arbeitspaket 3: Export APIs]
    A --> D[Arbeitspaket 4: History Layer]
    C --> E[Arbeitspaket 5: Advanced Features]
    D --> E
```

### Begründung:
1. **Paket 1 zuerst**: Schnelle Wins, verbessert sofort die User Experience
2. **Paket 2 & 3 parallel möglich**: Unabhängige Features
3. **Paket 4**: Benötigt stabile Basis aus Paket 1
4. **Paket 5**: Nur wenn Business Case klar ist

---

## ⚠️ Technische Abhängigkeiten

| Feature | Abhängig von | Blocker |
|---------|--------------|---------|
| #1008 (Highlight) | #1006 (History) | Benötigt vorherige Runs zum Vergleich |
| #1023 (Loop Feedback) | #1006 (History) | Analysiert vergangene Audit-Reports |
| #1015 (PPT Export) | #1013, #1014 (Assets) | Mehr Assets = bessere PPT |
| #1019 (Cloud Hosting) | #1001 (Login) | Multi-User benötigt Auth |
| #1021 (Staging) | #1006 (History) | Speichert Approve/Reject-Status |

---

## 📋 Nächste Schritte

1. **Freigabe**: Diesen Plan vom Product Owner reviewen lassen
2. **Paket-Bestätigung**: Jedes Arbeitspaket einzeln bestätigen
3. **Sprint Planning**: Paket 1 in 2-Wochen-Sprint einplanen
4. **Tech Stack Review**: Neue Dependencies prüfen (z.B. python-pptx, miro-sdk)
5. **Prototyping**: Paket 1 & 2 parallel als Proof-of-Concept

---

## 🔄 Review & Anpassung

**Dieser Plan ist ein Living Document.**

- Änderungen nach jedem abgeschlossenen Paket
- Priorisierung kann sich basierend auf User-Feedback ändern
- Neue Tickets aus Enhancement 2 können integriert werden

---

*Erstellt von: Claude Sonnet 4.5*
*Letzte Aktualisierung: 09.02.2025*
