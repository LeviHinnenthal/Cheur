# Brand Scouter - Custom Icons

Einfache, performante SVG-Icons basierend auf dem Logo-Design.
Alle Icons verwenden die Brand-Farben: Blau (#1F6FEB) und Orange (#FF6B35).

## 🎨 Verfügbare Icons

### Status-Icons

```python
from icons import get_success_icon, get_error_icon, get_warning_icon, get_info_icon

# Erfolg (grün)
st.markdown(get_success_icon(24), unsafe_allow_html=True)

# Fehler (rot)
st.markdown(get_error_icon(24), unsafe_allow_html=True)

# Warnung (orange)
st.markdown(get_warning_icon(24), unsafe_allow_html=True)

# Info (blau)
st.markdown(get_info_icon(24), unsafe_allow_html=True)
```

### Loading-Icons

```python
from icons import get_loading_spinner, get_simple_spinner_html

# Großer Spinner (48x48)
st.markdown(get_loading_spinner(), unsafe_allow_html=True)

# Kleiner Inline-Spinner (24x24)
st.markdown(get_simple_spinner_html(), unsafe_allow_html=True)
```

### Funktions-Icons

```python
from icons import (
    get_search_icon,
    get_download_icon,
    get_analytics_icon,
    get_color_palette_icon,
    get_competitor_icon
)

# Suche/Target-Icon
st.markdown(get_search_icon(24), unsafe_allow_html=True)

# Download-Icon
st.markdown(get_download_icon(24), unsafe_allow_html=True)

# Analytics-Icon (Balken + Target)
st.markdown(get_analytics_icon(24), unsafe_allow_html=True)

# Farbpalette-Icon
st.markdown(get_color_palette_icon(24), unsafe_allow_html=True)

# Wettbewerber-Icon (mehrere Targets)
st.markdown(get_competitor_icon(24), unsafe_allow_html=True)
```

## 📦 Icon-Container

Für ein einheitliches Styling können Icons in Container gepackt werden:

```python
from icons import wrap_icon_with_container, get_success_icon

icon_svg = get_success_icon(24)
container = wrap_icon_with_container(
    icon_svg,
    background_color="#161B22",
    padding="12px",
    border_radius="8px"
)
st.markdown(container, unsafe_allow_html=True)
```

## 🎯 Design-Prinzipien

1. **Logo-basiert**: Alle Icons nutzen das Kreis/Target-Motiv des Logos
2. **Farb-konsistent**: Primärfarbe Blau (#1F6FEB), Akzentfarbe Orange (#FF6B35)
3. **Performance**: Reine SVGs, keine JavaScript-Animationen
4. **Skalierbar**: Alle Icons akzeptieren einen `size`-Parameter
5. **Einfach**: Nur CSS-basierte Animationen (spin, pulse)

## 🚀 Performance

- **Keine JavaScript-Dependencies**: Alle Animationen sind reine CSS
- **Inline-SVGs**: Keine zusätzlichen HTTP-Requests
- **GPU-beschleunigt**: `will-change` und `transform` für smoother Animationen
- **Minimale CSS**: Nur ~100 Zeilen essentieller Code

## 🔄 Migration von alten Animationen

### Vorher (komplex)
```python
# Alte, aufwendige Animationen
from components.loading_states import pulse_loader, radar_scanner
with pulse_loader("Loading..."):
    # ...
```

### Nachher (einfach)
```python
# Neue, performante Icons
from icons import get_simple_spinner_html
st.markdown(f"""
<div style="display: flex; gap: 12px;">
    {get_simple_spinner_html()}
    <span>Loading...</span>
</div>
""", unsafe_allow_html=True)
```

## 📊 Icon-Übersicht

| Icon | Verwendung | Farbe |
|------|-----------|-------|
| `get_loading_spinner()` | Große Loading-States | Blau + Orange |
| `get_simple_spinner_html()` | Inline-Loading | Blau |
| `get_success_icon()` | Erfolgs-Meldungen | Grün (#3FB950) |
| `get_error_icon()` | Fehler-Meldungen | Rot (#F85149) |
| `get_warning_icon()` | Warnungen | Orange (#FF6B35) |
| `get_info_icon()` | Informationen | Blau (#1F6FEB) |
| `get_search_icon()` | Suche/Targeting | Blau + Orange |
| `get_download_icon()` | Downloads | Blau + Orange |
| `get_analytics_icon()` | Daten/Analysen | Blau + Orange |
| `get_color_palette_icon()` | Farben | Multi-Color |
| `get_competitor_icon()` | Wettbewerber | Blau + Orange |

## ✨ Beispiele

### Loading-State mit Icon
```python
container = st.empty()
container.markdown(f"""
<div style="display: flex; align-items: center; gap: 12px; padding: 16px;">
    {get_simple_spinner_html()}
    <span>Analyzing competitors...</span>
</div>
""", unsafe_allow_html=True)

# ... do work ...
container.empty()
```

### Success-Message mit Icon
```python
st.markdown(f"""
<div style="display: flex; align-items: center; gap: 12px; padding: 12px;
            background: rgba(63, 185, 80, 0.1); border-left: 3px solid #3FB950;
            border-radius: 6px;">
    {get_success_icon(24)}
    <span style="color: #3FB950; font-weight: 500;">
        ✓ Analysis completed successfully!
    </span>
</div>
""", unsafe_allow_html=True)
```

### Empty State mit Icon
```python
st.markdown(f"""
<div class="empty-state" style="padding: 40px; text-align: center;">
    {get_info_icon(48)}
    <h3 style="margin-top: 16px;">No competitors found</h3>
    <p style="color: #8B949E;">Try adjusting your search criteria</p>
</div>
""", unsafe_allow_html=True)
```
