# Vision Identity System: UI & Interaction Specification

**Version:** 1.0
**Ziel:** Universelle Design-Regeln für konsistente Implementierung über alle Systeme hinweg

---

## 1. Core Design Tokens

### 1.1 Farbpalette (Semantic Colors)

Diese Farben definieren die Hierarchie und das Feedback des Systems.

| Token Name | Hex-Wert | Verwendung | Kontext |
|------------|----------|------------|---------|
| **Primary Blue** | `#2B76F7` | Hauptaktionen, Primärbuttons, Aktive States | Vertrauen, Technik |
| **Accent Orange** | `#FF7043` | Akzente, Loading-Spinner, Sicherheits-Fokus | Energie, Warnung, Aufmerksamkeit |
| **Deep Dark** | `#1A1A1A` | Fließtext, Code-Hintergründe, Sekundärbuttons | Kontrast, Lesbarkeit |
| **Canvas** | `#F8FAFC` | Globaler Hintergrund | Sauberkeit |
| **Surface** | `#FFFFFF` | Karten, Container, Inputs | Ebene 1 |

### 1.2 Geometrie & Formsprache

- **Border-Radius (Standard):** `12px` für Buttons und Inputs
- **Border-Radius (Medium):** `16px` für Cards
- **Border-Radius (Large):** `32px - 40px` für Container-Module
- **Design-Merkmal:** Starke, geometrische Linien kombiniert mit präzisen Kreisen (vom Logo abgeleitet)

---

## 2. Component Specifications

### 2.1 Buttons (Interaktive Elemente)

#### A. Primary Button

**Aussehen:**
- Hintergrund: `Primary Blue (#2B76F7)`
- Text: `White`
- Border-Radius: `12px`
- Typografie: Bold, Sans-Serif

**Hover-Effekt:**
```css
.primary-button:hover {
  background: /* leichte Abdunklung/Sättigung von Primary Blue */;
  box-shadow: 0 4px 12px rgba(43, 118, 247, 0.2);
  transform: translateY(-2px);
  transition: all 0.3s ease-out;
}
```

**Click/Active:**
```css
.primary-button:active {
  transform: scale(0.95);
}
```

#### B. Accent Button

**Aussehen:**
- Hintergrund: `Accent Orange (#FF7043)`
- Text: `White`
- **Verwendung:** Spezielle CTAs, die sofort ins Auge springen müssen (z.B. "Jetzt kaufen", "Alarm")

**Hover:**
```css
.accent-button:hover {
  filter: brightness(1.1);
}
```

#### C. Loading State (Button)

**Verhalten:**
- Text wird ausgeblendet oder durch "Verarbeitung..." ersetzt
- **Icon:** Der "Brand Circle" (siehe Assets) dreht sich (`animate-spin`) oder pulsiert
- **Farbe des Loaders:** Zwingend `Accent Orange` auf dunklem oder weißem Grund

---

### 2.2 Input Fields (Eingabefelder)

#### A. Standard State

```css
.input-field {
  background: #FFFFFF;
  border: 2px solid #F1F3F5; /* sehr helles Grau */
  padding: 16px; /* großzügig */
  border-radius: 12px;
}
```

#### B. Focus State (Kontext-sensitiv)

**Standard-Fokus:**
```css
.input-field:focus {
  border-color: #2B76F7; /* Primary Blue */
  box-shadow: 0 0 0 3px rgba(43, 118, 247, 0.1); /* blauer Glow */
}
```

**Security-Fokus** (Passwort, API-Key):
```css
.input-field.security:focus {
  border-color: #FF7043; /* Accent Orange */
  box-shadow: 0 0 0 3px rgba(255, 112, 67, 0.1);
}

/* Micro-Interaction: Pulsierender oranger Punkt am rechten Rand */
.input-field.security:focus::after {
  content: '';
  position: absolute;
  right: 12px;
  width: 8px;
  height: 8px;
  background: #FF7043;
  border-radius: 50%;
  animation: ping 1.5s cubic-bezier(0, 0, 0.2, 1) infinite;
}
```

---

### 2.3 Cards & Container (Hover-Effekte)

#### Ghost Pattern Interaction

