"""
Test Script for Splash Screen Animation
Run this to preview the splash screen independently
"""

import streamlit as st
from components.splash_screen import render_splash_screen, reset_splash_flag
from design_config import get_theme_css

# Page config
st.set_page_config(
    page_title="Splash Screen Test",
    page_icon="🎬",
    layout="centered"
)

# Apply dark theme
st.markdown(get_theme_css(dark_mode=True), unsafe_allow_html=True)

# Render splash screen
render_splash_screen(show_skip_button=True, always_show=True)

# Main content (appears after splash)
st.title("🎬 Splash Screen Test")
st.success("✅ Splash screen animation is working!")

st.divider()

st.markdown("""
### Splash Screen Features

**Animation Sequence:**
1. **0.0s - 0.8s**: SVG path tracing (B-logo draws in)
2. **0.6s - 1.4s**: Orange ring glow effect
3. **1.2s - 2.0s**: Brand name letter-by-letter reveal
4. **1.8s - 2.5s**: Fade out transition

**Features:**
- ✅ Shows only on first visit (LocalStorage flag)
- ✅ Skip button appears at 1.0s
- ✅ Responsive design (mobile-friendly)
- ✅ Smooth 60fps animations (CSS-based)
""")

st.divider()

# Test controls
st.subheader("Test Controls")

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Reset Splash Flag", use_container_width=True):
        reset_splash_flag()
        st.success("Flag reset! Refresh the page to see splash again.")

with col2:
    if st.button("🎬 Show Splash Always", use_container_width=True):
        st.markdown("""
        <script>
            localStorage.setItem('brand_scouter_splash_always', 'true');
            window.location.reload();
        </script>
        """, unsafe_allow_html=True)

st.info("💡 **Tip**: The splash screen uses LocalStorage to show only once. Click 'Reset Splash Flag' to see it again.")

# Show current LocalStorage state
st.divider()
st.subheader("LocalStorage State")
st.markdown("""
<script>
    const splashShown = localStorage.getItem('brand_scouter_splash_shown');
    const showAlways = localStorage.getItem('brand_scouter_splash_always');

    document.write(`
        <div style="background: #161b22; padding: 16px; border-radius: 8px; border: 1px solid #30363d; font-family: 'JetBrains Mono', monospace; font-size: 14px;">
            <div style="color: #8b949e;">splash_shown:</div>
            <div style="color: #58a6ff; margin-bottom: 12px;">${splashShown || 'null'}</div>

            <div style="color: #8b949e;">splash_always:</div>
            <div style="color: #58a6ff;">${showAlways || 'null'}</div>
        </div>
    `);
</script>
""", unsafe_allow_html=True)
