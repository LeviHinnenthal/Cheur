"""
Brand Scouter - Design System & UI Configuration
Zentrale Datei für Design-Tokens, Styles und UI-Konstanten
"""

# --- COLOR PALETTE (Vision Identity System) ---
BRAND_COLORS = {
    # Primary & Accent Colors
    "primary": "#2B76F7",              # Vision Primary Blue (upgraded from #1f6feb)
    "primary_dark": "#1158c7",
    "primary_glow": "rgba(43, 118, 247, 0.2)",  # For box-shadows

    "accent": "#FF7043",               # 🔥 NEW: Orange (consistent with logo!)
    "accent_light": "#FF8A65",         # Lighter orange variant for hover
    "accent_glow": "rgba(255, 112, 67, 0.2)",  # For box-shadows

    # Backgrounds
    "background_light": "#F8FAFC",     # Vision Canvas (cleaner white)
    "background_dark": "#1A1A1A",      # Vision Deep Dark (better readability)
    "surface_light": "#FFFFFF",        # Cards, containers
    "surface_dark": "#161b22",

    # Borders
    "border_light": "#E5E7EB",         # Modernized gray
    "border_dark": "#30363d",

    # Text
    "text_light": "#24292f",
    "text_dark": "#e6edf3",
    "text_muted": "#8b949e",

    # Status Colors
    "success": "#3FB950",
    "error": "#F85149",
    "warning": "#FFA726",
}

# --- TYPOGRAPHY ---
FONTS = {
    "primary": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
    "mono": "'JetBrains Mono', 'Fira Code', 'Courier New', monospace",
}

# --- GEOMETRY (Vision Identity System) ---
GEOMETRY = {
    "radius_button": "12px",     # Upgraded from 6px - modern look
    "radius_input": "12px",      # Upgraded from 6px
    "radius_card": "16px",       # NEW: For cards and containers
    "radius_container": "24px",  # NEW: For large sections
    "radius_round": "50%",       # For circular elements
}

# --- ANIMATION TIMINGS (Vision Identity System) ---
ANIMATION = {
    "transition_fast": "0.15s ease-out",
    "transition_normal": "0.3s ease-out",
    "transition_slow": "0.5s ease-out",
}

# --- LOGO SVG (Vision Identity System Colors) ---
LOGO_SVG = """
<svg width="512" height="512" viewBox="0 0 351 441" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M200.5 211.5C214.341 213.477 245.69 240.7 252.58 252.5C259.967 265.153 264.62 281.842 263.412 300.268C262.09 320.431 251.727 336.69 239.394 347.65C227.39 358.317 211.765 365.5 197.5 365.5H76.5V314.369L107.5 284V334.5H197.5C202.235 334.5 210.833 331.559 218.802 324.478C226.441 317.689 231.801 308.575 232.479 298.238C233.27 286.164 230.172 275.603 225.81 268.131C223.626 264.391 175.5 227 166 224.5C165.783 224.469 151.5 220.684 166 224.5L200.5 211.5Z" fill="#2B76F7"/>
<path d="M179.5 0C245.79 0 309.071 38.7586 324.099 103.495C331.727 136.358 322.513 164.436 311.971 183.693C307.978 190.986 303.733 197.138 299.988 201.983C300.224 202.208 300.465 202.433 300.705 202.664C308.3 209.958 318.154 220.661 327.055 234.264C344.889 261.52 359.557 301.662 342.582 348.756C325.874 395.107 291.868 418.31 262.816 429.684C248.361 435.343 234.989 438.154 225.226 439.561C220.326 440.266 216.285 440.625 213.406 440.809C211.966 440.9 210.813 440.948 209.983 440.973C209.569 440.985 209.234 440.992 208.985 440.996C208.861 440.998 208.758 440.998 208.677 440.999C208.637 440.999 208.602 441 208.572 441H208.515C208.507 440.999 208.5 440.866 208.5 425.5V441H0V389.5L31 357.5V410H208.453C208.459 410 208.485 410 208.532 409.999C208.626 409.998 208.801 409.995 209.052 409.987C209.554 409.972 210.362 409.94 211.438 409.871C213.594 409.734 216.811 409.452 220.805 408.877C228.829 407.721 239.79 405.407 251.515 400.816C274.824 391.691 300.568 373.893 313.418 338.244C326 303.338 315.669 273.48 301.114 251.236C293.82 240.089 285.631 231.167 279.233 225.023C276.051 221.967 273.355 219.641 271.5 218.111C270.574 217.348 269.862 216.786 269.407 216.435C269.18 216.259 269.017 216.137 268.926 216.068C268.902 216.051 268.883 216.036 268.869 216.025L253.6 204.894L267.466 192.129C267.469 192.126 267.472 192.123 267.477 192.119C267.508 192.089 267.578 192.022 267.685 191.919C267.897 191.712 268.253 191.361 268.728 190.87C269.678 189.888 271.099 188.358 272.801 186.331C276.221 182.257 280.686 176.284 284.779 168.807C292.987 153.814 299.273 133.642 293.901 110.505C282.929 63.2415 235.21 31 179.5 31H31V263.307L98.2871 192.799L121.5 225.023L0 348.756V0H15.5V15.5C15.5 0.217343 15.4992 0.00300489 15.5 0H179.5Z" fill="#2B76F7"/>
<path d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z" fill="#FF7043"/>
</svg>
"""

