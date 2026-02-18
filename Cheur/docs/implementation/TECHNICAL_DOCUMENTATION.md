# Technical Documentation - Brand Scouter
**Zentrale technische Dokumentation für Architektur, Implementierung & Erweiterungen**

*Version: 2.0*
*Stand: 09.02.2025*

---

## 📚 Inhaltsverzeichnis

1. [Projekt-Übersicht](#projekt-übersicht)
2. [Architektur](#architektur)
3. [Core Components](#core-components)
4. [API-Integration](#api-integration)
5. [Datenfluss](#datenfluss)
6. [Web Scraping Strategy](#web-scraping-strategy)
7. [Color Analysis Pipeline](#color-analysis-pipeline)
8. [Enhancement 1 - Erweiterungen](#enhancement-1---erweiterungen)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

---

## 📋 Projekt-Übersicht

**Brand Scouter** ist ein automatisiertes Tool zur Wettbewerbsanalyse im Branding-Bereich.

### Kernfunktionen:
- 🔍 **KI-gestützte Wettbewerber-Identifikation** (Claude AI)
- 🌐 **Automatisches Web-Scraping** (Playwright)
- 🎨 **Design-Asset-Extraktion** (Farben, Fonts, Bilder, Logos)
- 📊 **Strategische Marken-Briefings** (AI-generiert)
- 📈 **Visuelle Wettbewerbskarten** (HSV-basierte Brand Universe)

### Tech Stack:
| Komponente | Technologie | Version |
|------------|-------------|---------|
| **Backend** | Python | 3.9+ |
| **UI Framework** | Streamlit | 1.40+ |
| **Web Scraping** | Playwright | 1.49+ |
| **AI Provider** | Anthropic Claude | API v1 |
| **ML/Data Science** | scikit-learn, numpy | latest |
| **Color Processing** | Pillow, colorsys | latest |
| **Document Parsing** | pypdf, python-docx | latest |

---

## 🏗 Architektur

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI Layer                      │
│  (Input, Competitor Selection, Results Display)             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   BrandScouter Core Class                   │
│  ┌────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │ Market Analyzer│  │ Asset Extractor │  │ AI Briefing  │ │
│  │   (Claude AI)  │  │  (Playwright)   │  │  Generator   │ │
│  └────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    External Services                        │
│  ┌──────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │ Claude API   │  │ Playwright      │  │ File System   │  │
│  │ (REST)       │  │ (Chromium)      │  │ (Projects/)   │  │
│  └──────────────┘  └─────────────────┘  └───────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Project Structure

```
Cheur/
├── brand_scouter.py           # Main application file
├── design_config.py           # UI theme & design tokens
├── CLAUDE.md                  # Project instructions for AI
├── ENHANCEMENT_1_PLAN.md      # Enhancement roadmap
├── TECHNICAL_DOCUMENTATION.md # This file
├── requirements.txt.txt       # Python dependencies
├── projects/                  # Output directory
│   └── ProjectName_TIMESTAMP/
│       ├── data/
│       │   └── CompetitorName/
│       │       ├── assets/         # (reserved)
│       │       ├── images/         # Downloaded images
│       │       ├── briefing.md     # AI-generated analysis
│       │       └── logo.png        # Extracted logo
│       └── system_audit.md         # Performance report
└── venv/                      # Virtual environment
```

---

## 🧩 Core Components

### 1. BrandScouter Class

**Location:** `brand_scouter.py:37-915`

```python
class BrandScouter:
    """
    Main logic engine for automated brand research.
    Uses exclusively Anthropic Claude (Cloud via REST API).
    """
```

#### Key Methods:

| Method | Beschreibung | Input | Output |
|--------|--------------|-------|--------|
| `__init__()` | Initialisierung | project_name, briefing, ref_url, model, api_key | BrandScouter instance |
| `analyze_market_environment()` | Identifiziert Branche + Wettbewerber | - | `{"branche": str, "competitors": list}` |
| `suggest_competitors_with_fit_scores()` | Erweiterte Wettbewerber-Analyse | max_competitors | `{"branche": str, "competitors": [{name, url, fit_score, reasoning}]}` |
| `extract_design_assets()` | Web-Scraping | brand_obj | Updates `self.competitor_data` |
| `create_strategic_briefing()` | AI-Analyse | brand_name | Schreibt `briefing.md` |
| `create_audit_report()` | Performance-Report | - | Schreibt `system_audit.md` |
| `generate_brand_universe_html()` | Visualisierung | - | HTML string (HSV color map) |

---

### 2. AI Integration (`ask_ai`)

**Location:** `brand_scouter.py:119-189`

#### API Call Flow:

```python
def ask_ai(self, system_prompt, user_prompt, json_mode=False):
    # 1. Build headers
    headers = {
        "x-api-key": self.api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    # 2. Dynamic token limit based on model
    token_limits = {
        "claude-opus-4-5": 8192,
        "claude-sonnet-4-5": 8192,
        "claude-3-5-sonnet": 8192,
        # ...
    }

    # 3. JSON Mode Prompt Engineering
    if json_mode:
        system_prompt += " WICHTIG: Antworte AUSSCHLIESSLICH mit validem JSON."

    # 4. POST to Anthropic API
    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        json=payload,
        headers=headers
    )

    # 5. Parse & Return
    content = response_data['content'][0]['text']
    return json.loads(content) if json_mode else content
```

#### Supported Models (Default: `claude-sonnet-4-5-20250929`):
- ⚡ **Sonnet 4.5**: Best balance (8192 tokens)
- 🎯 **Opus 4.5/4.6**: Premium quality (8192 tokens)
- 💨 **Haiku 4.5**: Fast & efficient (8192 tokens)

---

### 3. Web Scraping (`extract_design_assets`)

**Location:** `brand_scouter.py:418-643`

#### Playwright Configuration:

```python
browser = p.chromium.launch(
    headless=True,
    args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
)

context = browser.new_context(
    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    viewport={"width": 1920, "height": 1080}
)

# Anti-Detection
context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
```

#### Auto-Scroll for Lazy-Loading:

```javascript
await new Promise((resolve) => {
    var totalHeight = 0;
    var distance = 300;
    var timer = setInterval(() => {
        var scrollHeight = document.body.scrollHeight;
        window.scrollBy(0, distance);
        totalHeight += distance;
        if(totalHeight >= scrollHeight || totalHeight > 10000){
            clearInterval(timer);
            resolve();
        }
    }, 100);
});
```

#### Color Extraction Strategy (5 Stufen):

| Stufe | Selektoren | Gewicht | Begründung |
|-------|-----------|---------|------------|
| 1 | CSS Variables (`--color-*`, `--brand-*`) | 10 | Design System Tokens |
| 2 | `.brand`, `#brand`, `.primary` | 5 | Explizite Brand-Classes |
| 3 | `button`, `.btn`, `.cta` | 3 | Call-to-Action Farben |
| 4 | `h1`, `h2`, `header`, `nav` | 2 | Struktur-Elemente |
| 5 | `body`, `a`, `p`, `footer` | 1 | Basis-Farben |

---

## 🎨 Color Analysis Pipeline

### 1. Extraktion (Stufe 1-5)
→ Raw Colors: `['#1a2b3c', '#ff5733', ...]` (typisch 50-150 Farben)

### 2. Filterung (`_filter_brand_colors`)

**Location:** `brand_scouter.py:925-1038`

```python
def _filter_brand_colors(self, color_list, color_weights):
    # STUFE 1: Basis-Filter
    if v < 0.10 or v > 0.95:  # Near-black/white
        continue
    if s < 0.05:  # Pure grays
        continue

    # STUFE 2: k-Means Clustering (HSV-Raum)
    # - Reduziert ähnliche Farben auf Cluster-Repräsentanten
    # - Dynamische Cluster-Anzahl: min(colors/3, 12)

    # STUFE 3: Finale Selektion (Top 6-8)
    # - Scoring: weight * saturation * (1 - abs(value - 0.6))
    # - Diversität: Stelle sicher, dass Dark/Light/Neutral vertreten sind

    return final_colors  # 6-8 strategische Brand Colors
```

### 3. Visualisierung (`generate_brand_universe_html`)

**Location:** `brand_scouter.py:1065-1205`

#### HSV → Polar Coordinates:

```python
# Dominant Brand Color ermitteln
h, s, v = self._hex_to_hsv(hex_code)

# Position berechnen (Polar)
radius_percent = 15 + (s * 30)  # 15-45% Radius
angle_rad = h * 2 * math.pi      # 0-360° → Radians

# Kartesische Koordinaten (Canvas 100% × 100%)
left_pos = 50 + (radius_percent * math.sin(angle_rad))
top_pos = 50 - (radius_percent * math.cos(angle_rad))
```

#### Interpretation:
- **Winkel (Hue)**: Farbton (0° = Rot, 120° = Grün, 240° = Blau)
- **Radius (Saturation)**: Intensität (Mitte = entsättigt, außen = satt)
- **Größe (implizit Value)**: Nicht visualisiert, fließt in Filterung ein

---

## 🔄 Datenfluss

### End-to-End Flow:

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant BrandScouter
    participant Claude API
    participant Playwright
    participant FileSystem

    User->>Streamlit: Input (Briefing + URL)
    Streamlit->>BrandScouter: initialize()

    BrandScouter->>Playwright: Extract URL context
    Playwright-->>BrandScouter: Page content

    BrandScouter->>Claude API: analyze_market_environment()
    Claude API-->>BrandScouter: {branche, competitors[]}

    loop For each competitor
        BrandScouter->>Playwright: Scrape website
        Playwright-->>BrandScouter: {colors, fonts, images}

        BrandScouter->>FileSystem: Save assets

        BrandScouter->>Claude API: create_strategic_briefing()
        Claude API-->>BrandScouter: Markdown briefing

        BrandScouter->>FileSystem: Save briefing.md
    end

    BrandScouter->>FileSystem: create_audit_report()
    BrandScouter-->>Streamlit: Results ready
    Streamlit-->>User: Display UI (Tabs, Charts)
```

---

## 🔧 Enhancement 1 - Erweiterungen

### Geplante Features (siehe `ENHANCEMENT_1_PLAN.md`):

#### Arbeitspaket 1: Core UX
- [ ] Demo-Modus (#1007)
- [ ] Kurzbeschreibungen (#1005)
- [ ] Referenzkarte (#1022)

#### Arbeitspaket 2: Rich Media
- [ ] Icon-Extraktion (#1013)
- [ ] Video-Analyse (#1014)
- [ ] Alternative Scraping-Methoden (#1012)

#### Arbeitspaket 3: Export APIs
- [ ] Figma-Export (#1011)
- [ ] Miro-Board (#1010)
- [ ] PowerPoint-Integration (#1015)

#### Arbeitspaket 4: History Layer
- [ ] SQLite-basierte History (#1006)
- [ ] Change Detection (#1008)
- [ ] AI Loop-Feedback (#1023)

#### Arbeitspaket 5: Advanced Features
- [ ] Login-System (#1001)
- [ ] Docspace/LightTable (#1009)
- [ ] ROI-Rechner (#1018)
- [ ] Cloud Hosting (#1019)

---

## 🚀 Deployment

### Lokale Entwicklung:

```bash
# 1. Virtual Environment aktivieren
venv\Scripts\activate

# 2. Dependencies installieren
pip install -r requirements.txt.txt

# 3. Playwright Browsers
playwright install chromium

# 4. Streamlit starten
streamlit run brand_scouter.py
```

### Production Deployment:

#### Option 1: Streamlit Cloud
```bash
# Voraussetzungen:
# - GitHub Repo (public/private)
# - streamlit.io Account

# Deploy:
1. Repo zu Streamlit Cloud verbinden
2. Main file: brand_scouter.py
3. Python version: 3.9+
4. Secrets: API_KEY (Anthropic)
```

#### Option 2: AWS Elastic Beanstalk
```bash
# Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt.txt requirements.txt
RUN pip install -r requirements.txt
RUN playwright install chromium
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "brand_scouter.py", "--server.port=8501"]
```

---

## 🐛 Troubleshooting

### Häufige Probleme:

#### 1. SSL-Fehler beim Scraping

**Symptom:** `SSL: CERTIFICATE_VERIFY_FAILED`

**Lösung:**
```python
# In extract_design_assets() (Zeile 436)
context = browser.new_context(
    user_agent="...",
    viewport={"width": 1920, "height": 1080},
    ignore_https_errors=True  # ← Hinzufügen
)
```

#### 2. JSON Parse Error (Claude API)

**Symptom:** `JSONDecodeError: Expecting value: line 1 column 1`

**Ursache:** Claude gibt Markdown-Code-Fence zurück (````json ... ````)

**Lösung:** Bereits implementiert in `ask_ai()` (Zeile 178):
```python
clean_json = content.replace('```json', '').replace('```', '').strip()
```

#### 3. Keine Farben extrahiert (<5 Farben)

**Symptom:** Brand zeigt nur 2-3 Farben

**Mögliche Ursachen:**
- **SSL-Fehler** → Siehe #1
- **Minimalistische Website** (z.B. Startups mit wenig CSS)
- **JavaScript-Heavy Site** → Playwright wartet nicht lange genug

**Lösung:**
```python
# Erhöhe wait_until timeout (Zeile 444)
page.goto(url, wait_until="networkidle", timeout=60000)  # statt "domcontentloaded"
```

#### 4. Windows Asyncio Fehler

**Symptom:** `RuntimeError: Event loop is closed`

**Lösung:** Bereits implementiert (Zeile 17-18):
```python
if os.name == 'nt':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
```

---

## 📊 Performance Benchmarks

### Typische Laufzeiten:

| Operation | Dauer | Bemerkung |
|-----------|-------|-----------|
| Market Analysis (5 Competitors) | 15-20s | Claude API Call |
| Scraping pro Brand | 30-60s | Playwright + Scroll + Images |
| Strategic Briefing pro Brand | 5-10s | Claude API Call |
| **Total (5 Competitors)** | **~5-8 Min** | Ohne Fehler |

### Optimierungspotenziale:

1. **Parallel Scraping**: `asyncio.gather()` für mehrere Brands gleichzeitig
2. **Image Caching**: Vermeide Re-Download bei gleichem Run
3. **Faster Model**: Haiku statt Sonnet (Trade-off: Qualität ↓, Speed ↑)

---

## 📝 Changelog

### Version 2.0 (aktuell)
- ✅ Fit-Score System (50-100%)
- ✅ k-Means Color Clustering
- ✅ Brand Universe Visualization (HSV)
- ✅ System Audit Report mit ML-Feedback
- ✅ PDF/DOCX Upload Support
- ✅ Dark Mode UI

### Version 1.0 (Initial)
- ✅ Basic Competitor Identification
- ✅ Playwright Scraping
- ✅ Claude AI Integration
- ✅ Color/Font Extraction
- ✅ Markdown Briefings

---

## 🔮 Roadmap

### Q1 2025
- [ ] Arbeitspaket 1: Core UX (Demo-Modus, Referenzkarte)
- [ ] Arbeitspaket 2: Rich Media (Icons, Videos)

### Q2 2025
- [ ] Arbeitspaket 3: Export APIs (Figma, Miro, PPT)
- [ ] Arbeitspaket 4: History Layer

### Q3 2025 (Optional)
- [ ] Arbeitspaket 5: Advanced Features (Login, Cloud Hosting)

---

## 📞 Support & Kontakt

**Dokumentation:**
- `CLAUDE.md` - AI Instructions
- `ENHANCEMENT_1_PLAN.md` - Feature Roadmap
- `TECHNICAL_DOCUMENTATION.md` - Diese Datei

**Code Issues:**
- Check `system_audit.md` in jedem Project-Ordner
- Review Trace Log für Fehleranalyse

**AI Model Issues:**
- Test mit anderem Modell (Haiku/Opus)
- Prüfe API Key Limits (Rate Limiting)

---

*Dokumentation gepflegt von: Claude Sonnet 4.5*
*Letzte Aktualisierung: 09.02.2025*
*Version: 2.0*
