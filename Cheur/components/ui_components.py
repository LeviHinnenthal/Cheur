"""
Brand Scouter - Custom UI Components
Phase 2: Buttons, Dropdowns, Inputs, Cards, Tabs
"""

import streamlit as st
from pathlib import Path
from typing import Optional, List, Dict, Any, Callable
import uuid


# === LOAD CSS ===
def load_css():
    """Load the UI components CSS"""
    css_path = Path(__file__).parent.parent / "assets" / "animations" / "ui_components.css"
    try:
        with open(css_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        st.error(f"CSS file not found: {css_path}")
        return ""


# === ENSURE CSS LOADED ===
_css_loaded = False

def ensure_css_loaded():
    """Ensure CSS is loaded once per session"""
    global _css_loaded
    if not _css_loaded:
        css = load_css()
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
        _css_loaded = True


# === 1. CUSTOM BUTTONS ===

def button_primary(
    label: str,
    key: Optional[str] = None,
    icon: Optional[str] = None,
    disabled: bool = False,
    full_width: bool = False
) -> bool:
    """
    Custom primary button

    Args:
        label: Button text
        key: Unique key for Streamlit
        icon: Optional icon (emoji or HTML)
        disabled: Disabled state
        full_width: Stretch to full width

    Returns:
        bool: True if clicked
    """
    ensure_css_loaded()

    unique_key = key or f"btn_primary_{uuid.uuid4().hex[:8]}"
    width_style = "width: 100%;" if full_width else ""

    icon_html = f'<span>{icon}</span>' if icon else ''

    html = f"""
    <div class="custom-component" style="{width_style}">
        <button class="btn-primary btn-with-icon"
                id="{unique_key}"
                {'disabled' if disabled else ''}
                onclick="window.parent.postMessage({{type: 'streamlit:button', key: '{unique_key}'}}, '*')">
            {icon_html}
            <span>{label}</span>
        </button>
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)

    # Use Streamlit's native button (hidden) for state management
    return st.button(label, key=f"_internal_{unique_key}", type="primary")


def button_secondary(
    label: str,
    key: Optional[str] = None,
    icon: Optional[str] = None,
    disabled: bool = False
) -> bool:
    """Custom secondary button"""
    ensure_css_loaded()

    unique_key = key or f"btn_secondary_{uuid.uuid4().hex[:8]}"
    icon_html = f'<span>{icon}</span>' if icon else ''

    html = f"""
    <div class="custom-component">
        <button class="btn-secondary btn-with-icon"
                id="{unique_key}"
                {'disabled' if disabled else ''}>
            {icon_html}
            <span>{label}</span>
        </button>
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)
    return st.button(label, key=f"_internal_{unique_key}")


def button_icon(
    icon: str,
    key: Optional[str] = None,
    tooltip: Optional[str] = None
) -> bool:
    """Custom icon button"""
    ensure_css_loaded()

    unique_key = key or f"btn_icon_{uuid.uuid4().hex[:8]}"
    tooltip_html = f'<span class="tooltip-text">{tooltip}</span>' if tooltip else ''

    html = f"""
    <div class="custom-component tooltip">
        <button class="btn-icon" id="{unique_key}">
            {icon}
        </button>
        {tooltip_html}
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)
    return st.button(icon, key=f"_internal_{unique_key}")


# === 2. CUSTOM INPUT FIELDS ===

def text_input(
    label: str,
    key: Optional[str] = None,
    placeholder: str = "",
    helper: Optional[str] = None,
    required: bool = False,
    validation_state: Optional[str] = None,  # None, 'success', 'error', 'warning'
    value: str = ""
) -> str:
    """
    Custom text input field

    Args:
        label: Input label
        key: Unique key
        placeholder: Placeholder text
        helper: Helper text below input
        required: Show required asterisk
        validation_state: 'success', 'error', 'warning', or None
        value: Default value

    Returns:
        str: Input value
    """
    ensure_css_loaded()

    unique_key = key or f"input_{uuid.uuid4().hex[:8]}"
    required_class = "required" if required else ""
    validation_class = f"input-{validation_state}" if validation_state else ""

    helper_icon = {
        'success': '✓',
        'error': '✗',
        'warning': '⚠'
    }.get(validation_state, 'ℹ')

    helper_html = f'''
    <div class="input-helper">
        <span>{helper_icon}</span>
        <span>{helper}</span>
    </div>
    ''' if helper else ''

    html = f"""
    <div class="input-container {validation_class}">
        <label class="input-label {required_class}">{label}</label>
        <input type="text"
               class="custom-input"
               placeholder="{placeholder}"
               id="{unique_key}">
        {helper_html}
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)

    # Use Streamlit's native input (hidden) for state management
    return st.text_input(
        label,
        key=f"_internal_{unique_key}",
        placeholder=placeholder,
        value=value,
        label_visibility="collapsed"
    )


