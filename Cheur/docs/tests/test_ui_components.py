"""
Test Script for Custom UI Components
Phase 2: Buttons, Dropdowns, Inputs, Cards, Tabs
"""

import streamlit as st
from components.ui_components import (
    button_primary,
    button_secondary,
    button_icon,
    text_input,
    text_area,
    card,
    card_grid,
    tabs,
    badge,
    divider,
    select,
    multiselect,
    tooltip,
    ensure_css_loaded
)
from design_config import get_theme_css

# Page config
st.set_page_config(
    page_title="UI Components Test",
    page_icon="🎨",
    layout="wide"
)

# Apply dark theme
st.markdown(get_theme_css(dark_mode=True), unsafe_allow_html=True)
ensure_css_loaded()

# Header
st.title("🎨 Custom UI Components")
st.markdown("**Phase 2**: Replacing Streamlit's default styling with branded components")

divider()

# === SECTION 1: BUTTONS ===
st.header("1️⃣ Buttons")
st.markdown("Custom buttons with hover effects, states, and animations")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Primary Button")
    if button_primary("Start Analysis", icon="🚀"):
        st.success("Primary button clicked!")

    st.write("")
    if button_primary("Full Width", full_width=True):
        st.info("Full width button!")

with col2:
    st.subheader("Secondary Button")
    if button_secondary("View Details", icon="👁️"):
        st.success("Secondary button clicked!")

    st.write("")
    if button_secondary("Disabled", disabled=True):
        pass

with col3:
    st.subheader("Icon Button")
    if button_icon("⚙️", tooltip="Settings"):
        st.success("Icon button clicked!")

    st.write("")
    if button_icon("🔄", tooltip="Refresh"):
        st.info("Refresh triggered!")

divider()

# === SECTION 2: INPUT FIELDS ===
st.header("2️⃣ Input Fields")
st.markdown("Custom inputs with validation states and helper text")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Text Input")

    name = text_input(
        label="Project Name",
        placeholder="Enter project name...",
        helper="This will be used to identify your project",
        required=True,
        key="project_name"
    )

    email = text_input(
        label="Email Address",
        placeholder="you@example.com",
        helper="Valid email format detected",
        validation_state="success",
        key="email"
    )

    api_key = text_input(
        label="API Key",
        placeholder="sk-ant-api03-...",
        helper="Invalid API key format",
        validation_state="error",
        key="api_key"
    )

with col2:
    st.subheader("Text Area")

    briefing = text_area(
        label="Brand Briefing",
        placeholder="Describe your brand positioning, target audience, and differentiation...",
        helper="Provide at least 100 characters for best results",
        required=True,
        height=200,
        key="briefing"
    )

    if name:
        st.write(f"**Project:** {name}")
    if briefing:
        st.write(f"**Briefing length:** {len(briefing)} characters")

divider()

# === SECTION 3: CARDS ===
st.header("3️⃣ Cards")
st.markdown("Custom cards with headers, footers, and hover effects")

# Single cards
col1, col2 = st.columns(2)

with col1:
    st.subheader("Standard Card")
    card(
        title="Competitor Analysis",
        subtitle="Automated brand research",
        content="Extract design assets, analyze color palettes, and generate strategic insights from competitor websites using Claude AI.",
        icon="🎯",
        footer="Last updated: Today",
        links=[
            {"label": "Learn more", "url": "#"},
            {"label": "Documentation", "url": "#"}
        ]
    )

with col2:
    st.subheader("Interactive Card")
    card(
        title="Market Intelligence",
        subtitle="AI-powered insights",
        content="Identify market trends, competitive positioning, and strategic opportunities with automated analysis.",
        icon="📊",
        footer="3 projects using this",
        interactive=True,
        animate=True
    )

st.write("")

# Card Grid
st.subheader("Card Grid")
cards_data = [
    {
        "title": "Design Assets",
        "subtitle": "Colors & Fonts",
        "content": "Automatically extract brand colors, typography, and visual elements from competitor websites.",
        "icon": "🎨"
    },
    {
        "title": "Strategic Briefings",
        "subtitle": "AI-Generated",
        "content": "Claude analyzes brand positioning and generates comprehensive strategic insights.",
        "icon": "📝"
    },
    {
        "title": "Brand Universe",
        "subtitle": "Visual Mapping",
        "content": "Interactive HSV-based visualization showing competitive positioning in color space.",
        "icon": "🌌"
    }
]

card_grid(cards_data, columns=3)

divider()

# === SECTION 4: TABS ===
st.header("4️⃣ Tabs")
st.markdown("Custom tabs with animated underline indicator")

active_tab = tabs(["Overview", "Analysis", "Results", "Export"])

if active_tab == 0:
    st.markdown("### Overview Tab")
    st.write("This is the overview content. Tabs feature a sliding animated underline that follows the active tab.")

    # Show badges
    st.write("")
    st.markdown("**Status:** " + badge("Active", "success") + " " + badge("Beta", "warning"), unsafe_allow_html=True)

elif active_tab == 1:
    st.markdown("### Analysis Tab")
    st.write("Configure your analysis parameters here.")

    competitor_count = st.slider("Number of competitors", 3, 15, 5)
    st.info(f"Analyzing {competitor_count} competitors")

elif active_tab == 2:
    st.markdown("### Results Tab")
    st.write("View your analysis results here.")

    # Show badges for results
    st.markdown(
        badge("5 Competitors", "primary") + " " +
        badge("23 Colors", "accent") + " " +
        badge("Complete", "success"),
        unsafe_allow_html=True
    )