**Initial State:**
```css
.card {
  background: #FFFFFF;
  border: 1px solid #E5E7EB; /* leichter grauer Rahmen */
  border-radius: 16px;
  transition: all 0.3s ease-out;
}

.card-icon {
  background: rgba(43, 118, 247, 0.1); /* 10% Deckkraft der Icon-Farbe */
}
```

**Hover State:**
```css
.card:hover {
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1),
              0 10px 10px -5px rgba(0, 0, 0, 0.04); /* shadow-2xl */
  transform: translateY(-4px);
}

/* Background-Reveal: Logo-Wasserzeichen in Ecke */
.card:hover::before {
  content: '';
  position: absolute;
  top: -50px;
  right: -50px;
  width: 200px;
  height: 200px;
  background: url('logo.svg') no-repeat;
  opacity: 0.05; /* sehr geringe Deckkraft */
  transition: opacity 0.3s ease-out;
}

/* CTA fährt von links herein */
.card:hover .card-cta {
  transform: translateX(0);
  opacity: 1;
}

.card-cta {
  transform: translateX(-20px);
  opacity: 0;
  transition: all 0.3s ease-out;
}
```

---

## 3. Brand Assets (SVG Geometry)

Für korrekte Darstellung in anderen Systemen (z.B. Streamlit `st.markdown` mit SVG oder Canvas-Rendering).

**ViewBox:** `0 0 351 441`

### Pfad 1: Inneres Element (Unten)
```svg
<path d="M200.5 211.5C214.341 213.477 245.69 240.7 252.58 252.5C259.967 265.153 264.62 281.842 263.412 300.268C262.09 320.431 251.727 336.69 239.394 347.65C227.39 358.317 211.765 365.5 197.5 365.5H76.5V314.369L107.5 284V334.5H197.5C202.235 334.5 210.833 331.559 218.802 324.478C226.441 317.689 231.801 308.575 232.479 298.238C233.27 286.164 230.172 275.603 225.81 268.131C223.626 264.391 175.5 227 166 224.5C165.783 224.469 151.5 220.684 166 224.5L200.5 211.5Z" fill="#2B76F7"/>
```

### Pfad 2: Äußere Hülle ("B")
```svg
<path d="M179.5 0C245.79 0 309.071 38.7586 324.099 103.495C331.727 136.358 322.513 164.436 311.971 183.693C307.978 190.986 303.733 197.138 299.988 201.983C300.224 202.208 300.465 202.433 300.705 202.664C308.3 209.958 318.154 220.661 327.055 234.264C344.889 261.52 359.557 301.662 342.582 348.756C325.874 395.107 291.868 418.31 262.816 429.684C248.361 435.343 234.989 438.154 225.226 439.561C220.326 440.266 216.285 440.625 213.406 440.809C211.966 440.9 210.813 440.948 209.983 440.973C209.569 440.985 209.234 440.992 208.985 440.996C208.861 440.998 208.758 440.998 208.677 440.999C208.637 440.999 208.602 441 208.572 441H208.515C208.507 440.999 208.5 440.866 208.5 425.5V441H0V389.5L31 357.5V410H208.453C208.459 410 208.485 410 208.532 409.999C208.626 409.998 208.801 409.995 209.052 409.987C209.554 409.972 210.362 409.94 211.438 409.871C213.594 409.734 216.811 409.452 220.805 408.877C228.829 407.721 239.79 405.407 251.515 400.816C274.824 391.691 300.568 373.893 313.418 338.244C326 303.338 315.669 273.48 301.114 251.236C293.82 240.089 285.631 231.167 279.233 225.023C276.051 221.967 273.355 219.641 271.5 218.111C270.574 217.348 269.862 216.786 269.407 216.435C269.18 216.259 269.017 216.137 268.926 216.068C268.902 216.051 268.883 216.036 268.869 216.025L253.6 204.894L267.466 192.129C267.469 192.126 267.472 192.123 267.477 192.119C267.508 192.089 267.578 192.022 267.685 191.919C267.897 191.712 268.253 191.361 268.728 190.87C269.678 189.888 271.099 188.358 272.801 186.331C276.221 182.257 280.686 176.284 284.779 168.807C292.987 153.814 299.273 133.642 293.901 110.505C282.929 63.2415 235.21 31 179.5 31H31V263.307L98.2871 192.799L121.5 225.023L0 348.756V0H15.5V15.5C15.5 0.217343 15.4992 0.00300489 15.5 0H179.5Z" fill="#2B76F7"/>
```