def text_area(
    label: str,
    key: Optional[str] = None,
    placeholder: str = "",
    helper: Optional[str] = None,
    required: bool = False,
    height: int = 150,
    value: str = ""
) -> str:
    """Custom text area"""
    ensure_css_loaded()

    unique_key = key or f"textarea_{uuid.uuid4().hex[:8]}"
    required_class = "required" if required else ""

    helper_html = f'<div class="input-helper"><span>ℹ</span><span>{helper}</span></div>' if helper else ''

    html = f"""
    <div class="input-container">
        <label class="input-label {required_class}">{label}</label>
        <textarea class="custom-textarea"
                  placeholder="{placeholder}"
                  id="{unique_key}"
                  style="min-height: {height}px;"></textarea>
        {helper_html}
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)

    return st.text_area(
        label,
        key=f"_internal_{unique_key}",
        placeholder=placeholder,
        value=value,
        height=height,
        label_visibility="collapsed"
    )


# === 3. CUSTOM CARDS ===

def card(
    title: str,
    content: str,
    icon: Optional[str] = None,
    subtitle: Optional[str] = None,
    footer: Optional[str] = None,
    links: Optional[List[Dict[str, str]]] = None,
    interactive: bool = False,
    animate: bool = True
):
    """
    Custom card component

    Args:
        title: Card title
        content: Main content (supports markdown)
        icon: Optional icon/emoji
        subtitle: Optional subtitle
        footer: Optional footer text
        links: List of {label, url} dicts
        interactive: Make card clickable/hoverable
        animate: Entrance animation
    """
    ensure_css_loaded()

    card_class = "custom-card"
    if interactive:
        card_class += " interactive"
    if animate:
        card_class += " card-animate"

    icon_html = f'<div class="card-icon">{icon}</div>' if icon else ''
    subtitle_html = f'<p class="card-subtitle">{subtitle}</p>' if subtitle else ''

    links_html = ""
    if links:
        links_html = '<div class="card-actions">'
        for link in links:
            links_html += f'<a href="{link["url"]}" class="card-link" target="_blank">{link["label"]}</a>'
        links_html += '</div>'

    footer_html = ""
    if footer or links:
        footer_html = f'''
        <div class="card-footer">
            <span>{footer or ""}</span>
            {links_html}
        </div>
        '''

    html = f"""
    <div class="{card_class}">
        <div class="card-header">
            {icon_html}
            <div>
                <h3 class="card-title">{title}</h3>
                {subtitle_html}
            </div>
        </div>
        <div class="card-content">
            {content}
        </div>
        {footer_html}
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)


def card_grid(cards: List[Dict[str, Any]], columns: int = 3):
    """
    Display multiple cards in a grid

    Args:
        cards: List of card config dicts (same params as card())
        columns: Number of columns (auto-responsive)
    """
    ensure_css_loaded()

    html = f'<div class="card-grid" style="grid-template-columns: repeat(auto-fill, minmax({300}px, 1fr));">'

    for card_config in cards:
        # Build individual card HTML inline
        title = card_config.get('title', '')
        content = card_config.get('content', '')
        icon = card_config.get('icon', '')
        subtitle = card_config.get('subtitle', '')

        icon_html = f'<div class="card-icon">{icon}</div>' if icon else ''
        subtitle_html = f'<p class="card-subtitle">{subtitle}</p>' if subtitle else ''

        html += f"""
        <div class="custom-card card-animate">
            <div class="card-header">
                {icon_html}
                <div>
                    <h3 class="card-title">{title}</h3>
                    {subtitle_html}
                </div>
            </div>
            <div class="card-content">{content}</div>
        </div>
        """

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# === 4. CUSTOM TABS ===

