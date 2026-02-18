"""
Brand Scouter - Loading State Components
Phase 1.2: Pulse, Radar, Progress Indicators
"""

import streamlit as st
import time
import random
from pathlib import Path
from typing import Optional, List


# === LOAD CSS ===
def load_css():
    """Load the loading states CSS animations"""
    css_path = Path(__file__).parent.parent / "assets" / "animations" / "loading_states.css"
    try:
        with open(css_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        st.error(f"CSS file not found: {css_path}")
        return ""


# === LOGO SVG (Compact version for loaders) ===
def get_compact_logo_svg(size: int = 50):
    """Returns a compact version of the logo for loaders"""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 351 441" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M200.5 211.5C214.341 213.477 245.69 240.7 252.58 252.5C259.967 265.153 264.62 281.842 263.412 300.268C262.09 320.431 251.727 336.69 239.394 347.65C227.39 358.317 211.765 365.5 197.5 365.5H76.5V314.369L107.5 284V334.5H197.5C202.235 334.5 210.833 331.559 218.802 324.478C226.441 317.689 231.801 308.575 232.479 298.238C233.27 286.164 230.172 275.603 225.81 268.131C223.626 264.391 175.5 227 166 224.5C165.783 224.469 151.5 220.684 166 224.5L200.5 211.5Z" fill="#1F6FEB"/>
        <path d="M179.5 0C245.79 0 309.071 38.7586 324.099 103.495C331.727 136.358 322.513 164.436 311.971 183.693C307.978 190.986 303.733 197.138 299.988 201.983C300.224 202.208 300.465 202.433 300.705 202.664C308.3 209.958 318.154 220.661 327.055 234.264C344.889 261.52 359.557 301.662 342.582 348.756C325.874 395.107 291.868 418.31 262.816 429.684C248.361 435.343 234.989 438.154 225.226 439.561C220.326 440.266 216.285 440.625 213.406 440.809C211.966 440.9 210.813 440.948 209.983 440.973C209.569 440.985 209.234 440.992 208.985 440.996C208.861 440.998 208.758 440.998 208.677 440.999C208.637 440.999 208.602 441 208.572 441H208.515C208.507 440.999 208.5 440.866 208.5 425.5V441H0V389.5L31 357.5V410H208.453C208.459 410 208.485 410 208.532 409.999C208.626 409.998 208.801 409.995 209.052 409.987C209.554 409.972 210.362 409.94 211.438 409.871C213.594 409.734 216.811 409.452 220.805 408.877C228.829 407.721 239.79 405.407 251.515 400.816C274.824 391.691 300.568 373.893 313.418 338.244C326 303.338 315.669 273.48 301.114 251.236C293.82 240.089 285.631 231.167 279.233 225.023C276.051 221.967 273.355 219.641 271.5 218.111C270.574 217.348 269.862 216.786 269.407 216.435C269.18 216.259 269.017 216.137 268.926 216.068C268.902 216.051 268.883 216.036 268.869 216.025L253.6 204.894L267.466 192.129C267.469 192.126 267.472 192.123 267.477 192.119C267.508 192.089 267.578 192.022 267.685 191.919C267.897 191.712 268.253 191.361 268.728 190.87C269.678 189.888 271.099 188.358 272.801 186.331C276.221 182.257 280.686 176.284 284.779 168.807C292.987 153.814 299.273 133.642 293.901 110.505C282.929 63.2415 235.21 31 179.5 31H31V263.307L98.2871 192.799L121.5 225.023L0 348.756V0H15.5V15.5C15.5 0.217343 15.4992 0.00300489 15.5 0H179.5Z" fill="#1F6FEB"/>
        <path class="logo-ring" d="M240 142.5C240 191.377 200.377 231 151.5 231C102.623 231 63 191.377 63 142.5C63 93.6228 102.623 54 151.5 54C200.377 54 240 93.6228 240 142.5ZM95.1955 142.5C95.1955 173.596 120.404 198.804 151.5 198.804C182.596 198.804 207.804 173.596 207.804 142.5C207.804 111.404 182.596 86.1955 151.5 86.1955C120.404 86.1955 95.1955 111.404 95.1955 142.5Z" fill="#FF6B35"/>
    </svg>
    """


# === LOADING MESSAGES ===
LOADING_MESSAGES = {
    "scraping": [
        "Scouting competitor websites...",
        "Extracting design assets...",
        "Analyzing color palettes...",
        "Capturing brand elements...",
        "Decoding visual identity..."
    ],
    "ai_analysis": [
        "Claude is analyzing brand strategy...",
        "Generating competitive insights...",
        "Evaluating market positioning...",
        "Crafting your brand briefing...",
        "Synthesizing design patterns..."
    ],
    "finalizing": [
        "Compiling results...",
        "Creating visualizations...",
        "Generating brand universe map...",
        "Preparing export files..."
    ],
    "quick": [
        "Processing...",
        "Just a moment...",
        "Working on it...",
        "Almost there..."
    ]
}


# === 1. PULSE LOADER (Quick Operations <5s) ===
class PulseLoader:
    """
    Animated pulse loader for quick operations

    Usage:
        with pulse_loader("Validating API key..."):
            # Your code here
            pass
    """

    def __init__(self, message: str = "Loading...", submessage: Optional[str] = None):
        self.message = message
        self.submessage = submessage
        self.placeholder = None
        self.css_loaded = False

    def __enter__(self):
        # Load CSS once
        if not self.css_loaded:
            css = load_css()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            self.css_loaded = True

        # Create placeholder and render loader
        self.placeholder = st.empty()
        self._render()
        return self

    def __exit__(self, *args):
        # Remove loader
        if self.placeholder:
            self.placeholder.empty()

    def _render(self):
        """Render the pulse loader HTML"""
        logo_svg = get_compact_logo_svg(60)
        submessage_html = f'<div class="loader-submessage">{self.submessage}</div>' if self.submessage else ''

        html = f"""
        <div class="loader-container">
            <div class="pulse-loader">
                <div class="pulse-ring"></div>
                <div class="pulse-ring"></div>
                <div class="pulse-ring"></div>
                <div class="pulse-logo">
                    {logo_svg}
                </div>
            </div>
            <div class="loader-message">{self.message}</div>
            {submessage_html}
        </div>
        """

        self.placeholder.markdown(html, unsafe_allow_html=True)

    def update(self, message: str, submessage: Optional[str] = None):
        """Update the loader message"""
        self.message = message
        self.submessage = submessage
        self._render()


def pulse_loader(message: str = "Loading...", submessage: Optional[str] = None):
    """Context manager for pulse loader"""
    return PulseLoader(message, submessage)


# === 2. RADAR SCANNER (Website Scraping 5-30s) ===
class RadarScanner:
    """
    Animated radar scanner for web scraping operations

    Usage:
        with radar_scanner("Scouting competitors", current=2, total=5):
            # Your scraping code
            pass
    """

    def __init__(self, message: str = "Scanning...", submessage: Optional[str] = None,
                 current: Optional[int] = None, total: Optional[int] = None,
                 message_category: str = "scraping"):
        self.message = message
        self.submessage = submessage
        self.current = current
        self.total = total
        self.message_category = message_category
        self.placeholder = None
        self.css_loaded = False

    def __enter__(self):
        # Load CSS once
        if not self.css_loaded:
            css = load_css()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            self.css_loaded = True

        # Create placeholder and render loader
        self.placeholder = st.empty()
        self._render()
        return self

    def __exit__(self, *args):
        # Remove loader
        if self.placeholder:
            self.placeholder.empty()

    def _render(self):
        """Render the radar scanner HTML"""
        logo_svg = get_compact_logo_svg(50)

        # Build submessage
        if self.current is not None and self.total is not None:
            counter_html = f'<div class="loader-counter">{self.current}/{self.total}</div>'
        else:
            counter_html = ''

        submessage_html = f'<div class="loader-submessage">{self.submessage}</div>' if self.submessage else ''

        html = f"""
        <div class="loader-container">
            <div class="radar-scanner">
                <div class="radar-background"></div>
                <div class="radar-grid radar-grid-1"></div>
                <div class="radar-grid radar-grid-2"></div>
                <div class="scan-line"></div>
                <div class="radar-blip radar-blip-1"></div>
                <div class="radar-blip radar-blip-2"></div>
                <div class="radar-blip radar-blip-3"></div>
                <div class="radar-logo">
                    {logo_svg}
                </div>
            </div>
            <div class="loader-message">{self.message}</div>
            {submessage_html}
            {counter_html}
        </div>
        """

        self.placeholder.markdown(html, unsafe_allow_html=True)

    def update(self, message: Optional[str] = None, submessage: Optional[str] = None,
               current: Optional[int] = None, total: Optional[int] = None):
        """Update the loader state"""
        if message:
            self.message = message
        if submessage:
            self.submessage = submessage
        if current is not None:
            self.current = current
        if total is not None:
            self.total = total
        self._render()


def radar_scanner(message: str = "Scanning...", submessage: Optional[str] = None,
                  current: Optional[int] = None, total: Optional[int] = None,
                  message_category: str = "scraping"):
    """Context manager for radar scanner"""
    return RadarScanner(message, submessage, current, total, message_category)


# === 3. PROGRESS INDICATOR (AI Analysis 10-60s) ===
class ProgressIndicator:
    """
    Animated progress indicator for long operations

    Usage:
        with progress_indicator("Analyzing brand...", estimated_duration=20) as progress:
            for i in range(100):
                time.sleep(0.2)
                progress.update(i)
    """

    def __init__(self, message: str = "Processing...", submessage: Optional[str] = None,
                 show_percentage: bool = True, estimated_duration: Optional[int] = None,
                 message_category: str = "ai_analysis"):
        self.message = message
        self.submessage = submessage
        self.show_percentage = show_percentage
        self.estimated_duration = estimated_duration
        self.message_category = message_category
        self.progress = 0
        self.placeholder = None
        self.css_loaded = False
        self.start_time = None

    def __enter__(self):
        # Load CSS once
        if not self.css_loaded:
            css = load_css()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            self.css_loaded = True

        # Create placeholder and render loader
        self.placeholder = st.empty()
        self.start_time = time.time()
        self._render()
        return self

    def __exit__(self, *args):
        # Remove loader
        if self.placeholder:
            self.placeholder.empty()

    def _render(self):
        """Render the progress indicator HTML"""
        logo_svg = get_compact_logo_svg(50)

        # Calculate stroke-dashoffset for progress (circumference = 2πr = 440)
        circumference = 440
        offset = circumference - (self.progress / 100 * circumference)

        # Auto-progress based on estimated duration
        if self.estimated_duration and self.start_time:
            elapsed = time.time() - self.start_time
            # Use asymptotic function to never quite reach 100%
            auto_progress = min(95, (elapsed / self.estimated_duration) * 90)
            if self.progress == 0:
                self.progress = auto_progress

        percentage_html = f'<div class="progress-percentage">{int(self.progress)}%</div>' if self.show_percentage else ''
        submessage_html = f'<div class="loader-submessage">{self.submessage}</div>' if self.submessage else ''

        html = f"""
        <div class="loader-container">
            <div class="progress-indicator">
                <svg class="progress-svg" viewBox="0 0 160 160">
                    <circle class="progress-circle-bg" cx="80" cy="80" r="70"/>
                    <circle class="progress-circle-fill" cx="80" cy="80" r="70"
                            style="stroke-dashoffset: {offset};"/>
                </svg>
                <div class="progress-center">
                    <div class="progress-logo">
                        {logo_svg}
                    </div>
                    {percentage_html}
                </div>
            </div>
            <div class="loader-message">{self.message}</div>
            {submessage_html}
        </div>
        """

        self.placeholder.markdown(html, unsafe_allow_html=True)

    def update(self, progress: Optional[int] = None, message: Optional[str] = None,
               submessage: Optional[str] = None):
        """Update progress and/or messages"""
        if progress is not None:
            self.progress = max(0, min(100, progress))
        if message:
            self.message = message
        if submessage:
            self.submessage = submessage
        self._render()


def progress_indicator(message: str = "Processing...", submessage: Optional[str] = None,
                       show_percentage: bool = True, estimated_duration: Optional[int] = None,
                       message_category: str = "ai_analysis"):
    """Context manager for progress indicator"""
    return ProgressIndicator(message, submessage, show_percentage, estimated_duration, message_category)


# === LOADING MESSAGE MANAGER ===
class LoadingMessageManager:
    """
    Manages rotating loading messages

    Usage:
        manager = LoadingMessageManager("scraping")
        message = manager.get_next_message()
    """

    def __init__(self, category: str = "quick"):
        self.category = category
        self.messages = LOADING_MESSAGES.get(category, LOADING_MESSAGES["quick"])
        self.current_index = 0

    def get_next_message(self) -> str:
        """Get the next message in rotation"""
        message = self.messages[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.messages)
        return message

    def get_random_message(self) -> str:
        """Get a random message"""
        return random.choice(self.messages)


# === CONFIGURATION ===
LOADING_CONFIG = {
    "pulse_duration": 1.5,      # Duration of one pulse cycle (seconds)
    "radar_duration": 3.0,      # Duration of one radar sweep (seconds)
    "progress_smooth": True,    # Smooth progress transitions
    "message_rotation": True,   # Enable message rotation
    "message_interval": 3.0,    # Seconds between message changes
}
