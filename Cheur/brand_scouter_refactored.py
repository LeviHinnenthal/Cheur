"""
Brand Scouter - Automatisierte Markenanalyse mit KI-gestütztem Wettbewerbs-Screening
v3: Guided Tour Onboarding, Brand Universe Fix, Reference Brand Fix
"""

import os
import json
import re
import requests
import time
import asyncio
import io
import math
import colorsys
import base64
import numpy as np
from pathlib import Path
from datetime import datetime
from urllib.parse import urljoin, urlparse
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image
from sklearn.cluster import KMeans

if os.name == "nt":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

try:
    import streamlit as st
except ImportError:
    raise SystemExit("[!] pip install streamlit")
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit("[!] pip install playwright && playwright install chromium")
try:
    from bs4 import BeautifulSoup
except ImportError:
    raise SystemExit("[!] pip install beautifulsoup4")
try:
    from design_config import (
        APP_CONFIG, get_theme_css, get_logo_html,
        BRAND_COLORS, GEOMETRY, ANIMATION, LOGO_SVG,
    )
except ImportError:
    raise SystemExit("[!] design_config.py nicht gefunden.")
try:
    from icons import (
        get_loading_spinner, get_success_icon, get_error_icon,
        get_warning_icon, get_info_icon, get_search_icon,
        get_simple_spinner_html, wrap_icon_with_container,
        get_status_indicator,
    )
except ImportError:
    def get_loading_spinner(): return "⏳"
    def get_success_icon(s=24): return "✅"
    def get_error_icon(s=24): return "❌"
    def get_warning_icon(s=24): return "⚠️"
    def get_info_icon(s=24): return "ℹ️"
    def get_search_icon(s=24): return "🔍"
    def get_simple_spinner_html(): return "⏳"
    def wrap_icon_with_container(i, **k): return i
    def get_status_indicator(m, s="processing"): return f"⏳ {m}"


# ============================================================
#  SECTION 1: API KEY
# ============================================================

def _resolve_api_key(user_key=None):
    if user_key and user_key.strip():
        return user_key.strip()
    env = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if env:
        return env
    return APP_CONFIG.get("default_api_key", "")


# ============================================================
#  SECTION 2: ONBOARDING – Guided Tour (Variante A)
# ============================================================

# 5 inline SVG illustrations for the onboarding steps
_ONBOARDING_STEPS = [
    {
        "title": "Briefing eingeben",
        "desc": (
            "Beschreibe dein Projekt, die Zielgruppe und die Markenpositionierung. "
            "Du kannst auch ein PDF- oder DOCX-Briefing hochladen."
        ),
        "svg": """<svg width="320" height="180" viewBox="0 0 320 180" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="320" height="180" rx="12" fill="#161b22"/>
<!-- Sidebar mockup -->
<rect x="16" y="16" width="100" height="148" rx="8" fill="#0d1117" stroke="#30363d"/>
<rect x="24" y="28" width="84" height="8" rx="4" fill="#2B76F7" opacity="0.7"/>
<rect x="24" y="44" width="84" height="40" rx="6" fill="#1e2433" stroke="#30363d"/>
<line x1="28" y1="54" x2="90" y2="54" stroke="#8b949e" stroke-width="1" stroke-dasharray="3,3"/>
<line x1="28" y1="62" x2="78" y2="62" stroke="#8b949e" stroke-width="1" stroke-dasharray="3,3"/>
<line x1="28" y1="70" x2="84" y2="70" stroke="#8b949e" stroke-width="1" stroke-dasharray="3,3"/>
<!-- Upload icon -->
<rect x="24" y="92" width="84" height="28" rx="6" fill="#1e2433" stroke="#30363d" stroke-dasharray="4,2"/>
<path d="M62 100 L62 112 M56 106 L62 100 L68 106" stroke="#FF7043" stroke-width="2" stroke-linecap="round"/>
<!-- Main area hint -->
<rect x="128" y="16" width="176" height="148" rx="8" fill="#0d1117" stroke="#30363d" opacity="0.4"/>
<text x="216" y="95" text-anchor="middle" fill="#30363d" font-size="32" font-family="Inter,sans-serif">1</text>
</svg>""",
    },
    {
        "title": "Referenz-URL angeben",
        "desc": (
            "Gib die URL deiner eigenen Marke an. Brand Scouter analysiert "
            "deine Design-Assets und erstellt ein visuelles Marken-Exposé."
        ),
        "svg": """<svg width="320" height="180" viewBox="0 0 320 180" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="320" height="180" rx="12" fill="#161b22"/>
<!-- Browser frame -->
<rect x="40" y="24" width="240" height="132" rx="10" fill="#0d1117" stroke="#30363d"/>
<rect x="40" y="24" width="240" height="28" rx="10" fill="#1e2433"/>
<rect x="40" y="42" width="240" height="2" fill="#30363d"/>
<!-- Traffic lights -->
<circle cx="56" cy="38" r="4" fill="#F85149"/>
<circle cx="68" cy="38" r="4" fill="#FFA726"/>
<circle cx="80" cy="38" r="4" fill="#3FB950"/>
<!-- URL bar -->
<rect x="92" y="30" width="148" height="16" rx="4" fill="#0d1117" stroke="#30363d"/>
<text x="100" y="42" fill="#2B76F7" font-size="8" font-family="monospace">https://your-brand.com</text>
<!-- Globe icon -->
<circle cx="160" y="100" r="24" fill="none" stroke="#2B76F7" stroke-width="2" opacity="0.6"/>
<ellipse cx="160" cy="100" rx="12" ry="24" fill="none" stroke="#2B76F7" stroke-width="1.5" opacity="0.4"/>
<line x1="136" y1="100" x2="184" y2="100" stroke="#2B76F7" stroke-width="1.5" opacity="0.4"/>
<!-- Scan lines -->
<line x1="160" y1="76" x2="160" y2="124" stroke="#FF7043" stroke-width="1.5" stroke-dasharray="3,2" opacity="0.7"/>
<circle cx="160" cy="100" r="6" fill="#FF7043" opacity="0.8"/>
</svg>""",
    },
    {
        "title": "Wettbewerber auswählen",
        "desc": (
            "Claude identifiziert bis zu 30 Wettbewerber mit Fit-Score. "
            "Du wählst mindestens 3 für die Detailanalyse aus."
        ),
        "svg": """<svg width="320" height="180" viewBox="0 0 320 180" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="320" height="180" rx="12" fill="#161b22"/>
<!-- Card 1 (selected) -->
<rect x="16" y="20" width="88" height="100" rx="8" fill="#0d1117" stroke="#2B76F7" stroke-width="2"/>
<rect x="24" y="28" width="16" height="16" rx="8" fill="#2B76F7"/>
<path d="M28 36 L32 40 L38 32" stroke="white" stroke-width="2" stroke-linecap="round"/>
<rect x="24" y="52" width="72" height="6" rx="3" fill="#e6edf3" opacity="0.6"/>
<rect x="24" y="64" width="56" height="4" rx="2" fill="#8b949e" opacity="0.4"/>
<rect x="24" y="88" width="36" height="20" rx="6" fill="#28a745" opacity="0.9"/>
<text x="42" y="102" text-anchor="middle" fill="white" font-size="10" font-weight="600" font-family="Inter">92%</text>
<!-- Card 2 (selected) -->
<rect x="116" y="20" width="88" height="100" rx="8" fill="#0d1117" stroke="#2B76F7" stroke-width="2"/>
<rect x="124" y="28" width="16" height="16" rx="8" fill="#2B76F7"/>
<path d="M128 36 L132 40 L138 32" stroke="white" stroke-width="2" stroke-linecap="round"/>
<rect x="124" y="52" width="72" height="6" rx="3" fill="#e6edf3" opacity="0.6"/>
<rect x="124" y="64" width="48" height="4" rx="2" fill="#8b949e" opacity="0.4"/>
<rect x="124" y="88" width="36" height="20" rx="6" fill="#ffc107" opacity="0.9"/>
<text x="142" y="102" text-anchor="middle" fill="white" font-size="10" font-weight="600" font-family="Inter">74%</text>
<!-- Card 3 (not selected) -->
<rect x="216" y="20" width="88" height="100" rx="8" fill="#0d1117" stroke="#30363d"/>
<rect x="224" y="28" width="16" height="16" rx="8" fill="none" stroke="#30363d" stroke-width="2"/>
<rect x="224" y="52" width="72" height="6" rx="3" fill="#e6edf3" opacity="0.3"/>
<rect x="224" y="64" width="60" height="4" rx="2" fill="#8b949e" opacity="0.2"/>
<rect x="224" y="88" width="36" height="20" rx="6" fill="#6c757d" opacity="0.6"/>
<text x="242" y="102" text-anchor="middle" fill="white" font-size="10" font-weight="600" font-family="Inter">58%</text>
<!-- Bottom bar -->
<rect x="16" y="136" width="288" height="28" rx="8" fill="#2B76F7"/>
<text x="160" y="154" text-anchor="middle" fill="white" font-size="12" font-weight="600" font-family="Inter,sans-serif">🚀 Recherche starten (2)</text>
</svg>""",
    },
    {
        "title": "Automatische Analyse",
        "desc": (
            "Brand Scouter scrapt Websites, extrahiert Farben und Fonts, "
            "und generiert KI-gestützte strategische Briefings — alles automatisch."
        ),
        "svg": """<svg width="320" height="180" viewBox="0 0 320 180" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="320" height="180" rx="12" fill="#161b22"/>
<!-- Progress bar -->
<rect x="40" y="30" width="240" height="8" rx="4" fill="#1e2433"/>
<rect x="40" y="30" width="168" height="8" rx="4" fill="#2B76F7"/>
<text x="160" y="55" text-anchor="middle" fill="#8b949e" font-size="10" font-family="Inter">Scraped 3/5: Stripe</text>
<!-- Spinner (orange ring) -->
<circle cx="100" cy="110" r="24" fill="none" stroke="#1e2433" stroke-width="4"/>
<path d="M100 86 A24 24 0 0 1 124 110" stroke="#FF7043" stroke-width="4" stroke-linecap="round"/>
<!-- Color swatches appearing -->
<rect x="148" y="80" width="24" height="24" rx="6" fill="#2B76F7" opacity="0.9"/>
<rect x="178" y="80" width="24" height="24" rx="6" fill="#FF7043" opacity="0.9"/>
<rect x="208" y="80" width="24" height="24" rx="6" fill="#3FB950" opacity="0.9"/>
<rect x="238" y="80" width="24" height="24" rx="6" fill="#1e2433" stroke="#30363d" stroke-dasharray="3,2"/>
<!-- Font lines -->
<rect x="148" y="116" width="120" height="5" rx="2.5" fill="#e6edf3" opacity="0.5"/>
<rect x="148" y="128" width="90" height="4" rx="2" fill="#8b949e" opacity="0.3"/>
<rect x="148" y="138" width="100" height="4" rx="2" fill="#8b949e" opacity="0.3"/>
<!-- Sparkle -->
<text x="264" y="70" fill="#FF7043" font-size="16">✦</text>
</svg>""",
    },
    {
        "title": "Ergebnisse & Export",
        "desc": (
            "Entdecke die Brand Universe Map, vergleiche Farbpaletten, "
            "lies strategische Exposés und exportiere alles als HTML-Report."
        ),
        "svg": """<svg width="320" height="180" viewBox="0 0 320 180" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="320" height="180" rx="12" fill="#161b22"/>
<!-- Mini color wheel -->
<circle cx="100" cy="90" r="52" fill="none" stroke="#30363d" stroke-dasharray="4,4"/>
<circle cx="100" cy="90" r="34" fill="none" stroke="#30363d" stroke-dasharray="4,4"/>
<!-- Brand dots -->
<circle cx="72" cy="56" r="8" fill="#c850c0" stroke="#fff" stroke-width="2"/>
<circle cx="132" cy="106" r="8" fill="#2B76F7" stroke="#fff" stroke-width="2"/>
<circle cx="88" cy="128" r="10" fill="#FF7043" stroke="#FF7043" stroke-width="3" opacity="0.9"/>
<text x="88" y="150" text-anchor="middle" fill="#FF7043" font-size="8" font-weight="600" font-family="Inter">Your Brand</text>
<circle cx="118" cy="72" r="7" fill="#3FB950" stroke="#fff" stroke-width="2"/>
<!-- Report card -->
<rect x="176" y="24" width="120" height="132" rx="8" fill="#0d1117" stroke="#30363d"/>
<rect x="184" y="32" width="80" height="6" rx="3" fill="#e6edf3" opacity="0.7"/>
<rect x="184" y="44" width="60" height="4" rx="2" fill="#8b949e" opacity="0.4"/>
<!-- Mini palette row -->
<rect x="184" y="58" width="16" height="10" rx="3" fill="#2B76F7"/>
<rect x="204" y="58" width="16" height="10" rx="3" fill="#FF7043"/>
<rect x="224" y="58" width="16" height="10" rx="3" fill="#3FB950"/>
<rect x="244" y="58" width="16" height="10" rx="3" fill="#c850c0"/>
<!-- Text lines -->
<rect x="184" y="78" width="100" height="4" rx="2" fill="#8b949e" opacity="0.3"/>
<rect x="184" y="88" width="80" height="4" rx="2" fill="#8b949e" opacity="0.2"/>
<rect x="184" y="98" width="92" height="4" rx="2" fill="#8b949e" opacity="0.3"/>
<!-- Download button -->
<rect x="184" y="118" width="100" height="24" rx="6" fill="#2B76F7"/>
<text x="234" y="134" text-anchor="middle" fill="white" font-size="10" font-weight="600" font-family="Inter">📥 Download</text>
</svg>""",
    },
]


