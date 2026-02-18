# HTML to Design (html.to.design) – Learnings & Analyse

> **Zweck**: Referenzdokumentation für den Brand Scouter Crawling/Export/Import-Prozess.
> Analysiert am 2026-02-11 auf Basis der offiziellen Dokumentation.

---

## 1. Was ist html.to.design?

Ein Figma-Plugin + Browser-Extension, das **beliebige Websites in voll editierbare Figma-Designs** konvertiert. Zielgruppe: Designer und Entwickler, die Website-Designs reverse-engineeren oder als Ausgangsbasis nutzen wollen.

**Kernversprechen**: HTML/CSS → editierbare Figma-Layer mit Auto-Layout, Styles, Fonts, Bildern.

---

## 2. Erfassungsmethoden (Capture Methods)

| Methode | Beschreibung | Einsatzgebiet |
|---------|-------------|---------------|
| **Web Tab (URL)** | URL im Plugin eingeben → Import | Öffentliche Websites |
| **Browser Extension** | Seite im Chrome öffnen → Extension klicken → Capture | Private/authentifizierte Seiten, bot-geschützte Sites |
| **File Tab** | `.h2d`, `.html`, `.zip`, `.mhtml`, `.eml` hochladen | Lokale Dateien, E-Mails, Archive |
| **Code Editor** | HTML/CSS direkt eintippen/pasten → "Create" | AI-generierter Code, Prototypen |
| **MCP (Model Context Protocol)** | AI-Tool → direkte Figma-Integration | Claude Desktop, Cursor, Lovable |
| **Query Mode** | `Cmd+P` → URL eingeben → sofortiger Import | Schnellzugriff ohne Plugin-UI |
| **Bulk Import** | Liste von URLs pasten → alle gleichzeitig importieren | Ganze Websites (PRO) |

### Relevanz für Brand Scouter
- **Web Tab** = Unser Hauptanwendungsfall (öffentliche Wettbewerber-URLs)
- **Browser Extension** = Workaround für bot-geschützte Sites (Cloudflare etc.)
- **Code Editor** = Potential für AI-generierte Brand-Mockups
- **MCP** = Direkte Claude-zu-Figma Pipeline (zukunftsrelevant!)

---

## 3. Was wird extrahiert? (Extraction Pipeline)

### 3.1 Layer-Hierarchie
- HTML-Struktur wird **1:1 in Figma-Layer-Hierarchie** abgebildet
- Jedes HTML-Element → eigener Figma-Node
- Editierbare Layer (kein Flat-Screenshot!)

### 3.2 Auto-Layout
- CSS **Flexbox/Grid** → Figma Auto-Layout
- Spacing, Padding, Gap werden erkannt
- Alignment wird gemappt
- **Opt-in**: "Auto layout already set up for you, if you want it"

### 3.3 Styles (Farben & Text)
- Lokale **Figma Color Styles** werden aus CSS-Farben generiert
- **Text Styles** (Font, Size, Weight, Line-Height) werden extrahiert
- Display-P3 Farbraum wird unterstützt
- Komplexe Gradients werden übernommen

### 3.4 Fonts
- Font-Erkennung basiert auf **Rendered Fonts** (Chrome DevTools), nicht CSS `font-family`
- Figma nutzt **interne Font-Dateinamen** (technische Identifier)
- Bei fehlenden Fonts: "Download missing fonts"-Button im Plugin
- Figma speichert **Text-Vektor-Pfade** → sichtbar für alle Teammitglieder auch ohne installierte Fonts
- Manuelle Installation für lokale Nutzung nötig

### 3.5 Bilder
- Standard-Bilder werden extrahiert
- **High-Res Detection** (PRO): Erkennt automatisch höher aufgelöste Versionen
- SVGs werden als Fills oder separate Layer importiert
- Bilder können nachträglich per Side-Menu in höherer Qualität re-importiert werden

### 3.6 Interaktive Elemente
- Hover-States → **Figma Components mit Variants**
- Prototyping: Automatisches Linking verbundener Seiten
- Overflow Scroll, Fixed, Sticky → Prototype-Playback

### 3.7 Was NICHT übertragen wird
- ❌ Komplexe CSS-Animationen
- ❌ JavaScript-Interaktivität
- ❌ Custom Fonts (müssen manuell in Figma installiert werden)
- ❌ Dynamisch geladene Inhalte (lazy loading kann unvollständig sein)

---

## 4. Technische Herausforderungen & Workarounds

### 4.1 Bot-geschützte Sites (Cloudflare, CAPTCHAs)
- **Problem**: URL-Import scheitert an Verification-Popups
- **Lösung**: Browser Extension nutzen (operiert im authentifizierten Browser-Kontext)
- **Brand Scouter Relevanz**: Unser Playwright-Scraper hat ähnliche Probleme → Extension-Ansatz evaluieren

### 4.2 Unvollständige Seitenerfassung
- **Problem**: Sites mit dynamischem Scrolling, lazy loading, custom body-height
- **Lösung**: DevTools Device Mode → überdimensionierter Viewport (z.B. 10.000px Höhe)
- **Brand Scouter Relevanz**: Unser Auto-Scroll (300px increments, max 10.000px) adressiert das bereits

### 4.3 Viewport & Responsive Design
- Standard-Mobile: **390px Breite**
- Desktop: **1920px** (Standard)
- Höhe wird automatisch an Content angepasst
- Custom Viewports (PRO)
- **Brand Scouter Relevanz**: Wir nutzen bereits 1920x1080 Viewport