# --- APP METADATA ---
APP_CONFIG = {
    "title": "Brand Scouter",
    "subtitle": "Automatisierte Markenanalyse mit KI-gestütztem Wettbewerbs-Screening",
    "description": """
    Brand Scouter identifiziert automatisch Ihre Wettbewerber, extrahiert Design-Assets
    (Farben, Fonts, Bilder) und generiert strategische Marken-Briefings mittels Claude AI.
    """,
    "icon": "🎯",  # Fallback if SVG not used
    "favicon": "favicon.svg",  # Path to favicon file
    "version": "2.0",
    "default_api_key": "",
    "default_model": "claude-sonnet-4-5-20250929",
}

# --- HELPER FUNCTIONS ---
def get_logo_html(size: int = 32, primary_color: str = None, accent_color: str = None) -> str:
    """
    Gibt das Logo als HTML-ready SVG zurück

    Args:
        size: Gewünschte Größe in Pixeln (Standard: 32)
        primary_color: Optional - Ersetzt die primäre Farbe #2B76F7 (B-Logo)
        accent_color: Optional - Ersetzt die Akzentfarbe #FF7043 (Radar-Punkt)
    """
    svg = LOGO_SVG.replace('width="512"', f'width="{size}"')
    svg = svg.replace('height="512"', f'height="{size}"')

    # Optional: Farben anpassen
    if primary_color:
        svg = svg.replace('#2B76F7', primary_color)
    if accent_color:
        svg = svg.replace('#FF7043', accent_color)

    return svg