### Pfad 3: Der Kreis (Akzent) - **Zentrales Animationselement**
```svg
<path d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z" fill="#FF7043"/>
```

---

## 4. Animation Guidelines

### 4.1 Status-Indikator (Oranger Kreis)

Der orangefarbene Kreis (Pfad 3) wird als alleinstehendes Element für Status-Anzeigen verwendet:

**System Online:**
```css
.status-indicator.online {
  fill: #3FB950; /* grün */
  opacity: 1;
}

.status-indicator.online {
  fill: #FF7043; /* orange */
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
```

**Verarbeitung:**
```css
.status-indicator.processing {
  fill: #FF7043;
  animation: spin 1s linear infinite;
}

/* Alternative: "Atmung" */
.status-indicator.processing-alt {
  fill: #FF7043;
  animation: breathe 2s ease-in-out infinite;
}

@keyframes breathe {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}
```

### 4.2 Übergänge

**Regel:** Alle Hover-Effekte müssen "smooth" sein.

```css
.interactive-element {
  transition: all 0.3s ease-out;
}
```

**Keine harten Schnitte erlaubt!**

### 4.3 Active States

Interaktive Elemente müssen "klickbar" wirken:

```css
.clickable:active {
  transform: scale(0.95);
}

/* Alternative für subtilere Interaktionen */
.clickable-subtle:active {
  transform: scale(0.98);
}
```

---

## 5. Implementation Checklist

### ✅ Must-Have (Phase 1)
- [ ] Primary Blue (#2B76F7) für Hauptaktionen
- [ ] Accent Orange (#FF7043) für Loader & CTAs
- [ ] Border-Radius: 12px (Buttons), 16px (Cards)
- [ ] Hover-Effekte mit `translateY(-2px)` und Box-Shadow
- [ ] Active-States mit `scale(0.95)`
- [ ] Orange Loader-Animation für Loading-States

### 🎯 Should-Have (Phase 2)
- [ ] Security Focus-State mit orangem Glow
- [ ] Ghost Pattern für Cards (Wasserzeichen-Effekt)
- [ ] CTA Slide-In Animation (`translateX`)
- [ ] Status-Indikator mit orangem Kreis

### 💎 Nice-to-Have (Phase 3)
- [ ] Micro-Interactions (pulsierende Punkte)
- [ ] Erweiterte Hover-States mit Logo-Reveals
- [ ] Komplexe Animationen für Übergänge

---

## 6. Design Principles

1. **Geometrische Präzision:** Klare Linien und perfekte Kreise dominieren das Design
2. **Vertrauen durch Blau:** Primary Blue vermittelt Professionalität und Technik
3. **Aufmerksamkeit durch Orange:** Akzente setzen Fokus auf wichtige Aktionen
4. **Smooth Transitions:** Keine harten Schnitte - alles bewegt sich flüssig
5. **Haptisches Feedback:** Jede Interaktion gibt visuelles Feedback (Scale, Transform)

---

## 7. Compatibility Notes

### Streamlit-spezifische Implementierung

Da Brand Scouter auf Streamlit basiert, beachte:

- **CSS Injection:** Verwende `st.markdown()` mit `unsafe_allow_html=True`
- **SVG Assets:** Inline-SVG für Logo und Icons
- **Animation Limits:** Streamlit re-rendert häufig - vermeide CSS-Animationen, die State abhängig sind
- **Focus States:** Streamlit-Komponenten haben eigene Focus-Handling - überschreibe mit `!important`

### Beispiel: Primary Button in Streamlit
```python
st.markdown("""
<style>
.stButton > button {
    background: #2B76F7 !important;
    color: white !important;
    border-radius: 12px !important;
    padding: 12px 24px !important;
    font-weight: 600 !important;
    border: none !important;
    transition: all 0.3s ease-out !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 12px rgba(43, 118, 247, 0.2) !important;
}

.stButton > button:active {
    transform: scale(0.95) !important;
}
</style>
""", unsafe_allow_html=True)
```

---

**Letzte Aktualisierung:** 2026-02-10
