"""
Brand Scouter - Custom SVG Icons (Vision Identity System)
Einfache, performante Icons basierend auf dem Logo-Design
Farben: Primary Blue (#2B76F7) und Accent Orange (#FF7043)
"""

def get_loading_spinner(size=48):
    """
    Animierter Spinner - Rotierender oranger Kreis aus dem Logo
    Vision Identity System: Orange (#FF7043) für Loading-States
    """
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 240 240" style="animation: spin 1s linear infinite;">
        <style>
            @keyframes spin {{
                from {{ transform: rotate(0deg); }}
                to {{ transform: rotate(360deg); }}
            }}
        </style>
        <path d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z"
              fill="#FF7043" opacity="0.9"/>
    </svg>
    """

def get_status_indicator(message: str, status: str = "processing"):
    """
    Status-Indikator mit orangem Kreis
    Args:
        message: Anzuzeigende Nachricht
        status: "processing" (rotierend), "online" (statisch), "pulse" (pulsierend)
    """
    if status == "processing":
        animation = "animation: spin 1s linear infinite;"
    elif status == "pulse":
        animation = "animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;"
    else:
        animation = ""

    return f"""
    <div style="display: flex; align-items: center; gap: 12px; padding: 16px;
                background: rgba(255, 112, 67, 0.1); border-radius: 12px;
                border-left: 4px solid #FF7043;">
        <svg width="24" height="24" viewBox="0 0 240 240" style="{animation}">
            <style>
                @keyframes spin {{
                    from {{ transform: rotate(0deg); }}
                    to {{ transform: rotate(360deg); }}
                }}
                @keyframes pulse {{
                    0%, 100% {{ opacity: 1; }}
                    50% {{ opacity: 0.5; }}
                }}
            </style>
            <path d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z"
                  fill="#FF7043" opacity="0.9"/>
        </svg>
        <span style="color: #FF7043; font-weight: 600;">{message}</span>
    </div>
    """

def get_success_icon(size=24):
    """Checkmark im Logo-Style"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="#3FB950" stroke-width="2" fill="none"/>
        <path d="M7 12L10.5 15.5L17 9" stroke="#3FB950" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """

def get_error_icon(size=24):
    """Error X im Logo-Style"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="#F85149" stroke-width="2" fill="none"/>
        <path d="M8 8L16 16M16 8L8 16" stroke="#F85149" stroke-width="2.5" stroke-linecap="round"/>
    </svg>
    """

def get_warning_icon(size=24):
    """Warning ! im Logo-Style"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="#FF7043" stroke-width="2" fill="none"/>
        <path d="M12 7V13" stroke="#FF7043" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="12" cy="16" r="1" fill="#FF7043"/>
    </svg>
    """

def get_info_icon(size=24):
    """Info i im Logo-Style"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="#2B76F7" stroke-width="2" fill="none"/>
        <circle cx="12" cy="8" r="1" fill="#2B76F7"/>
        <path d="M12 11V17" stroke="#2B76F7" stroke-width="2.5" stroke-linecap="round"/>
    </svg>
    """

def get_search_icon(size=24):
    """Suchicon im Logo-Style (Target/Crosshair)"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="8" stroke="#2B76F7" stroke-width="2" fill="none"/>
        <circle cx="12" cy="12" r="3" fill="#FF7043"/>
        <path d="M12 2V6M12 18V22M2 12H6M18 12H22" stroke="#2B76F7" stroke-width="2" stroke-linecap="round"/>
    </svg>
    """

def get_download_icon(size=24):
    """Download-Icon im Logo-Style"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 3V15M12 15L8 11M12 15L16 11" stroke="#2B76F7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M3 17V19C3 20.1046 3.89543 21 5 21H19C20.1046 21 21 20.1046 21 19V17" stroke="#2B76F7" stroke-width="2" stroke-linecap="round"/>
        <circle cx="12" cy="17" r="2" fill="#FF7043"/>
    </svg>
    """

def get_analytics_icon(size=24):
    """Analytics-Icon (Bars + Target)"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="14" width="3" height="7" rx="1" fill="#2B76F7"/>
        <rect x="10" y="10" width="3" height="11" rx="1" fill="#2B76F7"/>
        <rect x="16" y="6" width="3" height="15" rx="1" fill="#2B76F7"/>
        <circle cx="19" cy="5" r="2.5" stroke="#FF7043" stroke-width="1.5" fill="none"/>
    </svg>
    """

def get_color_palette_icon(size=24):
    """Farbpaletten-Icon"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="9" stroke="#2B76F7" stroke-width="2" fill="none"/>
        <circle cx="12" cy="8" r="2" fill="#FF7043"/>
        <circle cx="8" cy="12" r="2" fill="#2B76F7"/>
        <circle cx="16" cy="12" r="2" fill="#FF8A65"/>
        <circle cx="12" cy="16" r="2" fill="#3FB950"/>
    </svg>
    """

def get_competitor_icon(size=24):
    """Wettbewerber-Icon (Mehrere Targets)"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="8" cy="8" r="5" stroke="#2B76F7" stroke-width="1.5" fill="none"/>
        <circle cx="8" cy="8" r="2" fill="#FF7043"/>
        <circle cx="16" cy="16" r="5" stroke="#2B76F7" stroke-width="1.5" fill="none"/>
        <circle cx="16" cy="16" r="2" fill="#FF7043"/>
    </svg>
    """

def get_simple_spinner_html():
    """Einfacher Spinner für Inline-Use - Orange für Loading-States"""
    return """
    <div style="display: inline-block; width: 24px; height: 24px;">
        <svg width="24" height="24" viewBox="0 0 240 240" style="animation: rotate 1s linear infinite;">
            <style>
                @keyframes rotate { to { transform: rotate(360deg); } }
            </style>
            <path d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z"
                  fill="#FF7043" opacity="0.8"/>
        </svg>
    </div>
    """

def wrap_icon_with_container(icon_svg, background_color="#161B22", padding="12px", border_radius="8px"):
    """Wrapper für Icons mit Container-Styling"""
    return f"""
    <div style="display: inline-flex; align-items: center; justify-content: center;
                background: {background_color}; padding: {padding}; border-radius: {border_radius};">
        {icon_svg}
    </div>
    """