def get_theme_css(dark_mode: bool) -> str:
    """Generiert Theme-spezifisches CSS mit Vision Identity System"""
    if dark_mode:
        return f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            /* === GLOBAL STYLES === */
            .stApp {{
                background: linear-gradient(135deg, {BRAND_COLORS['background_dark']} 0%, #1a1f35 100%);
                color: {BRAND_COLORS['text_dark']};
                font-family: {FONTS['primary']};
            }}

            /* === SIDEBAR === */
            [data-testid="stSidebar"] {{
                background-color: {BRAND_COLORS['surface_dark']};
                border-right: 1px solid {BRAND_COLORS['border_dark']};
            }}

            [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
            [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {{
                color: {BRAND_COLORS['accent']} !important;
            }}

            /* === BUTTONS (Vision Identity System) === */
            .stButton button {{
                background: linear-gradient(135deg, {BRAND_COLORS['primary']} 0%, {BRAND_COLORS['primary_dark']} 100%);
                color: white;
                border: none;
                border-radius: {GEOMETRY['radius_button']};
                font-weight: 600;
                padding: 12px 24px;
                transition: {ANIMATION['transition_normal']};
            }}

            .stButton button:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 12px {BRAND_COLORS['primary_glow']};
            }}

            .stButton button:active {{
                transform: scale(0.95);
            }}

            /* Accent Button (for CTAs) */
            .stButton.accent-button button {{
                background: linear-gradient(135deg, {BRAND_COLORS['accent']} 0%, #E64A19 100%);
            }}

            .stButton.accent-button button:hover {{
                filter: brightness(1.1);
                box-shadow: 0 4px 12px {BRAND_COLORS['accent_glow']};
            }}

            /* === INPUTS (Vision Identity System) === */
            input, textarea, .stTextInput input, .stTextArea textarea {{
                background-color: #0d1117 !important;
                color: {BRAND_COLORS['text_dark']} !important;
                border: 2px solid {BRAND_COLORS['border_dark']} !important;
                border-radius: {GEOMETRY['radius_input']} !important;
                padding: 16px !important;
                transition: {ANIMATION['transition_normal']};
            }}

            input::placeholder, textarea::placeholder {{
                color: #6e7681 !important;
                opacity: 1;
            }}

            /* Standard Focus */
            input:focus, textarea:focus {{
                border-color: {BRAND_COLORS['primary']} !important;
                box-shadow: 0 0 0 3px {BRAND_COLORS['primary_glow']} !important;
                outline: none !important;
            }}

            /* Security Focus (API-Key Inputs) */
            .api-key-input input:focus,
            input[type="password"]:focus {{
                border-color: {BRAND_COLORS['accent']} !important;
                box-shadow: 0 0 0 3px {BRAND_COLORS['accent_glow']} !important;
            }}

            /* === CARDS & CONTAINERS === */
            .competitor-card {{
                background: {BRAND_COLORS['surface_dark']};
                border: 1px solid {BRAND_COLORS['border_dark']};
                border-radius: {GEOMETRY['radius_card']};
                padding: 24px;
                transition: {ANIMATION['transition_normal']};
            }}

            .competitor-card:hover {{
                transform: translateY(-4px);
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3),
                            0 10px 10px -5px rgba(0, 0, 0, 0.1);
            }}

            /* === TABS === */
            .stTabs [data-baseweb="tab-list"] {{
                background-color: {BRAND_COLORS['surface_dark']};
            }}

            .stTabs [data-baseweb="tab"] {{
                color: {BRAND_COLORS['text_muted']};
            }}

            .stTabs [data-baseweb="tab"][aria-selected="true"] {{
                color: {BRAND_COLORS['accent']};
            }}

            /* === METRICS === */
            [data-testid="stMetricValue"] {{
                color: {BRAND_COLORS['accent']};
            }}

            /* === LAYOUT === */
            .block-container {{
                max-width: 1200px !important;
                padding-left: 2rem !important;
                padding-right: 2rem !important;
            }}

            /* === CHECKBOXES (Round) === */
            .stCheckbox > label > div[data-testid="stCheckbox"] {{
                border-radius: {GEOMETRY['radius_round']} !important;
            }}

            .stCheckbox > label > div[data-testid="stCheckbox"] > div {{
                border-radius: {GEOMETRY['radius_round']} !important;
            }}

            .stCheckbox > label > div[data-checked="true"] {{
                background-color: {BRAND_COLORS['primary']} !important;
                border-color: {BRAND_COLORS['primary']} !important;
            }}

            /* === BADGES === */
            .fit-badge {{
                display: inline-block;
                padding: 6px 12px;
                border-radius: {GEOMETRY['radius_button']};
                font-weight: 600;
                font-size: 14px;
                text-align: center;
            }}

            /* === STATUS INDICATORS === */
            .status-indicator {{
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 16px;
                background: rgba(255, 112, 67, 0.1);
                border-radius: {GEOMETRY['radius_button']};
                border-left: 4px solid {BRAND_COLORS['accent']};
            }}

            .status-indicator.processing {{
                animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
            }}

            @keyframes pulse {{
                0%, 100% {{ opacity: 1; }}
                50% {{ opacity: 0.8; }}
            }}

            /* === ANIMATIONS === */
            @keyframes spin {{
                from {{ transform: rotate(0deg); }}
                to {{ transform: rotate(360deg); }}
            }}

            @keyframes ping {{
                75%, 100% {{
                    transform: scale(2);
                    opacity: 0;
                }}
            }}
        </style>
        """
    else:
        return f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            /* === GLOBAL STYLES === */
            .stApp {{
                background: linear-gradient(135deg, {BRAND_COLORS['surface_light']} 0%, {BRAND_COLORS['background_light']} 100%);
                font-family: {FONTS['primary']};
                color: {BRAND_COLORS['text_light']};
            }}

            /* === SIDEBAR === */
            [data-testid="stSidebar"] {{
                background-color: {BRAND_COLORS['surface_light']};
                border-right: 1px solid {BRAND_COLORS['border_light']};
            }}

            [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
            [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {{
                color: {BRAND_COLORS['accent']} !important;
            }}

            /* === BUTTONS (Vision Identity System) === */
            .stButton button {{
                background: linear-gradient(135deg, {BRAND_COLORS['primary']} 0%, {BRAND_COLORS['primary_dark']} 100%);
                color: white;
                border: none;
                border-radius: {GEOMETRY['radius_button']};
                font-weight: 600;
                padding: 12px 24px;
                transition: {ANIMATION['transition_normal']};
            }}

            .stButton button:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 12px {BRAND_COLORS['primary_glow']};
            }}

            .stButton button:active {{
                transform: scale(0.95);
            }}

            /* Accent Button (for CTAs) */
            .stButton.accent-button button {{
                background: linear-gradient(135deg, {BRAND_COLORS['accent']} 0%, #E64A19 100%);
            }}

            .stButton.accent-button button:hover {{
                filter: brightness(1.1);
                box-shadow: 0 4px 12px {BRAND_COLORS['accent_glow']};
            }}

            /* === INPUTS (Vision Identity System) === */
            input, textarea, .stTextInput input, .stTextArea textarea {{
                background-color: {BRAND_COLORS['surface_light']} !important;
                color: {BRAND_COLORS['text_light']} !important;
                border: 2px solid {BRAND_COLORS['border_light']} !important;
                border-radius: {GEOMETRY['radius_input']} !important;
                padding: 16px !important;
                transition: {ANIMATION['transition_normal']};
            }}

            input::placeholder, textarea::placeholder {{
                color: #6e7681 !important;
                opacity: 1;
            }}

            /* Standard Focus */
            input:focus, textarea:focus {{
                border-color: {BRAND_COLORS['primary']} !important;
                box-shadow: 0 0 0 3px {BRAND_COLORS['primary_glow']} !important;
                outline: none !important;
            }}

            /* Security Focus (API-Key Inputs) */
            .api-key-input input:focus,
            input[type="password"]:focus {{
                border-color: {BRAND_COLORS['accent']} !important;
                box-shadow: 0 0 0 3px {BRAND_COLORS['accent_glow']} !important;
            }}

            /* === CARDS & CONTAINERS === */
            .competitor-card {{
                background: {BRAND_COLORS['surface_light']};
                border: 1px solid {BRAND_COLORS['border_light']};
                border-radius: {GEOMETRY['radius_card']};
                padding: 24px;
                transition: {ANIMATION['transition_normal']};
            }}

            .competitor-card:hover {{
                transform: translateY(-4px);
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1),
                            0 10px 10px -5px rgba(0, 0, 0, 0.04);
            }}

            /* === TABS === */
            .stTabs [data-baseweb="tab-list"] {{
                background-color: {BRAND_COLORS['surface_light']};
            }}

            .stTabs [data-baseweb="tab"] {{
                color: {BRAND_COLORS['text_muted']};
            }}

            .stTabs [data-baseweb="tab"][aria-selected="true"] {{
                color: {BRAND_COLORS['accent']};
            }}

            /* === METRICS === */
            [data-testid="stMetricValue"] {{
                color: {BRAND_COLORS['accent']};
            }}

            /* === LAYOUT === */
            .block-container {{
                max-width: 1200px !important;
                padding-left: 2rem !important;
                padding-right: 2rem !important;
            }}

            /* === CHECKBOXES (Round) === */
            .stCheckbox > label > div[data-testid="stCheckbox"] {{
                border-radius: {GEOMETRY['radius_round']} !important;
            }}

            .stCheckbox > label > div[data-testid="stCheckbox"] > div {{
                border-radius: {GEOMETRY['radius_round']} !important;
            }}

            .stCheckbox > label > div[data-checked="true"] {{
                background-color: {BRAND_COLORS['primary']} !important;
                border-color: {BRAND_COLORS['primary']} !important;
            }}

            /* === BADGES === */
            .fit-badge {{
                display: inline-block;
                padding: 6px 12px;
                border-radius: {GEOMETRY['radius_button']};
                font-weight: 600;
                font-size: 14px;
                text-align: center;
            }}

            /* === STATUS INDICATORS === */
            .status-indicator {{
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 16px;
                background: rgba(255, 112, 67, 0.1);
                border-radius: {GEOMETRY['radius_button']};
                border-left: 4px solid {BRAND_COLORS['accent']};
            }}

            .status-indicator.processing {{
                animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
            }}

            @keyframes pulse {{
                0%, 100% {{ opacity: 1; }}
                50% {{ opacity: 0.8; }}
            }}

            /* === ANIMATIONS === */
            @keyframes spin {{
                from {{ transform: rotate(0deg); }}
                to {{ transform: rotate(360deg); }}
            }}

            @keyframes ping {{
                75%, 100% {{
                    transform: scale(2);
                    opacity: 0;
                }}
            }}
        </style>
        """