elif active_tab == 3:
    st.markdown("### Export Tab")
    st.write("Export your results in various formats.")

    export_format = select(
        label="Export Format",
        options=["PowerPoint", "Figma", "Miro Board", "PDF"],
        key="export_format"
    )

    st.write(f"Selected format: **{export_format}**")

divider()

# === SECTION 5: SELECT & MULTISELECT ===
st.header("5️⃣ Dropdowns & Multi-Select")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Single Select")

    model = select(
        label="AI Model",
        options=[
            "claude-sonnet-4-5-20250929",
            "claude-opus-4-6",
            "claude-haiku-4-5-20251001"
        ],
        key="model_select",
        default="claude-sonnet-4-5-20250929"
    )

    st.write(f"Selected: `{model}`")

with col2:
    st.subheader("Multi-Select with Chips")

    competitors = multiselect(
        label="Select Competitors",
        options=["Stripe", "Shopify", "Square", "PayPal", "Adyen"],
        key="competitors",
        default=["Stripe", "Shopify"]
    )

    st.write(f"Selected {len(competitors)} competitors")

divider()

# === SECTION 6: BADGES & DIVIDERS ===
st.header("6️⃣ Badges & Dividers")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Badge Variants")

    st.markdown(
        badge("Primary", "primary") + " " +
        badge("Success", "success") + " " +
        badge("Warning", "warning") + " " +
        badge("Error", "error") + " " +
        badge("Accent", "accent"),
        unsafe_allow_html=True
    )

with col2:
    st.subheader("Use Cases")
    st.markdown("- **Status indicators**: " + badge("Online", "success"), unsafe_allow_html=True)
    st.markdown("- **Counts**: " + badge("5 New", "accent"), unsafe_allow_html=True)
    st.markdown("- **Alerts**: " + badge("Warning", "warning"), unsafe_allow_html=True)

st.write("")
st.subheader("Divider with Text")
divider("OR")
st.write("Divider above separates content sections")

divider()

# === SECTION 7: INTERACTIVE DEMO ===
st.header("7️⃣ Interactive Demo")
st.markdown("Build a mini-form using custom components")

with st.form("demo_form"):
    col1, col2 = st.columns(2)

    with col1:
        project = text_input(
            label="Project Name",
            placeholder="My Brand Analysis",
            required=True,
            key="demo_project"
        )

        url = text_input(
            label="Reference URL",
            placeholder="https://example.com",
            helper="Enter your brand's website",
            key="demo_url"
        )

    with col2:
        industry = select(
            label="Industry",
            options=["SaaS", "E-Commerce", "Agency", "Enterprise", "HealthTech"],
            key="demo_industry"
        )

        tags = multiselect(
            label="Tags",
            options=["Tech", "Design", "B2B", "B2C", "Startup", "Scale-up"],
            key="demo_tags"
        )

    st.write("")

    submitted = st.form_submit_button("🚀 Start Analysis", type="primary", use_container_width=True)

    if submitted:
        st.success("✅ Form submitted successfully!")
        st.balloons()

        # Show results card
        st.write("")
        card(
            title="Analysis Started",
            subtitle=f"Project: {project or 'Unnamed'}",
            content=f"Industry: {industry}<br>URL: {url or 'Not provided'}<br>Tags: {', '.join(tags) if tags else 'None'}",
            icon="✅",
            footer="Ready to process",
            animate=True
        )

divider()

# === COMPARISON TABLE ===
st.header("📊 Component Comparison")

comparison = {
    "Component": ["Button", "Input", "Card", "Tabs", "Badge"],
    "Streamlit Default": ["Gradient", "Basic", "None", "Simple", "None"],
    "Custom Version": ["Hover effects", "Validation", "Hover lift", "Animated", "Variants"],
    "Animations": ["✅", "✅", "✅", "✅", "❌"]
}

st.table(comparison)

divider()

# === TIPS ===
st.header("💡 Usage Tips")

with st.expander("🔘 Buttons"):
    st.code("""
from components.ui_components import button_primary, button_secondary

# Primary action
if button_primary("Start Analysis", icon="🚀"):
    analyze()

# Secondary action
if button_secondary("View Details"):
    show_details()
    """)

with st.expander("📝 Inputs"):
    st.code("""
from components.ui_components import text_input

name = text_input(
    label="Project Name",
    placeholder="Enter name...",
    helper="Required field",
    required=True,
    validation_state="error"  # or "success", "warning"
)
    """)

with st.expander("🎴 Cards"):
    st.code("""
from components.ui_components import card, card_grid

# Single card
card(
    title="My Card",
    content="Card content here",
    icon="🎯",
    interactive=True
)

# Grid of cards
card_grid([
    {"title": "Card 1", "content": "Content 1", "icon": "🎨"},
    {"title": "Card 2", "content": "Content 2", "icon": "📊"}
])
    """)

with st.expander("📑 Tabs"):
    st.code("""
from components.ui_components import tabs

active = tabs(["Tab 1", "Tab 2", "Tab 3"])

if active == 0:
    st.write("Tab 1 content")
elif active == 1:
    st.write("Tab 2 content")
    """)

divider()

# Footer
st.caption("Phase 2 Implementation - Brand Scouter Custom UI Components")
st.caption("All components use custom CSS for consistent branding and smooth animations")