def show_onboarding():
    """
    Zeigt die Guided Tour. Blockiert die App via st.stop().
    Wird nur beim ersten Besuch gezeigt (session_state).
    """
    step = st.session_state.get("onboarding_step", 0)
    total = len(_ONBOARDING_STEPS)
    current = _ONBOARDING_STEPS[step]

    # Centered container
    _, col, _ = st.columns([1, 2, 1])
    with col:
        # Step counter badge
        st.markdown(
            f"""<div style="text-align:center;margin-bottom:8px;">
            <span style="background:linear-gradient(135deg,#2B76F7,#7C3AED);color:white;
            padding:4px 14px;border-radius:20px;font-size:12px;font-weight:600;">
            {step + 1} of {total}</span></div>""",
            unsafe_allow_html=True,
        )

        # Illustration
        st.markdown(
            f'<div style="display:flex;justify-content:center;margin:16px 0;">{current["svg"]}</div>',
            unsafe_allow_html=True,
        )

        # Title + Description
        st.markdown(f"### {current['title']}")
        st.markdown(f"<p style='color:#8b949e;font-size:15px;line-height:1.6;'>{current['desc']}</p>", unsafe_allow_html=True)

        # Navigation buttons
        btn_cols = st.columns([1, 1, 1])
        with btn_cols[0]:
            if step > 0:
                if st.button("← Zurück", use_container_width=True, key="onb_back"):
                    st.session_state.onboarding_step = step - 1
                    st.rerun()
        with btn_cols[1]:
            if st.button("Überspringen", use_container_width=True, key="onb_skip"):
                st.session_state.onboarding_done = True
                st.rerun()
        with btn_cols[2]:
            label = "Los geht's! 🚀" if step == total - 1 else "Weiter →"
            if st.button(label, type="primary", use_container_width=True, key="onb_next"):
                if step < total - 1:
                    st.session_state.onboarding_step = step + 1
                    st.rerun()
                else:
                    st.session_state.onboarding_done = True
                    st.rerun()

    st.stop()


# ============================================================
#  SECTION 3: UI HELPERS
# ============================================================

class ToastNotification:
    _T = """<div style="display:flex;align-items:center;gap:12px;padding:16px;
    background:rgba({rgb},0.1);border-left:4px solid {c};border-radius:12px;">
    {icon}<span style="color:{c};font-weight:600;">{txt}</span></div>"""

    @staticmethod
    def _r(msg, title, c, rgb, fn):
        st.markdown(ToastNotification._T.format(rgb=rgb, c=c, icon=fn(24), txt=f"{title}: {msg}" if title else msg), unsafe_allow_html=True)

    @staticmethod
    def success(m, title=None, **_): ToastNotification._r(m, title, "#3FB950", "63,185,80", get_success_icon)
    @staticmethod
    def error(m, title=None, **_): ToastNotification._r(m, title, "#F85149", "248,81,73", get_error_icon)
    @staticmethod
    def warning(m, title=None, **_): ToastNotification._r(m, title, "#FF7043", "255,112,67", get_warning_icon)
    @staticmethod
    def info(m, title=None, **_): ToastNotification._r(m, title, "#2B76F7", "43,118,247", get_info_icon)


@contextmanager
def pulse_loader(message="Loading..."):
    with st.spinner(message):
        yield

@contextmanager
def radar_scanner(message="Scanning...", submessage="", current=0, total=0):
    t = f"{message} ({current}/{total})" if total else message
    if submessage: t += f" - {submessage}"
    with st.spinner(t):
        yield

@contextmanager
def progress_indicator(message="Processing...", submessage="", **_):
    with st.spinner(f"{message} - {submessage}" if submessage else message):
        yield type("_N", (), {"update": lambda *a, **k: None})()


# ============================================================
#  SECTION 4: DEMO SCENARIOS
# ============================================================

DEMO_SCENARIOS = {
    "🚀 Tech Startup (SaaS)": {
        "briefing": "Innovative SaaS-Plattform für KI-gestützte Datenanalyse im B2B-Bereich.\n\nZielgruppe: Data Scientists, Business Analysts\nPositionierung: Modern, technologiegetrieben, benutzerfreundlich\nDifferenzierung: No-Code Interface für komplexe ML-Modelle\nMarkencharakter: Innovativ, vertrauenswürdig, zukunftsorientiert",
        "ref_url": "https://www.stripe.com", "project_name": "SaaS Startup Demo",
    },
    "🛒 E-Commerce (Fashion)": {
        "briefing": "Premium Online-Shop für nachhaltige Fashion & Lifestyle-Produkte.\n\nZielgruppe: 25-40 Jahre, umweltbewusst, urban\nPositionierung: Nachhaltigkeit trifft Design\nDifferenzierung: CO2-neutraler Versand, Transparente Lieferkette\nMarkencharakter: Authentisch, hochwertig, verantwortungsvoll",
        "ref_url": "https://www.allbirds.com", "project_name": "Fashion E-Commerce Demo",
    },
    "🎨 Kreativagentur (Digital)": {
        "briefing": "Digitale Kreativagentur mit Fokus auf Brand Identity & UX/UI Design.\n\nZielgruppe: Startups und Scale-ups im Tech-Bereich\nPositionierung: Strategisches Design, datengetrieben\nMarkencharakter: Kreativ, analytisch, partnerschaftlich",
        "ref_url": "https://www.metalab.com", "project_name": "Kreativagentur Demo",
    },
    "💼 B2B Software (Enterprise)": {
        "briefing": "Enterprise-Software für HR-Management und Talent-Akquise.\n\nZielgruppe: HR-Abteilungen in Großunternehmen (500+ MA)\nPositionierung: Professionell, skalierbar, compliance-sicher\nMarkencharakter: Verlässlich, kompetent, lösungsorientiert",
        "ref_url": "https://www.personio.com", "project_name": "Enterprise Software Demo",
    },
    "🏥 HealthTech (Digital Health)": {
        "briefing": "Digitale Gesundheitsplattform für Präventionsmedizin und Wellness.\n\nZielgruppe: Gesundheitsbewusste 30-55 Jahre, Krankenkassen als B2B-Partner\nPositionierung: Ganzheitliche Gesundheit, wissenschaftlich fundiert\nMarkencharakter: Vertrauensvoll, empathisch, wissenschaftlich",
        "ref_url": "https://www.headspace.com", "project_name": "HealthTech Demo",
    },
}


# ============================================================
#  SECTION 5: BRAND SCOUTER CORE
# ============================================================

