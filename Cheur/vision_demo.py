"""
Vision Identity System - Demo & Testing
Zeigt alle implementierten Features des Vision Identity Systems
"""

import streamlit as st
from design_config import (
    APP_CONFIG, get_theme_css, get_logo_html,
    BRAND_COLORS, GEOMETRY, ANIMATION
)
from icons import (
    get_loading_spinner, get_success_icon, get_error_icon,
    get_warning_icon, get_info_icon, get_search_icon,
    get_status_indicator, get_competitor_icon, get_analytics_icon
)

# Page Config
st.set_page_config(
    page_title="Vision Identity Demo",
    page_icon="🎨",
    layout="wide"
)

# Apply Theme
st.markdown(get_theme_css(dark_mode=True), unsafe_allow_html=True)

# Header
col1, col2 = st.columns([1, 10])
with col1:
    st.markdown(get_logo_html(size=64), unsafe_allow_html=True)
with col2:
    st.title("🎨 Vision Identity System Demo")
    st.caption("Alle implementierten Features aus Phase 1 & Phase 2")

st.divider()

# === SECTION 1: COLOR PALETTE ===
st.header("1. Farbpalette")
st.write("Neue Vision Identity System Farben")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div style="background: {BRAND_COLORS['primary']}; padding: 20px; border-radius: {GEOMETRY['radius_card']}; text-align: center;">
        <h3 style="color: white; margin: 0;">Primary Blue</h3>
        <p style="color: rgba(255,255,255,0.8); margin: 0;">{BRAND_COLORS['primary']}</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background: {BRAND_COLORS['accent']}; padding: 20px; border-radius: {GEOMETRY['radius_card']}; text-align: center;">
        <h3 style="color: white; margin: 0;">Accent Orange</h3>
        <p style="color: rgba(255,255,255,0.8); margin: 0;">{BRAND_COLORS['accent']}</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style="background: {BRAND_COLORS['success']}; padding: 20px; border-radius: {GEOMETRY['radius_card']}; text-align: center;">
        <h3 style="color: white; margin: 0;">Success Green</h3>
        <p style="color: rgba(255,255,255,0.8); margin: 0;">{BRAND_COLORS['success']}</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# === SECTION 2: BUTTONS ===
st.header("2. Buttons mit Hover-Effekten")
st.write("Hover über die Buttons für Animation (translateY + Box-Shadow)")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Primary Button")
    if st.button("🎯 Standard Button", key="btn1"):
        st.success("Button geklickt! (scale(0.95) beim Klick)")

with col2:
    st.subheader("Accent Button (CTA)")
    st.markdown('<div class="accent-button">', unsafe_allow_html=True)
    if st.button("🚀 Call-to-Action", key="btn2"):
        st.success("Orange Accent Button geklickt!")
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.subheader("Disabled State")
    st.button("❌ Deaktiviert", disabled=True, key="btn3")

st.divider()

# === SECTION 3: INPUTS ===
st.header("3. Input Focus-States")
st.write("Verschiedene Focus-States für unterschiedliche Input-Typen")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Standard Focus (Blau)")
    st.text_input(
        "Standard Input",
        placeholder="Fokussiere mich - blauer Glow",
        key="input1"
    )
    st.text_area(
        "Textarea",
        placeholder="Mehrzeiliger Text",
        key="textarea1"
    )

