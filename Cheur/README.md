# 🎯 Brand Scouter

Automatisierte Markenanalyse mit KI-gestütztem Wettbewerbs-Screening.

Brand Scouter identifiziert automatisch Ihre Wettbewerber, extrahiert Design-Assets (Farben, Fonts, Bilder) und generiert strategische Marken-Briefings mittels Claude AI.

## 🚀 Quick Start

### 1. Virtual Environment aktivieren
```bash
venv\Scripts\activate
```

### 2. Dependencies installieren
```bash
pip install -r requirements.txt.txt
```

### 3. Playwright Browser installieren
```bash
playwright install chromium
```

### 4. App starten
```bash
streamlit run brand_scouter.py
```

Die App öffnet sich automatisch unter `http://localhost:8501`

## 📁 Projekt-Struktur

```
Cheur/
├── brand_scouter.py          # Hauptapplikation
├── design_config.py          # Design-System & Theming
├── icons.py                  # Custom SVG Icons
├── favicon.svg               # App-Favicon
│
├── export_figma.py           # Figma Export
├── export_miro.py            # Miro Board Export
├── export_ppt.py             # PowerPoint Export
│
├── requirements.txt.txt      # Python Dependencies
├── CLAUDE.md                 # Claude Code Instructions
├── start-dev.bat             # Windows Start-Skript
│
├── assets/                   # Statische Assets
│   └── animations/           # CSS Animationen
│
├── components/               # UI-Komponenten
│   ├── empty_state.py
│   ├── loading_states.py
│   └── splash_screen.py
│
├── projects/                 # Generierte Analysen
│   └── ProjectName_DATE/
│
├── docs/                     # Dokumentation & Tests
│   ├── implementation/       # Implementierungs-Docs
│   ├── tests/                # Test-Dateien
│   └── archives/             # Archivierte Dateien
│
├── .streamlit/               # Streamlit Config
└── venv/                     # Python Environment
```

## 🎨 Features

- **🤖 KI-gestützte Analyse** - Claude AI identifiziert Wettbewerber und Branche
- **🎨 Design-Extraktion** - Automatisches Scraping von Farben, Fonts, Bildern
- **📊 Brand Universe** - Interaktive Visualisierung im HSV-Farbraum
- **📝 Strategische Briefings** - KI-generierte Markenanalysen
- **⚡ Concurrent Scraping** - Bis zu 3x schnellere Verarbeitung
- **🎯 Fit-Score-System** - Intelligente Wettbewerber-Bewertung

## 🛠️ Technologie

- **Frontend**: Streamlit (Python)
- **AI**: Anthropic Claude 4.5 Sonnet
- **Scraping**: Playwright (Headless Browser)
- **Visualisierung**: HSV-basierte Color Maps
- **Design**: Custom SVG Icons, CSS Animations

## 📚 Dokumentation

Ausführliche Dokumentation findest du im `/docs` Ordner:
- [Architektur](docs/implementation/ARCHITECTURE.md)
- [Technische Dokumentation](docs/implementation/TECHNICAL_DOCUMENTATION.md)
- [Icon-System](docs/implementation/ICONS_README.md)

## 🔧 Konfiguration

### API Keys
Der Claude API Key ist in `design_config.py` konfiguriert. Du kannst auch deinen eigenen Key in der UI eingeben.

### Modell-Auswahl
Standard: `claude-sonnet-4-5-20250929` (optimale Balance aus Qualität und Geschwindigkeit)

### Performance
- **Concurrent Scraping**: Automatisch aktiv ab 3+ Wettbewerbern
- **Max Workers**: 3 parallele Browser-Instanzen

## 📦 Dependencies

- `streamlit` - Web UI Framework
- `playwright` - Web Scraping
- `beautifulsoup4` - HTML Parsing
- `anthropic` - Claude AI SDK (optional)
- `requests` - HTTP Client
- `pillow` - Bildverarbeitung
- `scikit-learn` - Color Clustering
- `numpy` - Numerische Operationen

## 🎯 Workflow

1. **Briefing eingeben** - Beschreibe dein Projekt/Unternehmen
2. **Referenz-URL** - Gib deine Website an (optional)
3. **KI-Analyse** - Claude identifiziert Branche & Wettbewerber
4. **Auswahl** - Wähle relevante Wettbewerber aus (min. 3)
5. **Scraping** - Automatische Extraktion der Design-Assets
6. **Analyse** - KI-generierte strategische Briefings
7. **Export** - Ergebnisse als Markdown, Figma, Miro

## 🐛 Troubleshooting

### Playwright Fehler
```bash
playwright install chromium
```

### Import Fehler
```bash
pip install -r requirements.txt.txt
```

### Performance-Probleme
Reduziere die Anzahl der Wettbewerber oder deaktiviere Concurrent Scraping in der Config.

## 📄 Lizenz

Internes Tool - Alle Rechte vorbehalten

## 👨‍💻 Entwicklung

Entwickelt mit Claude Code (claude.ai/code)

---

**Version**: 2.0
**Letztes Update**: Februar 2026