class BrandScouter:
    _BROWSER_ARGS = ["--disable-blink-features=AutomationControlled", "--no-sandbox"]
    _UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    _TOKEN_LIMITS = {"claude-opus-4": 8192, "claude-sonnet-4": 8192, "claude-3-5": 8192, "claude-3-7": 8192, "claude-3-opus": 4096, "claude-3-haiku": 4096}

    def __init__(self, project_name, client_briefing="", ref_url="", model=None, api_key=None):
        self.project_name = project_name
        self.client_briefing = client_briefing
        self.ref_url = ref_url
        self.model = model or APP_CONFIG["default_model"]
        self.api_key = _resolve_api_key(api_key)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        safe = self.project_name.replace(" ", "_")
        self.base_path = Path(f"./projects/{safe}_{self.timestamp}")
        self.data_path = self.base_path / "data"
        self.industry_info = {}
        self.competitors = []
        self.competitor_data = {}
        self.ref_brand_data = None
        self.audit_log = []
        self.timing = {}
        self.start_time = time.time()
        self.api_call_count = 0

    @property
    def project_path(self):
        return self.base_path

    def log(self, msg, level="INFO"):
        now = datetime.now().strftime("%H:%M:%S")
        pfx = {"INFO": "[*]", "SUCCESS": "[+]", "ERROR": "[!]"}.get(level, "[*]")
        try: print(f"[{now}] {pfx} {msg}")
        except UnicodeEncodeError: print(f"[{now}] {pfx} {msg}".encode("ascii", "replace").decode())
        self.audit_log.append({"timestamp": now, "level": level, "message": msg})

    def initialize_project(self):
        self.log(f"Initialisiere: {self.project_name}")
        self.data_path.mkdir(parents=True, exist_ok=True)
        return self.base_path

    @staticmethod
    def get_available_claude_models(api_key):
        try:
            r = requests.get("https://api.anthropic.com/v1/models", headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"}, timeout=10)
            if r.status_code != 200: return []
            ms = [m for m in r.json().get("data", []) if "claude" in m.get("id", "").lower()]
            ms.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            return [{"id": m["id"], "display_name": m.get("display_name", m["id"])} for m in ms]
        except Exception: return []

    # --- AI ---
    def _max_tokens(self):
        for p, l in self._TOKEN_LIMITS.items():
            if self.model.startswith(p): return l
        return 4096

    def ask_ai(self, system_prompt, user_prompt, json_mode=False):
        if not self.api_key:
            return {"error": "Kein API Key."} if json_mode else "Error: Kein API Key."
        t0 = time.time()
        try:
            sys = system_prompt + (" WICHTIG: Antworte AUSSCHLIESSLICH mit validem JSON." if json_mode else "")
            resp = requests.post("https://api.anthropic.com/v1/messages", headers={
                "x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json",
            }, json={"model": self.model, "max_tokens": self._max_tokens(), "system": sys,
                     "messages": [{"role": "user", "content": user_prompt}]})
            if resp.status_code != 200:
                self.log(f"API Fehler: {resp.text}", "ERROR")
                return {"error": f"API {resp.status_code}"} if json_mode else f"API Error: {resp.text}"
            content = resp.json()["content"][0]["text"]
            self.api_call_count += 1
            self.timing[f"api_{self.api_call_count}"] = time.time() - t0
            if json_mode:
                clean = content.replace("```json", "").replace("```", "").strip()
                try: return json.loads(clean)
                except json.JSONDecodeError:
                    self.log(f"JSON Parse Error: {content[:80]}", "ERROR")
                    return {"error": "JSON Decode", "raw": content}
            return content
        except Exception as e:
            self.log(f"Connection Error: {e}", "ERROR")
            return {"error": str(e)} if json_mode else f"Error: {e}"

    # --- URL ---
    @staticmethod
    def _norm_url(url):
        return f"https://{url}" if url and not url.startswith("http") else url

    def _get_url_context(self, url):
        url = self._norm_url(url)
        if not url: return ""
        self.log(f"Kontext: {url}")
        try:
            with sync_playwright() as p:
                br = p.chromium.launch(headless=True)
                pg = br.new_page()
                pg.goto(url, wait_until="domcontentloaded", timeout=45000)
                c = pg.evaluate("""() => `Title: ${document.title} | Desc: ${document.querySelector('meta[name="description"]')?.content || ""} | Body: ${document.body.innerText.slice(0, 3000)}`""")
                br.close(); return c
        except Exception as e: return f"(Fehler: {e})"

    def _validate_url(self, url, timeout=5):
        try:
            url = self._norm_url(url)
            r = requests.head(url, timeout=timeout, allow_redirects=True)
            if 200 <= r.status_code < 400: return {"valid": True, "status": r.status_code, "error": None}
            return {"valid": False, "status": r.status_code, "error": f"HTTP {r.status_code}"}
        except requests.exceptions.SSLError:
            try:
                r = requests.head(url, timeout=timeout, allow_redirects=True, verify=False)
                if 200 <= r.status_code < 400: return {"valid": True, "status": r.status_code, "error": "SSL-Warning"}
            except Exception: pass
            return {"valid": False, "status": None, "error": "SSL"}
        except requests.exceptions.Timeout: return {"valid": False, "status": None, "error": "Timeout"}
        except Exception as e: return {"valid": False, "status": None, "error": str(e)[:50]}

    # --- Briefing Upload ---
    @staticmethod
    def extract_text_from_pdf(b):
        try:
            from pypdf import PdfReader
            return "\n".join(pg.extract_text() for pg in PdfReader(io.BytesIO(b)).pages).strip()
        except Exception as e: return f"[PDF: {e}]"

    @staticmethod
    def extract_text_from_docx(b):
        try:
            from docx import Document
            doc = Document(io.BytesIO(b))
            return "\n".join(p.text for p in doc.paragraphs).strip()
        except Exception as e: return f"[DOCX: {e}]"

    @staticmethod
    def process_uploaded_briefing(f):
        d = f.read(); n = f.name.lower()
        if n.endswith(".pdf"): return BrandScouter.extract_text_from_pdf(d)
        if n.endswith(".docx"): return BrandScouter.extract_text_from_docx(d)
        return "[Format nicht unterstützt]"

    # --- Competitor Discovery ---
    def suggest_competitors_with_fit_scores(self, max_competitors=30, min_valid=3):
        self.log("SCHRITT 1: Referenz-Kontext")
        ctx = self._get_url_context(self.ref_url) if self.ref_url else ""
        self.log("SCHRITT 2: AI Wettbewerber-Identifikation")
        sys_p = """Du bist ein Senior Markenstratege. Identifiziere Wettbewerber mit professioneller Web-Präsenz.
NUR etablierte Marken mit funktionierenden Websites. URLs vollständig (https://...).
Fit-Score 50-100%: Business Modell 40%, Produkt 30%, Zielgruppe 30%."""
        usr_p = f"""URL: {self.ref_url}\nWebsite: {ctx[:2000] if ctx else '[nicht erreichbar]'}\n\nBRIEFING:\n{self.client_briefing}\n
Identifiziere bis zu {max_competitors} Wettbewerber als JSON:
{{"branche": "...", "competitors": [{{"name": "...", "url": "https://...", "fit_score": 85, "reasoning": "..."}}]}}"""
        data = self.ask_ai(sys_p, usr_p, json_mode=True)
        if not isinstance(data, dict) or "competitors" not in data:
            return {"branche": "Unbekannt", "competitors": []}
        cands = data.get("competitors", [])
        self.log(f"✓ {len(cands)} Kandidaten", "SUCCESS")

        self.log("SCHRITT 3: URL-Validierung")
        valid, inv = self._validate_parallel(cands)
        self.log(f"✓ {len(valid)} valide, {len(inv)} ungültig", "SUCCESS")
        if len(valid) < min_valid:
            self.log("FALLBACK")
            tested = [c["name"] for c in cands]
            fb = self.ask_ai(sys_p, f"Alternative Wettbewerber (vermeide: {', '.join(tested)}). Gleiches JSON.", json_mode=True)
            if isinstance(fb, dict) and "competitors" in fb:
                v2, _ = self._validate_parallel(fb["competitors"])
                valid.extend(v2)
        valid.sort(key=lambda x: x.get("fit_score", 0), reverse=True)
        return {"branche": data.get("branche", "Unbekannt"), "competitors": valid[:max_competitors]}

    def _validate_parallel(self, comps):
        def check(c):
            r = self._validate_url(c.get("url", ""), 8)
            c["url_valid"] = r["valid"]; c["url_error"] = r.get("error")
            return c
        done = []
        with ThreadPoolExecutor(max_workers=10) as ex:
            for f in as_completed({ex.submit(check, c): c for c in comps}):
                c = f.result(); done.append(c)
                self.log(f"{'✓' if c['url_valid'] else '✗'} {c['name']}")
        return [c for c in done if c["url_valid"]], [c for c in done if not c["url_valid"]]

    # --- Design Asset Extraction ---
    def extract_design_assets(self, brand_obj):
        name, url = brand_obj["name"], brand_obj["url"]
        folder = self.data_path / name.replace(" ", "_")
        (folder / "assets" / "icons").mkdir(parents=True, exist_ok=True)
        (folder / "images").mkdir(parents=True, exist_ok=True)
        if not url or not url.startswith("http"):
            self.competitor_data[name] = {"error": "Invalid URL"}; return
        self.log(f"Scraping: {name}")
        try:
            result = self._pw_scrape(name, url, folder)
            if result:
                self.competitor_data[name] = result
                self._save_cache(name, result)
                self.log(f"OK: {len(result.get('images', []))} Bilder", "SUCCESS"); return
        except Exception as e:
            self.log(f"Playwright-Fehler {name}: {e}", "ERROR")
        fb = self._bs_scrape(name, url, folder)
        if fb:
            self.competitor_data[name] = fb; self._save_cache(name, fb)
        else:
            self.competitor_data[name] = {"error": "Scraping fehlgeschlagen"}

    def _pw_scrape(self, name, url, folder):
        with sync_playwright() as p:
            br = p.chromium.launch(headless=True, args=self._BROWSER_ARGS)
            ctx = br.new_context(user_agent=self._UA, viewport={"width": 1920, "height": 1080}, ignore_https_errors=True)
            ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
            pg = ctx.new_page()
            try:
                pg.goto(url, wait_until="domcontentloaded", timeout=60000)
                self._scroll(pg); time.sleep(2)
            except Exception as e:
                self.log(f"Nav {name}: {e}", "INFO")
            dd = self._extract_dd(pg)
            logo = self._get_logo(pg, url, folder)
            icons = self._get_icons(pg, url, folder)
            videos = self._get_videos(pg, url)
            imgs = self._get_imgs(pg, url, folder)
            if not logo:
                try:
                    ss = folder / "screenshot.png"; pg.screenshot(path=str(ss), full_page=False); logo = str(ss)
                except Exception: pass
            raw = dd.get("colors", []); wt = dd.get("color_weights", {})
            filtered = self._filter_brand_colors(raw, wt)
            ctx.close(); br.close()
            return {"colors": filtered, "raw_colors": raw, "color_weights": wt,
                    "fonts": dd.get("fonts", []), "images": imgs, "icons": icons,
                    "videos": videos, "logo": logo, "url": url, "folder": str(folder),
                    "description": dd.get("description", "")}

    def _scroll(self, pg):
        try:
            pg.evaluate("""async()=>{await new Promise(r=>{let t=0;const i=setInterval(()=>{window.scrollBy(0,300);t+=300;if(t>=document.body.scrollHeight||t>10000){clearInterval(i);r();}},100);})}""")
        except Exception: pass

    def _extract_dd(self, pg):
        for _ in range(3):
            try:
                return pg.evaluate("""()=>{
const cd=new Map(),fn=new Set();
const hx=c=>{if(!c)return null;const m=c.match(/^rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);return m?"#"+("0"+parseInt(m[1]).toString(16)).slice(-2)+("0"+parseInt(m[2]).toString(16)).slice(-2)+("0"+parseInt(m[3]).toString(16)).slice(-2):c;};
const ad=(c,w)=>{if(!c||c==='rgba(0, 0, 0, 0)')return;const h=hx(c);if(h&&h.length>=4)cd.set(h,(cd.get(h)||0)+w);};
try{for(const s of document.styleSheets){try{for(const r of s.cssRules){if(r.style)for(let i=0;i<r.style.length;i++){const p=r.style[i];if(p.startsWith('--')&&(p.includes('color')||p.includes('brand')||p.includes('primary'))){const v=r.style.getPropertyValue(p).trim();if(v.startsWith('#')||v.startsWith('rgb'))ad(v,10);}}}}catch(e){}}}catch(e){}
document.querySelectorAll('[class*="brand"],[class*="primary"]').forEach(el=>{try{const s=getComputedStyle(el);ad(s.backgroundColor,5);ad(s.color,5);}catch(e){}});
document.querySelectorAll('button,.btn,[class*="button"],[class*="cta"]').forEach(el=>{try{const s=getComputedStyle(el);ad(s.backgroundColor,3);ad(s.color,3);}catch(e){}});
document.querySelectorAll('h1,h2,h3,header,nav').forEach(el=>{try{const s=getComputedStyle(el);ad(s.backgroundColor,2);ad(s.color,2);}catch(e){}});
document.querySelectorAll('body,a,p,footer').forEach(el=>{try{const s=getComputedStyle(el);ad(s.backgroundColor,1);ad(s.color,1);if(s.fontFamily)fn.add(s.fontFamily.split(',')[0].replace(/['"]/g,'').trim());}catch(e){}});
const cw={};cd.forEach((w,c)=>cw[c]=w);
return{colors:Array.from(cd.keys()),color_weights:cw,fonts:Array.from(fn).slice(0,10),description:document.querySelector('meta[name="description"]')?.content||""};}""")
            except Exception: time.sleep(2)
        return {"colors": [], "color_weights": {}, "fonts": [], "description": ""}

    def _get_logo(self, pg, url, folder):
        for sel in ['img[alt*="logo" i]','img[class*="logo" i]','header img:first-of-type','.logo img']:
            el = pg.query_selector(sel)
            if el:
                src = el.get_attribute("src")
                if src and not src.startswith("data:"):
                    path = self._dl_img(urljoin(url, src), folder / "logo")
                    if path: return path
        return None

    def _get_icons(self, pg, url, folder):
        icons = []; d = folder / "assets" / "icons"
        for sel in ['link[rel="icon"]','link[rel="shortcut icon"]','link[rel="apple-touch-icon"]']:
            el = pg.query_selector(sel)
            if el:
                hr = el.get_attribute("href")
                if hr and not hr.startswith("data:"):
                    p = self._dl_img(urljoin(url, hr), d / "favicon")
                    if p: icons.append(p); break
        for i, svg in enumerate(pg.query_selector_all("svg")[:10]):
            try:
                h = svg.inner_html()
                if h and len(h) < 50000:
                    p = d / f"icon_{i}.svg"; p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg">{h}</svg>', encoding="utf-8"); icons.append(str(p))
            except Exception: continue
        return icons

    def _get_videos(self, pg, url):
        vids = []
        for i, v in enumerate(pg.query_selector_all("video")[:5]):
            try:
                vd = {"type": "html5", "index": i}
                s = v.get_attribute("src")
                if not s:
                    src_el = v.query_selector("source")
                    if src_el: s = src_el.get_attribute("src")
                if s: vd["url"] = urljoin(url, s)
                po = v.get_attribute("poster")
                if po: vd["thumbnail_url"] = urljoin(url, po)
                vids.append(vd)
            except Exception: continue
        for ifr in pg.query_selector_all('iframe[src*="youtube.com"],iframe[src*="youtu.be"]')[:3]:
            try:
                s = ifr.get_attribute("src")
                if not s: continue
                vd = {"type": "youtube", "url": s, "index": len(vids)}
                m = re.search(r'(?:embed/|v=|youtu\.be/)([a-zA-Z0-9_-]{11})', s)
                if m: vd["video_id"] = m.group(1); vd["thumbnail_url"] = f"https://img.youtube.com/vi/{m.group(1)}/maxresdefault.jpg"
                vids.append(vd)
            except Exception: continue
        return vids

    def _get_imgs(self, pg, url, folder):
        imgs = []
        for i, im in enumerate(pg.query_selector_all("img")[:20]):
            try:
                s = im.get_attribute("src")
                if not s or s.startswith("data:") or "pixel" in s.lower(): continue
                full = urljoin(url, s)
                if not any(e in full.lower() for e in [".jpg", ".png", ".webp", ".svg"]): continue
                r = requests.get(full, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
                if r.status_code == 200:
                    ext = os.path.splitext(urlparse(full).path)[1] or ".png"
                    p = folder / "images" / f"asset_{i}{ext}"; p.write_bytes(r.content); imgs.append(str(p))
            except Exception: continue
        return imgs

    def _dl_img(self, url, dest_stem):
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
            if r.status_code != 200: return None
            Image.open(io.BytesIO(r.content)).verify()
            ext = os.path.splitext(urlparse(url).path)[1] or ".png"
            p = dest_stem.parent / f"{dest_stem.name}{ext}"; p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(r.content); return str(p)
        except Exception: return None

    def _bs_scrape(self, name, url, folder):
        try:
            self.log(f"Fallback: BS4 für {name}")
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30); r.raise_for_status()
            soup = BeautifulSoup(r.content, "html.parser")
            colors, fonts = [], set()
            for el in soup.find_all(style=True):
                sty = el.get("style", "")
                colors.extend(re.findall(r"#[0-9A-Fa-f]{6}", sty))
                m = re.search(r"font-family:\s*([^;]+)", sty, re.I)
                if m: fonts.add(m.group(1).strip().strip("\"'"))
            desc = ""
            meta = soup.find("meta", attrs={"name": "description"})
            if meta: desc = meta.get("content", "")
            logo = None
            for lg in [soup.find("img", class_=re.compile("logo", re.I)), soup.find("img", alt=re.compile("logo", re.I))]:
                if lg and lg.get("src") and not lg["src"].startswith("data:"):
                    p = self._dl_img(urljoin(url, lg["src"]), folder / "logo")
                    if p: logo = p; break
            imgs = []
            for i, im in enumerate(soup.find_all("img")[:10]):
                s = im.get("src")
                if s and not s.startswith("data:"):
                    try:
                        rr = requests.get(urljoin(url, s), headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
                        if rr.status_code == 200:
                            ext = os.path.splitext(urlparse(urljoin(url, s)).path)[1] or ".png"
                            p = folder / "images" / f"asset_{i}{ext}"; p.write_bytes(rr.content); imgs.append(str(p))
                    except Exception: continue
            return {"colors": list(set(colors))[:20], "raw_colors": colors, "color_weights": {},
                    "fonts": list(fonts)[:5], "images": imgs, "icons": [], "videos": [],
                    "logo": logo, "url": url, "folder": str(folder), "description": desc[:200]}
        except Exception as e:
            self.log(f"BS4 Fehler: {e}", "ERROR"); return None

    # --- Reference Brand ---
    def extract_ref_brand_assets(self):
        url = self._norm_url(self.ref_url)
        if not url or not url.startswith("http"): return
        self.log(f"Referenz-Assets: {url}")
        tk = f"__ref__{self.project_name}"
        self.extract_design_assets({"name": tk, "url": url})
        if tk in self.competitor_data and "error" not in self.competitor_data[tk]:
            self.ref_brand_data = self.competitor_data.pop(tk)
            self.ref_brand_data["display_name"] = self.project_name or "Eigene Marke"
            self.ref_brand_data["url"] = self.ref_url
            self.log(f"✓ Ref: {len(self.ref_brand_data.get('colors', []))} Farben", "SUCCESS")
            self._create_ref_briefing()
        else:
            self.competitor_data.pop(tk, None); self.ref_brand_data = None

    def _create_ref_briefing(self):
        if not self.ref_brand_data: return
        dn = self.ref_brand_data.get("display_name", "Eigene Marke")
        c = self.ref_brand_data.get("colors", []); f = self.ref_brand_data.get("fonts", [])[:3]
        content = self.ask_ai("Du bist ein erfahrener Brand Strategist. Markdown.", f"""REFERENZ-MARKE: {dn}
URL: {self.ref_url} | Branche: {self.industry_info.get('branche', '?')}
Farben: {c} | Fonts: {f} | Briefing: {self.client_briefing[:500]}
Analysiere: Archetyp, visuelle Strategie, Stärken, Optimierung. Max 400 Wörter.""")
        d = self.data_path / dn.replace(" ", "_"); d.mkdir(parents=True, exist_ok=True)
        bp = d / "briefing.md"; bp.write_text(content, encoding="utf-8")
        self.ref_brand_data["briefing_path"] = str(bp)
        s = self.ask_ai("Brand Copywriter.", f"2-3 Satz Kurzbeschreibung für {dn}. Max 200 Zeichen.")
        self.ref_brand_data["summary"] = s.strip()

    # --- Concurrent Scraping ---
    def extract_design_assets_concurrent(self, comps, max_workers=3, progress_callback=None):
        done = 0
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futs = {ex.submit(self.extract_design_assets, c): c for c in comps}
            for f in as_completed(futs):
                done += 1; comp = futs[f]
                try:
                    f.result()
                    if progress_callback: progress_callback(done, len(comps), comp["name"])
                except Exception as e: self.log(f"Error {comp['name']}: {e}", "ERROR")

    # --- Strategic Briefing ---
    def create_strategic_briefing(self, brand_name):
        data = self.competitor_data.get(brand_name, {})
        if "error" in data: return
        c = data.get("colors", []); f = data.get("fonts", [])[:3]; d = data.get("description", "")[:200]
        content = self.ask_ai("Brand Strategist. Markdown.", f"""BRAND: {brand_name}
Branche: {self.industry_info.get('branche')} | Farben: {c} | Fonts: {f} | Meta: {d}
Analysiere: Archetyp, Strategie, Differenzierung. Max 300 Wörter.""")
        p = self.data_path / brand_name.replace(" ", "_") / "briefing.md"
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")
        s = self.ask_ai("Brand Copywriter.", f"2-3 Satz für {brand_name}. Farben: {c[:3]}. Max 200 Zeichen.")
        self.competitor_data[brand_name]["summary"] = s.strip()

    # --- Color Processing ---
    @staticmethod
    def _hex_to_hsv(hx):
        hx = hx.lstrip("#")
        try:
            r, g, b = (int(hx[i:i+2], 16) for i in (0, 2, 4))
            return colorsys.rgb_to_hsv(r/255, g/255, b/255)
        except: return (0, 0, 0)

    @staticmethod
    def _hex_to_rgb(hx):
        hx = hx.lstrip("#")
        try: return tuple(int(hx[i:i+2], 16) for i in (0, 2, 4))
        except: return (0, 0, 0)

    def _filter_brand_colors(self, color_list, color_weights):
        if not color_list: return []
        cd = []
        for hx in color_list:
            if not hx.startswith("#") or len(hx) != 7: continue
            h, s, v = self._hex_to_hsv(hx)
            if v < 0.10 or v > 0.95 or (s < 0.05 and not (s < 0.15 and 0.3 < v < 0.7)): continue
            cd.append({"hex": hx, "h": h, "s": s, "v": v, "weight": color_weights.get(hx, 1)})
        if not cd: return []
        X = np.array([[np.sin(c["h"]*2*np.pi), np.cos(c["h"]*2*np.pi), c["s"], c["v"]] for c in cd])
        nc = min(max(len(cd)//3, 6), 12)
        try: labels = KMeans(n_clusters=nc, random_state=42, n_init=10).fit_predict(X)
        except: cd.sort(key=lambda c: c["weight"]*c["s"]*(1-abs(c["v"]-0.6)), reverse=True); return [c["hex"] for c in cd[:8]]
        reps = []
        for cid in range(nc):
            cl = [c for i, c in enumerate(cd) if labels[i] == cid]
            if cl:
                for c in cl: c["score"] = c["weight"]*c["s"]*(1-abs(c["v"]-0.6))
                reps.append(max(cl, key=lambda c: c["score"]))
        reps.sort(key=lambda c: c["score"], reverse=True)
        final, hd, hl, hn = [], False, False, False
        for c in reps:
            if c["v"] < 0.4 and not hd: final.insert(0, c); hd = True
            elif c["v"] > 0.7 and not hl: final.insert(min(1, len(final)), c); hl = True
            elif c["s"] < 0.2 and not hn: final.append(c); hn = True
            elif len(final) < 8: final.append(c)
        for c in reps:
            if c not in final and len(final) < 8: final.append(c)
        return [c["hex"] for c in final[:8]]

    def _get_dominant_brand_color(self, hex_list):
        """Findet die dominante Brand-Farbe. WENIGER aggressiv als vorher — gibt immer etwas zurück."""
        if not hex_list: return None
        candidates = []
        for hx in hex_list:
            if not hx.startswith("#") or len(hx) != 7: continue
            h, s, v = self._hex_to_hsv(hx)
            score = s * v * (1 - abs(v - 0.6))
            candidates.append((score, hx, h, s, v))
        if not candidates: return None
        candidates.sort(reverse=True)
        best = candidates[0]
        # KEIN strenger Filter mehr — auch graue/dunkle Farben werden geplottet
        return best if best[0] > 0 else (0.01, best[1], best[2], best[3], best[4])

    # --- Cache ---
    def _save_cache(self, name, data):
        try:
            f = self.data_path / name.replace(" ", "_")
            c = {"timestamp": datetime.now().isoformat(), "colors": data.get("colors", []),
                 "raw_colors": data.get("raw_colors", []), "color_weights": data.get("color_weights", {}),
                 "fonts": data.get("fonts", []), "url": data.get("url", ""),
                 "description": data.get("description", ""),
                 "images": [Path(p).name for p in data.get("images", []) if isinstance(p, str)],
                 "logo": Path(data["logo"]).name if data.get("logo") else None}
            (f / "design_data.json").write_text(json.dumps(c, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception: pass

    # --- Audit ---
    def create_audit_report(self):
        met = self._calc_metrics()
        p = self.base_path / "system_audit.md"
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(f"# System Audit\n**Projekt:** {self.project_name} | **Datum:** {datetime.now():%d.%m.%Y %H:%M}\n")
                f.write(f"**Modell:** {self.model} | **Laufzeit:** {met['runtime']//60:.0f}m {met['runtime']%60:.0f}s\n\n")
                f.write(f"| Metrik | Wert |\n|---|---|\n| Wettbewerber | {met['total']} |\n| Erfolg | {met['ok']}/{met['total']} |\n| API Calls | {self.api_call_count} |\n\n")
                f.write("| Brand | Farben | Fonts | Bilder | Status |\n|---|---|---|---|---|\n")
                for q in met["qd"]: f.write(f"| {q['b']} | {q['c']} | {q['f']} | {q['i']} | {q['s']} |\n")
                f.write("\n```\n")
                for e in self.audit_log: f.write(f"{e['timestamp']} {e['level']} {e['message']}\n")
                f.write("```\n")
        except Exception as e: self.log(f"Audit Fehler: {e}", "ERROR")

    def _calc_metrics(self):
        t = len(self.competitors)
        ok = sum(1 for d in self.competitor_data.values() if "error" not in d and d.get("colors"))
        qd = []
        for n, d in self.competitor_data.items():
            if "error" in d: qd.append({"b": n, "c": 0, "f": 0, "i": 0, "s": "❌"})
            else: qd.append({"b": n, "c": len(d.get("colors", [])), "f": len(d.get("fonts", [])), "i": len(d.get("images", [])), "s": "✓"})
        return {"total": t, "ok": ok, "qd": qd, "runtime": time.time()-self.start_time}

    # ----------------------------------------------------------
    #  Brand Universe – UNIFIED (HTML mit Farbrad + Dots)
    # ----------------------------------------------------------
    def _collect_universe_brands(self):
        """Sammelt ALLE Brands (Competitors + Referenz) für die Universe-Darstellung."""
        brands = []
        def add(name, data, is_ref=False):
            best = self._get_dominant_brand_color(data.get("colors", []))
            if not best: return
            _, hx, h, s, v = best
            rp = 15 + s * 30
            a = h * 2 * math.pi
            brands.append({
                "name": name, "color": hx,
                "left": round(50 + rp * math.sin(a), 2),
                "top": round(50 - rp * math.cos(a), 2),
                "colors": data.get("colors", [])[:6],
                "fonts": data.get("fonts", [])[:3],
                "saturation": round(s, 3), "hue": round(h, 3),
                "isRef": is_ref,
            })
        for name, data in self.competitor_data.items():
            if "error" not in data and data.get("colors"):
                add(name, data)
        if self.ref_brand_data and self.ref_brand_data.get("colors"):
            add(self.ref_brand_data.get("display_name", "Eigene Marke"), self.ref_brand_data, True)
        return brands

    def generate_brand_universe_html(self):
        """Interaktive Brand Universe Map — Farbrad + Dots + Details-Panel."""
        brands = self._collect_universe_brands()
        brands_json = json.dumps(brands)
        return _UNIVERSE_TEMPLATE.replace("__BRANDS_DATA__", brands_json)

    def _build_universe_svg_for_report(self):
        """Statische SVG-Version mit Farbrad-Hintergrund für den HTML-Report."""
        w, h = 500, 500
        cx, cy, mr = w/2, h/2, w*0.42
        # Farbrad als SVG Kreissegmente (12 Sektoren)
        wheel = ""
        hue_colors = ["#ff0000","#ff8000","#ffff00","#80ff00","#00ff00","#00ff80","#00ffff","#0080ff","#0000ff","#8000ff","#ff00ff","#ff0080"]
        for i, col in enumerate(hue_colors):
            a1 = i * 30 * math.pi / 180
            a2 = (i + 1) * 30 * math.pi / 180
            x1, y1 = cx + mr * math.sin(a1), cy - mr * math.cos(a1)
            x2, y2 = cx + mr * math.sin(a2), cy - mr * math.cos(a2)
            wheel += f'<path d="M{cx},{cy} L{x1:.1f},{y1:.1f} A{mr},{mr} 0 0,1 {x2:.1f},{y2:.1f} Z" fill="{col}" opacity="0.15"/>\n'
        # Fade to center
        wheel += f'<circle cx="{cx}" cy="{cy}" r="{mr}" fill="url(#centerFade)"/>\n'

        # Hilfskreise
        grid = ""
        for frac in [0.33, 0.66, 1.0]:
            r = mr * frac
            grid += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2a2f45" stroke-width="1" stroke-dasharray="4,4"/>\n'
        grid += f'<line x1="{cx}" y1="{cy-mr}" x2="{cx}" y2="{cy+mr}" stroke="#2a2f45" stroke-width="1"/>\n'
        grid += f'<line x1="{cx-mr}" y1="{cy}" x2="{cx+mr}" y2="{cy}" stroke="#2a2f45" stroke-width="1"/>\n'

        # Dots
        dots = ""
        for b in self._collect_universe_brands():
            rf = 0.15 + b["saturation"] * 0.30
            a = b["hue"] * 2 * math.pi
            x = cx + mr * rf * math.sin(a) / 0.45
            y = cy - mr * rf * math.cos(a) / 0.45
            short = b["name"][:14] + "…" if len(b["name"]) > 14 else b["name"]
            if b["isRef"]:
                dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="{b["color"]}" stroke="#FF7043" stroke-width="3"/>\n'
                dots += f'<text x="{x:.1f}" y="{y+30:.1f}" text-anchor="middle" fill="#FF7043" font-size="11" font-weight="600">{short}</text>\n'
            else:
                dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{b["color"]}" stroke="#fff" stroke-width="2" opacity="0.9"/>\n'
                dots += f'<text x="{x:.1f}" y="{y+26:.1f}" text-anchor="middle" fill="#8b949e" font-size="10">{short}</text>\n'

        return f'''<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:500px;">
<defs><radialGradient id="centerFade"><stop offset="0%" stop-color="#0d1117" stop-opacity="0.9"/>
<stop offset="60%" stop-color="#0d1117" stop-opacity="0.3"/><stop offset="100%" stop-color="#0d1117" stop-opacity="0"/></radialGradient></defs>
<rect width="{w}" height="{h}" rx="16" fill="#0d1117"/>{wheel}{grid}{dots}</svg>'''

    # --- Key Insights ---
    def _gen_insights(self):
        bs = []
        all_b = list(self.competitor_data.items())
        if self.ref_brand_data: all_b.insert(0, (self.ref_brand_data.get("display_name", "?"), self.ref_brand_data))
        for n, d in all_b:
            if "error" not in d: bs.append({"name": n, "colors": d.get("colors", [])[:5], "summary": d.get("summary", "")[:120]})
        if not bs: return {"differentiation_opportunities": [], "color_trends": "", "font_patterns": "", "market_position_summary": ""}
        r = self.ask_ai("Senior Brand Strategist. NUR JSON.", f"""Marken: {json.dumps(bs, ensure_ascii=False)}
Branche: {self.industry_info.get('branche', '?')}
JSON: {{"differentiation_opportunities":["..."],"color_trends":"...","font_patterns":"...","market_position_summary":"..."}}""", json_mode=True)
        return r if isinstance(r, dict) and "error" not in r else {"differentiation_opportunities": [], "color_trends": "", "font_patterns": "", "market_position_summary": ""}

    # --- Reports ---
    def generate_brand_report_html(self):
        ins = self._gen_insights()
        usvg = self._build_universe_svg_for_report()
        bex = {}
        for n in self.competitor_data:
            if "error" in self.competitor_data[n]: continue
            bp = self.data_path / n.replace(" ", "_") / "briefing.md"
            if bp.exists():
                try: bex[n] = bp.read_text(encoding="utf-8")[:800]
                except: pass
        html = self._build_report(ins, usvg, bex)
        try: (self.base_path / "brand_report.html").write_text(html, encoding="utf-8")
        except Exception as e: self.log(f"Report Fehler: {e}", "ERROR")
        return html

    def _build_report(self, ins, usvg, bex):
        dt = datetime.now().strftime("%d.%m.%Y")
        ind = self.industry_info.get("branche", "Marktanalyse")
        logo = LOGO_SVG.replace('width="512"', 'width="36"').replace('height="512"', 'height="36"')
        parts = [_REPORT_HEAD.replace("{{T}}", self.project_name)]
        parts.append(f'<div class="rw"><header class="rh"><div class="hl"><div>{logo}</div><div><h1>{self.project_name}</h1><p class="rs">Brand Analysis · {ind}</p></div></div><span class="rd">{dt}</span></header>')
        # Ref
        if self.ref_brand_data and "error" not in self.ref_brand_data:
            ref = self.ref_brand_data; rn = ref.get("display_name", "?")
            rc = "".join(f'<div class="cd" style="background:{c}"></div>' for c in ref.get("colors", [])[:8])
            parts.append(f'<section class="sc"><span class="sb">YOUR BRAND</span><div class="rc"><h2>{rn}</h2><p class="ri">{ref.get("summary","")}</p><div class="cr">{rc}</div></div></section>')
        # Competitors
        cards = ""
        for n, d in self.competitor_data.items():
            if "error" in d: continue
            cc = "".join(f'<div class="cs" style="background:{c}"></div>' for c in d.get("colors", [])[:5])
            cards += f'<div class="cc"><h3>{n}</h3><p class="cm">{d.get("summary","")[:120]}</p><div class="cr">{cc}</div></div>'
        if cards: parts.append(f'<section class="sc"><h2 class="st">Competitive Landscape</h2><div class="cg">{cards}</div></section>')
        # Universe
        if usvg: parts.append(f'<section class="sc"><h2 class="st">Brand Universe</h2><div style="display:flex;justify-content:center">{usvg}</div></section>')
        # Insights
        op = "".join(f"<li>{o}</li>" for o in ins.get("differentiation_opportunities", []))
        parts.append(f'<section class="sc"><h2 class="st">Key Insights</h2><div class="ig"><div class="ic"><h3>Opportunities</h3><ul>{op}</ul></div><div class="ic"><h3>Trends</h3><p>{ins.get("color_trends","")}</p></div></div></section>')
        # Deep dives
        if bex:
            acc = "".join(f'<details class="dd"><summary>{n}</summary><div class="dc">{e}</div></details>' for n, e in bex.items())
            parts.append(f'<section class="sc"><h2 class="st">Deep Dives</h2>{acc}</section>')
        parts.append(f'<footer class="rf"><span>Brand Scouter · {dt} · {self.model}</span></footer></div></body></html>')
        return "\n".join(parts)

    # --- Palette View (Streamlit) ---
    def generate_palette_view(self):
        st.subheader("🎨 Brand Color Analysis")
        st.divider()
        st.subheader("🌌 Brand Universe Map")
        html = self.generate_brand_universe_html()
        if html:
            import streamlit.components.v1 as components
            components.html(html, height=720, scrolling=False)
        else:
            st.info("Nicht genügend Daten.")
        st.divider()
        for name, data in self.competitor_data.items():
            if "error" in data or not data.get("colors"): continue
            colors = data["colors"]
            st.markdown(f"### {name}")
            cols = st.columns(min(len(colors), 8))
            for i, hx in enumerate(colors[:8]):
                with cols[i]:
                    st.markdown(f"<div style='background:{hx};height:60px;border-radius:8px;border:2px solid rgba(255,255,255,0.1);'></div><div style='font-size:10px;font-family:monospace;text-align:center;color:#8b949e;'>{hx}</div>", unsafe_allow_html=True)
            hsv = [self._hex_to_hsv(c) for c in colors]
            st.caption(f"✓ {len(colors)} Farben | Sättigung Ø {sum(v[1] for v in hsv)/len(hsv):.0%} | Helligkeit Ø {sum(v[2] for v in hsv)/len(hsv):.0%}")
            st.divider()

    @staticmethod
    def _b64(path, max_kb=500):
        try:
            p = Path(path)
            if not p.exists() or p.stat().st_size > max_kb*1024: return ""
            mime = {".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".svg":"image/svg+xml",".webp":"image/webp"}.get(p.suffix.lower(),"image/png")
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
        except: return ""


# ============================================================
#  SECTION 6: HTML TEMPLATES
# ============================================================

_REPORT_HEAD = """<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><title>{{T}}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0a0e1a;--sf:#161b22;--bd:#2a2f45;--tx:#e6edf3;--mt:#8b949e;--pr:#2B76F7;--ac:#FF7043;--rd:12px}
body{background:linear-gradient(135deg,var(--bg),#1a1f35);color:var(--tx);font-family:'Inter',sans-serif;line-height:1.6}
.rw{max-width:1100px;margin:0 auto;padding:40px 32px}
.rh{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:32px;border-bottom:1px solid var(--bd);margin-bottom:40px}
.hl{display:flex;align-items:center;gap:16px} .hl h1{font-size:28px;font-weight:800}
.rs{font-size:14px;color:var(--mt)} .rd{font-size:13px;color:var(--mt)}
.sc{margin-bottom:48px} .st{font-size:20px;font-weight:700;margin-bottom:16px;padding-bottom:8px;border-bottom:2px solid var(--ac);display:inline-block}
.sb{display:inline-block;background:var(--ac);color:#fff;font-size:11px;font-weight:700;padding:4px 12px;border-radius:6px;margin-bottom:12px}
.rc{background:var(--sf);border:2px solid var(--ac);border-radius:16px;padding:24px} .rc h2{font-size:22px}
.ri{font-size:14px;color:var(--ac);font-style:italic;margin:8px 0 16px}
.cr{display:flex;gap:6px;flex-wrap:wrap} .cd{width:28px;height:28px;border-radius:50%;border:2px solid rgba(255,255,255,.15)}
.cs{width:18px;height:18px;border-radius:50%;border:1.5px solid rgba(255,255,255,.1)}
.cg{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px}
.cc{background:var(--sf);border:1px solid var(--bd);border-radius:16px;padding:20px;transition:border-color .2s} .cc:hover{border-color:var(--pr)}
.cc h3{font-size:16px;margin-bottom:8px} .cm{font-size:13px;color:var(--mt);margin-bottom:12px}
.ig{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.ic{background:var(--sf);border:1px solid var(--bd);border-radius:var(--rd);padding:20px}
.ic h3{font-size:14px;color:var(--ac);margin-bottom:10px} .ic p{font-size:13px;color:var(--mt)}
.ic ul{list-style:none;padding:0} .ic li{font-size:13px;color:var(--mt);padding:6px 0;border-bottom:1px solid var(--bd)}
.ic li::before{content:"→ ";color:var(--ac)}
.dd{background:var(--sf);border:1px solid var(--bd);border-radius:var(--rd);margin-bottom:8px;overflow:hidden}
.dd summary{padding:16px 20px;font-weight:600;cursor:pointer} .dc{padding:0 20px 20px;font-size:13px;color:var(--mt);white-space:pre-wrap}
.rf{text-align:center;padding-top:32px;border-top:1px solid var(--bd);margin-top:48px} .rf span{font-size:12px;color:var(--mt)}
</style></head><body>"""


_UNIVERSE_TEMPLATE = """<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Brand Universe</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#FAFAFA;--sf:#FFF;--tx:#18181B;--mt:#71717A;--bd:#E4E4E7;--pr:#2B76F7;--ac:#FF7043}
body{background:var(--bg);color:var(--tx);font-family:'Inter',sans-serif;padding:40px 24px}
.ctr{max-width:900px;margin:0 auto}
.hdr{text-align:center;margin-bottom:40px}
.badge{display:inline-flex;align-items:center;gap:6px;background:var(--sf);border:1px solid var(--bd);padding:6px 12px;border-radius:20px;font-size:12px;font-weight:600;color:var(--mt);margin-bottom:12px}
.dot{width:8px;height:8px;background:var(--ac);border-radius:50%}
h1{font-family:'Playfair Display',serif;font-size:36px;margin-bottom:8px}
.sub{color:var(--mt);font-size:14px}
.wrap{background:rgba(255,255,255,0.65);backdrop-filter:blur(16px);border:1px solid rgba(255,255,255,0.8);box-shadow:0 8px 32px rgba(31,38,135,0.07);border-radius:16px;padding:48px;position:relative;min-height:520px;display:flex;justify-content:center;align-items:center}
.leg{position:absolute;top:20px;left:20px;background:rgba(255,255,255,0.95);padding:12px 16px;border-radius:12px;border:1px solid var(--bd);font-size:12px;z-index:10}
.li{display:flex;align-items:center;gap:8px;margin-bottom:6px;font-weight:500}
.li:last-child{margin-bottom:0}
.ld{width:10px;height:10px;border-radius:50%;box-shadow:0 2px 4px rgba(0,0,0,0.1)}
.cw{width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,#fff 0%,transparent 65%),conic-gradient(from 0deg,#f00,#ff0,#0f0,#0ff,#00f,#f0f,#f00);position:relative;opacity:0.85}
.bp{position:absolute;width:14px;height:14px;border-radius:50%;border:2.5px solid #fff;box-shadow:0 3px 8px rgba(0,0,0,0.15);transform:translate(-50%,-50%);cursor:pointer;transition:all .25s;z-index:5}
.bp:hover{width:20px;height:20px;box-shadow:0 6px 16px rgba(0,0,0,0.25);z-index:15}
.bp.ref{width:18px;height:18px;border-color:var(--ac);box-shadow:0 4px 12px rgba(255,112,67,0.3);z-index:10}
.bp.ref:hover{width:24px;height:24px;box-shadow:0 8px 20px rgba(255,112,67,0.4)}
.pl{position:absolute;transform:translate(-50%,22px);background:var(--sf);padding:4px 10px;border-radius:6px;font-size:11px;font-weight:600;white-space:nowrap;box-shadow:0 4px 6px rgba(0,0,0,0.05);pointer-events:none;opacity:0;transition:opacity .2s;border:1px solid var(--bd)}
.bp:hover .pl{opacity:1}
.dp{position:fixed;right:-400px;top:0;width:380px;height:100vh;background:linear-gradient(180deg,#FFF,#F9FAFB);border-left:1px solid var(--bd);box-shadow:-4px 0 20px rgba(0,0,0,0.08);padding:32px 24px;transition:right .4s;z-index:100;overflow-y:auto}
.dp.open{right:0}
.cb{position:absolute;top:20px;right:20px;width:32px;height:32px;border-radius:50%;background:var(--sf);border:1px solid var(--bd);color:var(--mt);font-size:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all .2s}
.cb:hover{background:var(--pr);color:#fff;transform:rotate(90deg)}
.pn{font-size:22px;font-weight:700;margin-bottom:6px}
.pb{display:inline-block;padding:4px 10px;border-radius:6px;font-size:11px;font-weight:600;margin-bottom:24px}
.pb.comp{background:rgba(43,118,247,0.1);color:var(--pr)} .pb.ref{background:rgba(255,112,67,0.1);color:var(--ac)}
.sec{margin-bottom:28px}
.stt{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--mt);font-weight:600;margin-bottom:12px}
.cgr{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.csw{aspect-ratio:1;border-radius:10px;cursor:pointer;transition:transform .2s;box-shadow:0 2px 6px rgba(0,0,0,0.08)}
.csw:hover{transform:scale(1.1)}
.fl{list-style:none;padding:0} .fl li{padding:10px 12px;background:var(--sf);border:1px solid var(--bd);border-radius:8px;margin-bottom:6px;font-size:13px}
.tst{position:fixed;bottom:24px;right:24px;padding:12px 20px;background:var(--sf);border:1px solid var(--bd);border-radius:12px;font-size:13px;font-weight:500;transform:translateY(100px);transition:transform .3s;z-index:200}
.tst.show{transform:translateY(0)}
</style></head><body>
<div class="ctr">
<header class="hdr"><div class="badge"><div class="dot"></div>Brand Positioning Analysis</div>
<h1>Brand Universe</h1><p class="sub">Chromatic positioning map · Hue (angle) × Saturation (radius)</p></header>
<div class="wrap"><div class="leg" id="leg"></div><div class="cw" id="cw"></div></div></div>
<div class="dp" id="dp"><div class="cb" onclick="cD()">&times;</div>
<h2 class="pn" id="pN"></h2><span class="pb comp" id="pB"></span>
<div class="sec"><h3 class="stt">Color Palette</h3><div class="cgr" id="pC"></div></div>
<div class="sec"><h3 class="stt">Typography</h3><ul class="fl" id="pF"></ul></div>
<div class="sec"><h3 class="stt">Metrics</h3><div style="font-size:13px;color:var(--mt)"><div style="margin-bottom:6px"><strong>Saturation:</strong> <span id="mS">-</span></div><div><strong>Hue:</strong> <span id="mH">-</span></div></div></div></div>
<div class="tst" id="tst">Color copied!</div>
<script>
var B=__BRANDS_DATA__;
var cw=document.getElementById('cw');
B.forEach(function(b){
  var p=document.createElement('div');
  p.className='bp'+(b.isRef?' ref':'');
  p.style.left=b.left+'%';p.style.top=b.top+'%';p.style.background=b.color;
  p.onclick=function(){sD(b)};
  var l=document.createElement('div');l.className='pl';l.textContent=b.name;
  p.appendChild(l);cw.appendChild(p);
});
var lg=document.getElementById('leg');
B.filter(function(b){return b.isRef}).forEach(function(b){
  var d=document.createElement('div');d.className='li';
  d.innerHTML='<div class="ld" style="background:'+b.color+';border:2px solid #FF7043"></div><span>'+b.name+' (Ref)</span>';
  lg.appendChild(d);
});
B.filter(function(b){return !b.isRef}).slice(0,6).forEach(function(b){
  var d=document.createElement('div');d.className='li';
  d.innerHTML='<div class="ld" style="background:'+b.color+'"></div><span>'+b.name+'</span>';
  lg.appendChild(d);
});
function sD(b){
  document.getElementById('pN').textContent=b.name;
  var bg=document.getElementById('pB');bg.textContent=b.isRef?'Reference Brand':'Competitor';
  bg.className='pb '+(b.isRef?'ref':'comp');
  document.getElementById('pC').innerHTML=b.colors.map(function(c){return '<div class="csw" style="background:'+c+'" onclick="cC(\''+c+'\')" title="'+c+'"></div>'}).join('');
  var fl=document.getElementById('pF');
  fl.innerHTML=b.fonts.length?b.fonts.map(function(f){return '<li>'+f+'</li>'}).join(''):'<li style="color:var(--mt)">No fonts</li>';
  document.getElementById('mS').textContent=Math.round(b.saturation*100)+'%';
  document.getElementById('mH').textContent=Math.round(b.hue*360)+'°';
  document.getElementById('dp').classList.add('open');
}
function cD(){document.getElementById('dp').classList.remove('open')}
function cC(h){navigator.clipboard.writeText(h).then(function(){var t=document.getElementById('tst');t.classList.add('show');setTimeout(function(){t.classList.remove('show')},2000)})}
</script></body></html>"""


# ============================================================
#  SECTION 7: STREAMLIT UI
# ============================================================

def apply_theme(dark):
    st.markdown(get_theme_css(dark), unsafe_allow_html=True)

def display_competitor_segment(title, comps, color, seg_id):
    if not comps: return
    st.markdown(f"### {title}")
    for c in comps:
        safe = c["name"].replace(" ", "_").replace("'", "")
        key = f"cb_{seg_id}_{safe}"
        is_sel = c["name"] in st.session_state.selected_competitors
        def tog(n=c["name"]):
            s = st.session_state.selected_competitors
            s.remove(n) if n in s else s.append(n)
        c1, c2, c3 = st.columns([0.5, 3, 1])
        with c1: st.checkbox("", key=key, value=is_sel, label_visibility="collapsed", on_change=tog, args=(c["name"],))
        with c2:
            st.markdown(f"**{c['name']}**")
            st.caption(f"{'✅' if c.get('url_valid', True) else '⚠️'} {c.get('url', '')}")
            st.caption(f"💡 {c.get('reasoning', '')}")
        with c3:
            st.markdown(f"<div style='background:{color};color:white;padding:6px 12px;border-radius:8px;text-align:center;font-weight:600;'>{c.get('fit_score', 0)}%</div>", unsafe_allow_html=True)
    st.divider()


def run_ui():
    fp = Path(__file__).parent / APP_CONFIG["favicon"]
    st.set_page_config(page_title=APP_CONFIG["title"], page_icon=str(fp) if fp.exists() else "🎯", layout="wide", initial_sidebar_state="expanded")

    for k, v in {"briefing_text": "", "dark_mode": False, "competitor_suggestions": [], "selected_competitors": [],
                  "analysis_phase": "input", "scouter": None, "onboarding_done": False, "onboarding_step": 0}.items():
        if k not in st.session_state: st.session_state[k] = v

    apply_theme(st.session_state.dark_mode)

    # --- ONBOARDING ---
    if not st.session_state.onboarding_done:
        show_onboarding()
        # show_onboarding() calls st.stop() — code below only runs after onboarding

    # --- HEADER ---
    c1, c2 = st.columns([1, 20])
    with c1: st.markdown(get_logo_html(40, primary_color="#1f6feb"), unsafe_allow_html=True)
    with c2: st.title(APP_CONFIG["title"]); st.caption(APP_CONFIG["subtitle"])

    # --- SIDEBAR ---
    with st.sidebar:
        ca, cb = st.columns([3, 1])
        with ca: st.header("Setup")
        with cb:
            if st.button("🌙" if not st.session_state.dark_mode else "☀️", help="Theme"):
                st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
        # Re-show onboarding button
        if st.button("❓ Tour anzeigen", use_container_width=True, key="reshow_tour"):
            st.session_state.onboarding_done = False; st.session_state.onboarding_step = 0; st.rerun()

        st.divider(); st.caption("🎯 Quick Start")
        quick = ["🚀 Tech Startup (SaaS)", "🛒 E-Commerce (Fashion)", "💼 B2B Software (Enterprise)"]
        for lb in quick:
            if lb in DEMO_SCENARIOS and st.button(lb, use_container_width=True, key=f"uc_{lb}"):
                d = DEMO_SCENARIOS[lb]
                st.session_state.update(briefing_text=d["briefing"], briefing_input=d["briefing"],
                                        demo_project=d["project_name"], demo_url=d["ref_url"]); st.rerun()
        with st.expander("Weitere"):
            for lb, d in DEMO_SCENARIOS.items():
                if lb not in quick and st.button(lb, use_container_width=True, key=f"d_{lb}"):
                    st.session_state.update(briefing_text=d["briefing"], briefing_input=d["briefing"],
                                            demo_project=d["project_name"], demo_url=d["ref_url"]); st.rerun()

        st.divider()
        project = st.text_input("Projekt", st.session_state.get("demo_project", "New Pitch"))
        ref_url = st.text_input("Referenz-URL", value=st.session_state.get("demo_url", ""), placeholder="https://...")
        api_key_in = st.text_input("API Key", type="password", placeholder="ANTHROPIC_API_KEY env var oder hier")
        model = st.selectbox("Modell", ["claude-sonnet-4-5-20250929", "claude-opus-4-5-20251101", "claude-haiku-4-5-20251001", "claude-sonnet-4-20250514"], index=0)

        st.divider()
        up = st.file_uploader("Briefing (PDF/DOCX)", type=["pdf", "docx"])
        if up:
            with pulse_loader("Extracting..."):
                txt = BrandScouter.process_uploaded_briefing(up)
                if not txt.startswith("["):
                    st.session_state.update(briefing_text=txt, briefing_input=txt); st.rerun()
                else: st.error(txt)

        briefing = st.text_area("Briefing", value=st.session_state.briefing_text, height=150, key="briefing_input",
                                on_change=lambda: st.session_state.update(briefing_text=st.session_state.briefing_input))
        st.session_state.briefing_text = briefing

        if st.session_state.analysis_phase == "input":
            if st.button("🔍 Wettbewerber analysieren", type="primary", use_container_width=True):
                st.session_state.start_analysis = True; st.rerun()
        else:
            if st.button("🔄 Neue Analyse", use_container_width=True):
                st.session_state.update(analysis_phase="input", competitor_suggestions=[], selected_competitors=[], scouter=None); st.rerun()
            if st.session_state.analysis_phase == "results" and st.session_state.scouter:
                st.divider(); st.caption("📤 Export")
                rh = st.session_state.get("brand_report_html", "")
                if rh:
                    st.download_button("📊 Download Report", data=rh, file_name=f"{project.replace(' ','_')}_report.html", mime="text/html", use_container_width=True)

    # --- PHASE 1: Discovery ---
    if st.session_state.get("start_analysis") and st.session_state.briefing_text:
        st.session_state.start_analysis = False
        with progress_indicator("Analyzing market", "Claude identifies competitors..."):
            sc = BrandScouter(project, st.session_state.briefing_text, ref_url, model, api_key_in)
            sug = sc.suggest_competitors_with_fit_scores(30)
            if sug and sug.get("competitors"):
                st.session_state.competitor_suggestions = sug; st.session_state.analysis_phase = "selection"; st.rerun()
            else: st.error("Keine Wettbewerber gefunden.")

    # --- PHASE 2: Selection ---
    if st.session_state.analysis_phase == "selection":
        st.divider(); st.header("📊 Wettbewerber")
        st.caption(f"**Branche:** {st.session_state.competitor_suggestions.get('branche', '?')}")
        sug = st.session_state.competitor_suggestions.get("competitors", [])
        display_competitor_segment("🟢 Hoher Fit (80-100%)", [c for c in sug if c.get("fit_score", 0) >= 80], "#28a745", "g")
        display_competitor_segment("🟡 Mittlerer Fit (65-79%)", [c for c in sug if 65 <= c.get("fit_score", 0) < 80], "#ffc107", "y")
        display_competitor_segment("⚪ Neben (50-64%)", [c for c in sug if 50 <= c.get("fit_score", 0) < 65], "#6c757d", "w")
        n = len(st.session_state.selected_competitors)
        if n: st.info(f"✓ {n} ausgewählt")
        if st.button(f"🚀 Recherche starten ({n})", type="primary", disabled=n < 3, use_container_width=True):
            st.session_state.analysis_phase = "scraping"; st.rerun()

    # --- PHASE 3: Scraping ---
    if st.session_state.analysis_phase == "scraping":
        sel = [c for c in st.session_state.competitor_suggestions.get("competitors", []) if c["name"] in st.session_state.selected_competitors]
        if not sel: st.session_state.analysis_phase = "selection"; st.rerun()
        sc = BrandScouter(project, st.session_state.briefing_text, ref_url, model, api_key_in)
        st.session_state.scouter = sc
        sc.competitors = sel; sc.industry_info = {"branche": st.session_state.competitor_suggestions.get("branche", "?")}
        sc.initialize_project()
        st.info(f"🔍 Analyzing {len(sel)} competitors...")

        # FIX: Reference brand scraping
        if ref_url:
            with pulse_loader("Extracting reference brand assets..."):
                sc.extract_ref_brand_assets()

        if len(sel) >= 3:
            pr = st.empty()
            def on_p(cur, tot, nm): pr.progress(cur/tot, text=f"Scraped {cur}/{tot}: {nm}")
            sc.extract_design_assets_concurrent(sel, 3, on_p)
            pr.success(f"✅ {len(sel)} competitors scraped")
        else:
            for i, c in enumerate(sel, 1):
                with radar_scanner(f"Scouting {c['name']}", current=i, total=len(sel)):
                    sc.extract_design_assets(c)

        bp = st.progress(0, text="Briefings...")
        for i, c in enumerate(sel, 1):
            bp.progress(i/len(sel), text=f"Analyzing {c['name']}"); sc.create_strategic_briefing(c["name"])
        bp.success("✅ Briefings done")

        with pulse_loader("Compiling report..."):
            sc.create_audit_report(); st.session_state.brand_report_html = sc.generate_brand_report_html()
        st.session_state.analysis_phase = "results"; st.rerun()

    # --- PHASE 4: Results ---
    sc = st.session_state.scouter
    if st.session_state.analysis_phase == "results" and sc and sc.competitors:
        st.divider()
        tab_names = ["📊 Brand Report"]
        has_ref = sc.ref_brand_data is not None
        if has_ref: tab_names.append(f"⭐ {sc.ref_brand_data.get('display_name', 'Eigene Marke')}")
        tab_names += [c["name"] for c in sc.competitors] + ["🎨 Farbanalyse", "⚙️ Audit"]
        tabs = st.tabs(tab_names)
        off = 2 if has_ref else 1

        # Report
        with tabs[0]:
            html = st.session_state.get("brand_report_html", "")
            if html:
                import streamlit.components.v1 as components
                components.html(html, height=2000, scrolling=True)
                st.download_button("📥 Download", data=html, file_name=f"{sc.project_name.replace(' ','_')}_report.html", mime="text/html", key="dl_r")

        # FIX: Reference Brand Tab – alle Assets anzeigen
        if has_ref:
            with tabs[1]:
                ref = sc.ref_brand_data
                rn = ref.get("display_name", "Eigene Marke")
                st.markdown(f"""<div style="background:linear-gradient(135deg,rgba(255,112,67,0.1),rgba(43,118,247,0.1));
                border:2px solid #FF7043;border-radius:16px;padding:16px 24px;margin-bottom:16px;">
                <span style="background:#FF7043;color:white;padding:4px 12px;border-radius:8px;font-weight:700;font-size:12px;">⭐ IHRE MARKE</span>
                <span style="margin-left:12px;font-size:13px;color:#8b949e;">Referenz-URL: {sc.ref_url}</span></div>""", unsafe_allow_html=True)

                hc1, hc2 = st.columns([1, 2])
                with hc1:
                    if ref.get("logo") and Path(ref["logo"]).exists():
                        try: st.image(ref["logo"], width=200)
                        except: st.caption("⚠️ Logo nicht darstellbar")
                    else:
                        st.caption("Kein Logo")
                with hc2:
                    st.subheader(rn)
                    if ref.get("summary"):
                        st.markdown(f"*{ref['summary']}*")
                    st.markdown(f"🔗 [{sc.ref_url}]({sc.ref_url})")

                st.divider()
                bp_path = ref.get("briefing_path")
                if bp_path and Path(bp_path).exists():
                    with st.expander("📄 Marken-Exposé", expanded=True):
                        st.markdown(Path(bp_path).read_text(encoding="utf-8"))

                # FIX: Farben, Fonts, Bilder der Referenz-Marke anzeigen
                with st.expander("🎨 Design-Assets", expanded=True):
                    ac1, ac2 = st.columns(2)
                    with ac1:
                        st.markdown("**Farben**")
                        if ref.get("colors"):
                            ccols = st.columns(min(len(ref["colors"]), 6))
                            for j, col in enumerate(ref["colors"][:12]):
                                with ccols[j % 6]:
                                    st.markdown(f"<div style='background:{col};height:50px;width:50px;border-radius:8px;border:2px solid #ddd;'></div><div style='font-size:10px;font-family:monospace;text-align:center;'>{col}</div>", unsafe_allow_html=True)
                        else:
                            st.caption("Keine Farben extrahiert")
                        st.markdown("**Fonts**")
                        for font in ref.get("fonts", [])[:5]:
                            st.caption(f"• {font}")
                        if not ref.get("fonts"):
                            st.caption("Keine Fonts extrahiert")
                    with ac2:
                        st.markdown("**Bilder**")
                        if ref.get("images"):
                            ic = st.columns(2)
                            for j, img in enumerate(ref["images"][:6]):
                                with ic[j % 2]:
                                    if Path(img).exists():
                                        try: st.image(img, use_container_width=True)
                                        except: st.caption(f"Bild {j+1}")
                        else:
                            st.caption("Keine Bilder extrahiert")

        # Competitor Tabs
        for i, comp in enumerate(sc.competitors):
            nm = comp["name"]; data = sc.competitor_data.get(nm, {})
            with tabs[i + off]:
                if "error" in data: st.error(data["error"]); continue
                st.subheader(nm)
                if data.get("summary"): st.markdown(f"*{data['summary']}*")
                if data.get("url"): st.markdown(f"🔗 [{data['url']}]({data['url']})")
                bp = sc.data_path / nm.replace(" ", "_") / "briefing.md"
                if bp.exists():
                    with st.expander("📄 Exposé", expanded=True):
                        st.markdown(bp.read_text(encoding="utf-8"))
                with st.expander("🎨 Details"):
                    c1, c2 = st.columns(2)
                    with c1:
                        if data.get("colors"):
                            cols = st.columns(6)
                            for j, col in enumerate(data["colors"][:12]):
                                with cols[j % 6]:
                                    st.markdown(f"<div style='background:{col};height:50px;width:50px;border-radius:8px;border:2px solid #ddd;'></div><div style='font-size:10px;text-align:center;'>{col}</div>", unsafe_allow_html=True)
                        for f in data.get("fonts", []): st.caption(f"• {f}")
                    with c2:
                        if data.get("images"):
                            ic = st.columns(2)
                            for j, img in enumerate(data["images"][:4]):
                                with ic[j % 2]:
                                    if Path(img).exists(): st.image(img, use_container_width=True)

        # Farbanalyse
        with tabs[-2]: sc.generate_palette_view()
        # Audit
        with tabs[-1]:
            ap = sc.base_path / "system_audit.md"
            if ap.exists(): st.markdown(ap.read_text(encoding="utf-8"))


if __name__ == "__main__":
    run_ui()