---

## 5. Dateiformate & Austausch

### .h2d Format (proprietär)
- Von der Browser Extension generiert
- Enthält **alle notwendigen Informationen** für die Figma-Rekonstruktion
- Vermutlich: DOM-Struktur + Computed Styles + Assets (base64 oder referenziert)
- Import über File Tab im Figma Plugin

### Unterstützte Upload-Formate
| Format | Beschreibung |
|--------|-------------|
| `.h2d` | Proprietäres html.to.design-Format (Extension-Capture) |
| `.html` / `.htm` | Standard-HTML (externe Ressourcen evtl. nicht verfügbar) |
| `.zip` | Archive mit HTML + CSS + JS + Bildern (max 32MB) |
| `.mhtml` / `.mht` | Single-File Webpage-Format |
| `.eml` / `.emlx` / `.msg` | E-Mail-Dateien |

---

## 6. MCP-Integration (Model Context Protocol)

### Architektur
```
AI-Tool (Claude/Cursor) → MCP Server → html.to.design → Figma
```

### Verfügbare MCP-Tools
- `import-html` – HTML-Code direkt an Figma senden
- `import-url` – URL zur Konvertierung übergeben

### Setup (Claude Desktop)
1. `uv` Package Manager installieren
2. `claude_desktop_config.json` mit MCP-Server konfigurieren
3. App neustarten

### Brand Scouter Relevanz (HOCH!)
- **Direkter Export-Pfad**: Brand Scouter → HTML generieren → MCP → Figma
- Ersetzt manuellen Figma-Import komplett
- Ermöglicht AI-gesteuerte Iteration (Claude generiert Design → Figma → Feedback → Claude)

---

## 7. Learnings für Brand Scouter

### 7.1 Was wir übernehmen können

| html.to.design Feature | Brand Scouter Äquivalent | Status |
|------------------------|--------------------------|--------|
| URL → Asset-Extraktion | `extract_design_assets()` | ✅ Existiert |
| Farb-Extraktion aus CSS | CSS Variables + Computed Styles | ✅ Existiert |
| Font-Erkennung (Rendered Fonts) | Computed Style `fontFamily` | ✅ Existiert |
| Bild-Extraktion | Erste 20 Bilder (filter Tracker) | ✅ Existiert |
| Viewport-Konfiguration (1920px) | Playwright 1920x1080 | ✅ Existiert |
| Auto-Scroll für lazy content | 300px increments | ✅ Existiert |
| Anti-Bot (User Agent Spoofing) | Stealth Mode + UA Override | ✅ Existiert |
| High-Res Image Detection | — | ❌ Nicht vorhanden |
| Auto-Layout-Erkennung | — | ❌ Nicht vorhanden |
| Hover-State Extraction | — | ❌ Nicht vorhanden |
| .h2d-Format Export | — | ❌ Nicht vorhanden |
| MCP Figma Integration | — | ❌ Nicht vorhanden |
| Bulk URL Processing | Concurrent scraping (3 Worker) | ✅ Existiert |

### 7.2 Empfohlene Verbesserungen (priorisiert)

**Priorität 1: MCP-Integration für Figma-Export**
- html.to.design bietet `import-html` und `import-url` via MCP
- Brand Scouter könnte extrahierte Assets als HTML-Seite aufbereiten
- Dann via MCP direkt in Figma importieren
- Eliminiert manuelle Export/Import-Schritte

**Priorität 2: High-Res Image Detection**
- Prüfe ob `srcset` oder `data-src` höhere Auflösungen bieten
- Lade die beste verfügbare Bildqualität herunter
- Relevant für professionelle Marken-Briefings

**Priorität 3: Layout-Struktur erfassen**
- Erkenne Flexbox/Grid-Layouts beim Scraping
- Speichere Layout-Daten (Direction, Gap, Padding) mit
- Ermöglicht bessere Figma-Rekonstruktion

**Priorität 4: .h2d-kompatiblen Export**
- Falls das Format reverse-engineert werden kann
- Ermöglicht direkten Import in html.to.design Plugin
- Alternative: Eigenes HTML generieren → via Code Tab importieren

### 7.3 Quick Wins

1. **HTML-Export generieren**: Brand Scouter erstellt pro Wettbewerber eine HTML-Seite mit extrahierten Assets (Farben als Swatches, Fonts als Previews, Bilder als Grid) → direkt via html.to.design Code Tab importierbar

2. **URL-Liste für Bulk Import**: Die identifizierten Wettbewerber-URLs als Liste exportieren → direkt in html.to.design Bulk Import nutzbar

3. **Claude → Figma Pipeline**: Brand Scouter Briefing → Claude generiert HTML-Mockup → MCP → Figma (komplett automatisiert)

---

## 8. Fazit

html.to.design löst primär das **HTML → Figma** Problem. Brand Scouter löst das **URL → Brand Intelligence** Problem. Die ideale Integration:

```
Brand Scouter (Analyse & Assets)
  → HTML-Aufbereitung (Farben, Fonts, Bilder, Briefing als editierbare Seite)
    → html.to.design MCP / Code Tab
      → Figma (editierbares Design-System)
```

**Stärkster Hebel**: MCP-Integration (`import-html`) für nahtlosen Figma-Export.
