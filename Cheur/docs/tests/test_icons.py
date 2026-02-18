"""
Test-Skript für die Custom Icons
Starte mit: streamlit run test_icons.py
"""
import streamlit as st
from icons import (
    get_loading_spinner, get_success_icon, get_error_icon,
    get_warning_icon, get_info_icon, get_search_icon,
    get_download_icon, get_analytics_icon, get_color_palette_icon,
    get_competitor_icon, get_simple_spinner_html
)

st.set_page_config(page_title="Icon Test", page_icon="🎨", layout="wide")

st.title("🎨 Brand Scouter - Icon Gallery")
st.markdown("Alle Custom Icons basierend auf dem Logo-Design")

# Load simple animations CSS
from pathlib import Path
css_path = Path(__file__).parent / "assets" / "animations" / "simple_animations.css"
if css_path.exists():
    with open(css_path, 'r') as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.divider()

# Status Icons
st.header("1. Status Icons")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("### Success")
    st.markdown(get_success_icon(48), unsafe_allow_html=True)
    st.code("get_success_icon(48)")

with col2:
    st.markdown("### Error")
    st.markdown(get_error_icon(48), unsafe_allow_html=True)
    st.code("get_error_icon(48)")

with col3:
    st.markdown("### Warning")
    st.markdown(get_warning_icon(48), unsafe_allow_html=True)
    st.code("get_warning_icon(48)")

with col4:
    st.markdown("### Info")
    st.markdown(get_info_icon(48), unsafe_allow_html=True)
    st.code("get_info_icon(48)")

st.divider()

# Loading Icons
st.header("2. Loading Icons")
col1, col2 = st.columns(2)

with col1:
    st.markdown("### Loading Spinner (Large)")
    st.markdown(get_loading_spinner(), unsafe_allow_html=True)
    st.code("get_loading_spinner()")

with col2:
    st.markdown("### Simple Spinner (Inline)")
    st.markdown(get_simple_spinner_html(), unsafe_allow_html=True)
    st.code("get_simple_spinner_html()")

st.divider()

# Function Icons
st.header("3. Function Icons")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown("### Search")
    st.markdown(get_search_icon(48), unsafe_allow_html=True)
    st.code("get_search_icon(48)")

with col2:
    st.markdown("### Download")
    st.markdown(get_download_icon(48), unsafe_allow_html=True)
    st.code("get_download_icon(48)")

with col3:
    st.markdown("### Analytics")
    st.markdown(get_analytics_icon(48), unsafe_allow_html=True)
    st.code("get_analytics_icon(48)")

with col4:
    st.markdown("### Colors")
    st.markdown(get_color_palette_icon(48), unsafe_allow_html=True)
    st.code("get_color_palette_icon(48)")

with col5:
    st.markdown("### Competitors")
    st.markdown(get_competitor_icon(48), unsafe_allow_html=True)
    st.code("get_competitor_icon(48)")

st.divider()

# Example Usage
st.header("4. Usage Examples")

# Success Message
st.markdown("### Success Message")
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

st.code('''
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
''')

st.markdown("<br>", unsafe_allow_html=True)

# Error Message
st.markdown("### Error Message")
st.markdown(f"""
<div style="display: flex; align-items: center; gap: 12px; padding: 12px;
            background: rgba(248, 81, 73, 0.1); border-left: 3px solid #F85149;
            border-radius: 6px;">
    {get_error_icon(24)}
    <span style="color: #F85149; font-weight: 500;">
        ✗ Failed to load competitor data
    </span>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Loading State
st.markdown("### Loading State")
st.markdown(f"""
<div style="display: flex; align-items: center; gap: 12px; padding: 16px;
            background: rgba(31, 111, 235, 0.05); border-radius: 8px;">
    {get_simple_spinner_html()}
    <span style="color: #8B949E;">Analyzing competitors...</span>
</div>
""", unsafe_allow_html=True)

st.code('''
st.markdown(f"""
<div style="display: flex; align-items: center; gap: 12px; padding: 16px;
            background: rgba(31, 111, 235, 0.05); border-radius: 8px;">
    {get_simple_spinner_html()}
    <span style="color: #8B949E;">Analyzing competitors...</span>
</div>
""", unsafe_allow_html=True)
''')

st.markdown("<br>", unsafe_allow_html=True)

# Empty State
st.markdown("### Empty State")
st.markdown(f"""
<div class="empty-state" style="padding: 40px; text-align: center;
            background: rgba(31, 111, 235, 0.03); border-radius: 8px;">
    {get_info_icon(64)}
    <h3 style="margin-top: 16px; color: #E6EDF3;">No competitors found</h3>
    <p style="color: #8B949E; margin-top: 8px;">Try adjusting your search criteria</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# Interactive Demo
st.header("5. Interactive Demo")

demo_type = st.selectbox(
    "Choose a notification type:",
    ["Success", "Error", "Warning", "Info", "Loading"]
)

custom_message = st.text_input("Custom message:", "Your custom message here")

if st.button("Show Notification"):
    if demo_type == "Success":
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 12px;
                    background: rgba(63, 185, 80, 0.1); border-left: 3px solid #3FB950;
                    border-radius: 6px;">
            {get_success_icon(24)}
            <span style="color: #3FB950; font-weight: 500;">{custom_message}</span>
        </div>
        """, unsafe_allow_html=True)
    elif demo_type == "Error":
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 12px;
                    background: rgba(248, 81, 73, 0.1); border-left: 3px solid #F85149;
                    border-radius: 6px;">
            {get_error_icon(24)}
            <span style="color: #F85149; font-weight: 500;">{custom_message}</span>
        </div>
        """, unsafe_allow_html=True)
    elif demo_type == "Warning":
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 12px;
                    background: rgba(255, 107, 53, 0.1); border-left: 3px solid #FF6B35;
                    border-radius: 6px;">
            {get_warning_icon(24)}
            <span style="color: #FF6B35; font-weight: 500;">{custom_message}</span>
        </div>
        """, unsafe_allow_html=True)
    elif demo_type == "Info":
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 12px;
                    background: rgba(31, 111, 235, 0.1); border-left: 3px solid #1F6FEB;
                    border-radius: 6px;">
            {get_info_icon(24)}
            <span style="color: #1F6FEB; font-weight: 500;">{custom_message}</span>
        </div>
        """, unsafe_allow_html=True)
    else:  # Loading
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px;
                    background: rgba(31, 111, 235, 0.05); border-radius: 8px;">
            {get_simple_spinner_html()}
            <span style="color: #8B949E;">{custom_message}</span>
        </div>
        """, unsafe_allow_html=True)