with col2:
    st.subheader("Security Focus (Orange)")
    st.markdown('<div class="api-key-input">', unsafe_allow_html=True)
    st.text_input(
        "🔐 API Key",
        type="password",
        placeholder="Fokussiere mich - oranger Glow!",
        key="input2",
        help="API-Keys bekommen einen orangenen Focus-State"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    st.text_input(
        "🔒 Passwort",
        type="password",
        placeholder="Auch orange Focus",
        key="input3"
    )

st.divider()

# === SECTION 4: LOADING STATES ===
st.header("4. Loading-States")
st.write("Orange Spinner (rotierender Kreis aus dem Logo)")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Rotierender Spinner")
    st.markdown(get_loading_spinner(48), unsafe_allow_html=True)

with col2:
    st.subheader("Status: Processing")
    st.markdown(
        get_status_indicator("Analysiere Daten...", "processing"),
        unsafe_allow_html=True
    )

with col3:
    st.subheader("Status: Pulse")
    st.markdown(
        get_status_indicator("Warte auf Antwort", "pulse"),
        unsafe_allow_html=True
    )

st.divider()

# === SECTION 5: CARDS ===
st.header("5. Cards mit Hover-Effekten")
st.write("Hover über die Cards - sie heben sich mit Transform & Shadow")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="competitor-card">
        {get_competitor_icon(32)}
        <h3 style="color: {BRAND_COLORS['accent']}; margin-top: 12px;">Nike</h3>
        <p style="color: {BRAND_COLORS['text_muted']};">Primärfarbe: #000000</p>
        <p style="color: {BRAND_COLORS['text_muted']};">Schriftart: Futura Bold</p>
        <div style="margin-top: 16px;">
            <span style="background: {BRAND_COLORS['success']}; color: white; padding: 4px 8px; border-radius: {GEOMETRY['radius_button']}; font-size: 12px; font-weight: 600;">
                Fit: 95%
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="competitor-card">
        {get_analytics_icon(32)}
        <h3 style="color: {BRAND_COLORS['accent']}; margin-top: 12px;">Adidas</h3>
        <p style="color: {BRAND_COLORS['text_muted']};">Primärfarbe: #000000</p>
        <p style="color: {BRAND_COLORS['text_muted']};">Schriftart: Adineu Bold</p>
        <div style="margin-top: 16px;">
            <span style="background: {BRAND_COLORS['warning']}; color: white; padding: 4px 8px; border-radius: {GEOMETRY['radius_button']}; font-size: 12px; font-weight: 600;">
                Fit: 78%
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="competitor-card">
        {get_search_icon(32)}
        <h3 style="color: {BRAND_COLORS['accent']}; margin-top: 12px;">Puma</h3>
        <p style="color: {BRAND_COLORS['text_muted']};">Primärfarbe: #000000</p>
        <p style="color: {BRAND_COLORS['text_muted']};">Schriftart: Din Bold</p>
        <div style="margin-top: 16px;">
            <span style="background: {BRAND_COLORS['error']}; color: white; padding: 4px 8px; border-radius: {GEOMETRY['radius_button']}; font-size: 12px; font-weight: 600;">
                Fit: 62%
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# === SECTION 6: NOTIFICATIONS ===
st.header("6. Toast-Notifications")
st.write("Alle Notification-Typen mit Vision-Farben")

# Import ToastNotification from brand_scouter (or recreate inline)
class ToastNotification:
    @staticmethod
    def success(msg, title=None):
        icon_html = get_success_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(63, 185, 80, 0.1);
                    border-left: 4px solid #3FB950; border-radius: 12px;">
            {icon_html}
            <span style="color: #3FB950; font-weight: 600;">{title if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def error(msg, title=None):
        icon_html = get_error_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(248, 81, 73, 0.1);
                    border-left: 4px solid #F85149; border-radius: 12px;">
            {icon_html}
            <span style="color: #F85149; font-weight: 600;">{title if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def warning(msg, title=None):
        icon_html = get_warning_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(255, 112, 67, 0.1);
                    border-left: 4px solid #FF7043; border-radius: 12px;">
            {icon_html}
            <span style="color: #FF7043; font-weight: 600;">{title if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def info(msg, title=None):
        icon_html = get_info_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(43, 118, 247, 0.1);
                    border-left: 4px solid #2B76F7; border-radius: 12px;">
            {icon_html}
            <span style="color: #2B76F7; font-weight: 600;">{title if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    ToastNotification.success("Analyse erfolgreich abgeschlossen!")
    st.write("")
    ToastNotification.error("Fehler beim Laden der Website")

with col2:
    ToastNotification.warning("API-Rate-Limit erreicht")
    st.write("")
    ToastNotification.info("5 Wettbewerber gefunden")

st.divider()

# === SECTION 7: GEOMETRY & ANIMATION ===
st.header("7. Design-Tokens")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Geometrie (Border-Radii)")
    for key, value in GEOMETRY.items():
        st.code(f"{key}: {value}")

with col2:
    st.subheader("Animation-Timings")
    for key, value in ANIMATION.items():
        st.code(f"{key}: {value}")

st.divider()

# === SECTION 8: ICONS ===
st.header("8. Icon-Set")
st.write("Alle Icons mit neuen Vision-Farben")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(get_success_icon(48), unsafe_allow_html=True)
    st.caption("Success")

with col2:
    st.markdown(get_error_icon(48), unsafe_allow_html=True)
    st.caption("Error")

with col3:
    st.markdown(get_warning_icon(48), unsafe_allow_html=True)
    st.caption("Warning")

with col4:
    st.markdown(get_info_icon(48), unsafe_allow_html=True)
    st.caption("Info")

with col5:
    st.markdown(get_search_icon(48), unsafe_allow_html=True)
    st.caption("Search")

st.divider()

# === FOOTER ===
st.success("✅ Vision Identity System vollständig implementiert!")
st.info("📚 Mehr Details: `docs/VISION_IMPLEMENTATION_CHANGELOG.md`")