def tabs(tab_labels: List[str], key: Optional[str] = None) -> int:
    """
    Custom tabs component

    Args:
        tab_labels: List of tab labels
        key: Unique key

    Returns:
        int: Selected tab index
    """
    ensure_css_loaded()

    unique_key = key or f"tabs_{uuid.uuid4().hex[:8]}"

    # Use session state for active tab
    if f"_tab_{unique_key}" not in st.session_state:
        st.session_state[f"_tab_{unique_key}"] = 0

    tab_buttons_html = ""
    for i, label in enumerate(tab_labels):
        active_class = "active" if i == st.session_state[f"_tab_{unique_key}"] else ""
        tab_buttons_html += f'''
        <button class="tab-button {active_class}"
                onclick="document.getElementById('tab_{unique_key}_{i}').click()">
            {label}
        </button>
        '''

    html = f"""
    <div class="custom-tabs">
        <div class="tab-list">
            {tab_buttons_html}
        </div>
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)

    # Hidden buttons for state management
    cols = st.columns(len(tab_labels))
    for i, label in enumerate(tab_labels):
        with cols[i]:
            if st.button(label, key=f"tab_{unique_key}_{i}", type="secondary"):
                st.session_state[f"_tab_{unique_key}"] = i
                st.rerun()

    return st.session_state[f"_tab_{unique_key}"]


# === 5. BADGES ===

def badge(label: str, variant: str = "primary") -> str:
    """
    Create a badge

    Args:
        label: Badge text
        variant: 'primary', 'success', 'warning', 'error', 'accent'

    Returns:
        str: Badge HTML
    """
    ensure_css_loaded()
    return f'<span class="badge badge-{variant}">{label}</span>'


# === 6. DIVIDER ===

def divider(text: Optional[str] = None):
    """Custom divider with optional text"""
    ensure_css_loaded()

    if text:
        html = f'<div class="divider-text"><span>{text}</span></div>'
    else:
        html = '<div class="divider"></div>'

    st.markdown(html, unsafe_allow_html=True)


# === 7. DROPDOWN (SELECT) ===

def select(
    label: str,
    options: List[str],
    key: Optional[str] = None,
    default: Optional[str] = None
) -> str:
    """
    Custom select dropdown

    Args:
        label: Label text
        options: List of options
        key: Unique key
        default: Default selected value

    Returns:
        str: Selected value
    """
    ensure_css_loaded()

    unique_key = key or f"select_{uuid.uuid4().hex[:8]}"

    # Use Streamlit's native selectbox for now (full custom implementation would need JS)
    # But style it with our CSS
    html = f'<div class="input-container"><label class="input-label">{label}</label></div>'
    st.markdown(html, unsafe_allow_html=True)

    selected = st.selectbox(
        label,
        options,
        key=f"_internal_{unique_key}",
        index=options.index(default) if default and default in options else 0,
        label_visibility="collapsed"
    )

    return selected


# === 8. MULTI-SELECT WITH CHIPS ===

def multiselect(
    label: str,
    options: List[str],
    key: Optional[str] = None,
    default: Optional[List[str]] = None
) -> List[str]:
    """
    Custom multi-select with chips

    Args:
        label: Label text
        options: List of options
        key: Unique key
        default: Default selected values

    Returns:
        List[str]: Selected values
    """
    ensure_css_loaded()

    unique_key = key or f"multiselect_{uuid.uuid4().hex[:8]}"

    html = f'<div class="input-container"><label class="input-label">{label}</label></div>'
    st.markdown(html, unsafe_allow_html=True)

    selected = st.multiselect(
        label,
        options,
        key=f"_internal_{unique_key}",
        default=default or [],
        label_visibility="collapsed"
    )

    # Display chips
    if selected:
        chips_html = '<div class="chip-container">'
        for item in selected:
            chips_html += f'<div class="chip">{item}</div>'
        chips_html += '</div>'
        st.markdown(chips_html, unsafe_allow_html=True)

    return selected


# === HELPER FUNCTIONS ===

def tooltip(text: str, tooltip_text: str) -> str:
    """
    Create a tooltip

    Args:
        text: Display text
        tooltip_text: Tooltip content

    Returns:
        str: Tooltip HTML
    """
    return f'''
    <span class="tooltip">
        {text}
        <span class="tooltip-text">{tooltip_text}</span>
    </span>
    '''
