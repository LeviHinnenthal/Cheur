import os
import json
import re
import requests
import time
import asyncio
import io
import math
import colorsys
import numpy as np
from pathlib import Path
from datetime import datetime
from urllib.parse import urljoin, urlparse
from PIL import Image
from sklearn.cluster import KMeans

# Windows-Fix für Playwright + Streamlit/Asyncio
if os.name == 'nt':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# --- LIBRARY LOADER ---
try:
    import streamlit as st
except ImportError:
    print("[!] Bitte installiere streamlit: pip install streamlit")

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("[!] Bitte installiere playwright: pip install playwright")

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("[!] Bitte installiere beautifulsoup4: pip install beautifulsoup4")

try:
    from design_config import (
        APP_CONFIG, get_theme_css, get_logo_html,
        BRAND_COLORS, GEOMETRY, ANIMATION, LOGO_SVG  # NEW: Vision Identity System tokens + Logo
    )
except ImportError:
    print("[!] design_config.py nicht gefunden. Bitte Datei im gleichen Ordner ablegen.")
    BRAND_COLORS = {}
    GEOMETRY = {}
    ANIMATION = {}
    LOGO_SVG = ""

try:
    from icons import (
        get_loading_spinner, get_success_icon, get_error_icon,
        get_warning_icon, get_info_icon, get_search_icon,
        get_simple_spinner_html, wrap_icon_with_container,
        get_status_indicator  # NEW: Status indicator with orange circle
    )
except ImportError:
    print("[!] icons.py nicht gefunden. Erstelle Fallback-Icons.")
    def get_loading_spinner(): return "⏳"
    def get_success_icon(size=24): return "✅"
    def get_error_icon(size=24): return "❌"
    def get_warning_icon(size=24): return "⚠️"
    def get_info_icon(size=24): return "ℹ️"
    def get_search_icon(size=24): return "🔍"
    def get_simple_spinner_html(): return "⏳"
    def wrap_icon_with_container(icon, **kwargs): return icon
    def get_status_indicator(msg, status="processing"): return f"⏳ {msg}"

# Lightweight fallback components with custom icons (Vision Identity System)
class ToastNotification:
    @staticmethod
    def success(msg, title=None, duration=3000):
        icon_html = get_success_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(63, 185, 80, 0.1);
                    border-left: 4px solid #3FB950; border-radius: 12px;">
            {icon_html}
            <span style="color: #3FB950; font-weight: 600;">{title}: {msg if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def error(msg, title=None, duration=5000):
        icon_html = get_error_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(248, 81, 73, 0.1);
                    border-left: 4px solid #F85149; border-radius: 12px;">
            {icon_html}
            <span style="color: #F85149; font-weight: 600;">{title}: {msg if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def warning(msg, title=None, duration=4000):
        icon_html = get_warning_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(255, 112, 67, 0.1);
                    border-left: 4px solid #FF7043; border-radius: 12px;">
            {icon_html}
            <span style="color: #FF7043; font-weight: 600;">{title}: {msg if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

    @staticmethod
    def info(msg, title=None, duration=3000):
        icon_html = get_info_icon(24)
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; padding: 16px; background: rgba(43, 118, 247, 0.1);
                    border-left: 4px solid #2B76F7; border-radius: 12px;">
            {icon_html}
            <span style="color: #2B76F7; font-weight: 600;">{title}: {msg if title else msg}</span>
        </div>
        """, unsafe_allow_html=True)

from contextlib import contextmanager
@contextmanager
def pulse_loader(message="Loading..."):
    """Einfacher Loader - nutzt Streamlit's native Spinner"""
    with st.spinner(message):
        yield

@contextmanager
def radar_scanner(message="Scanning...", submessage="", current=0, total=0):
    """Einfacher Scanner mit Progress"""
    progress_text = f" ({current}/{total})" if total > 0 else ""
    full_message = f"{message}{progress_text}"
    if submessage:
        full_message += f" - {submessage}"
    with st.spinner(full_message):
        yield

@contextmanager
def progress_indicator(message="Processing...", submessage="", show_percentage=True, estimated_duration=0):
    """Einfacher Progress Indicator - nutzt Streamlit's native Spinner"""
    full_message = message
    if submessage:
        full_message += f" - {submessage}"
    with st.spinner(full_message):
        yield type('DummyProgress', (), {'update': lambda *args, **kwargs: None})()

# --- DEMO SCENARIOS (Enhancement #1007) ---
DEMO_SCENARIOS = {
    "🚀 Tech Startup (SaaS)": {
        "briefing": """Innovative SaaS-Plattform für KI-gestützte Datenanalyse im B2B-Bereich.

Zielgruppe: Data Scientists, Business Analysts in mittelständischen Unternehmen
Positionierung: Modern, technologiegetrieben, benutzerfreundlich
Differenzierung: No-Code Interface für komplexe ML-Modelle
Markencharakter: Innovativ, vertrauenswürdig, zukunftsorientiert""",
        "ref_url": "https://www.stripe.com",
        "project_name": "SaaS Startup Demo"
    },
    "🛒 E-Commerce (Fashion)": {
        "briefing": """Premium Online-Shop für nachhaltige Fashion & Lifestyle-Produkte.

Zielgruppe: 25-40 Jahre, umweltbewusst, urban, mittleres bis hohes Einkommen
Positionierung: Nachhaltigkeit trifft Design
Differenzierung: CO2-neutraler Versand, Transparente Lieferkette
Markencharakter: Authentisch, hochwertig, verantwortungsvoll""",
        "ref_url": "https://www.allbirds.com",
        "project_name": "Fashion E-Commerce Demo"
    },
    "🎨 Kreativagentur (Digital)": {
        "briefing": """Digitale Kreativagentur mit Fokus auf Brand Identity & UX/UI Design.

Zielgruppe: Startups und Scale-ups im Tech-Bereich
Positionierung: Strategisches Design, datengetrieben
Differenzierung: Integrierter Ansatz (Strategie + Design + Development)
Markencharakter: Kreativ, analytisch, partnerschaftlich""",
        "ref_url": "https://www.metalab.com",
        "project_name": "Kreativagentur Demo"
    },
    "💼 B2B Software (Enterprise)": {
        "briefing": """Enterprise-Software für HR-Management und Talent-Akquise.

Zielgruppe: HR-Abteilungen in Großunternehmen (500+ Mitarbeiter)
Positionierung: Professionell, skalierbar, compliance-sicher
Differenzierung: KI-gestützte Candidate-Matching, DSGVO-konform
Markencharakter: Verlässlich, kompetent, lösungsorientiert""",
        "ref_url": "https://www.personio.com",
        "project_name": "Enterprise Software Demo"
    },
    "🏥 HealthTech (Digital Health)": {
        "briefing": """Digitale Gesundheitsplattform für Präventionsmedizin und Wellness.

Zielgruppe: Gesundheitsbewusste 30-55 Jahre, Krankenkassen als B2B-Partner
Positionierung: Ganzheitliche Gesundheit, wissenschaftlich fundiert
Differenzierung: Integration von Wearables, personalisierte Health-Scores
Markencharakter: Vertrauensvoll, empathisch, wissenschaftlich""",
        "ref_url": "https://www.headspace.com",
        "project_name": "HealthTech Demo"
    }
}

class BrandScouter:
    """
    Logik-Kern für die automatisierte Markenrecherche.
    Nutzt ausschließlich Anthropic Claude (Cloud via REST API).
    """

    def __init__(self, project_name: str, client_briefing: str = "", ref_url: str = "", model: str = None, api_key: str = None):
        self.project_name = project_name
        self.client_briefing = client_briefing
        self.ref_url = ref_url
        self.model = model or APP_CONFIG["default_model"]
        self.api_key = api_key or APP_CONFIG["default_api_key"]
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M")

        # Pfad-Management
        self.base_path = Path(f"./projects/{self.project_name.replace(' ', '_')}_{self.timestamp}")
        self.data_path = self.base_path / "data"

        self.industry_info = {}
        self.competitors = []
        self.competitor_data = {}
        self.audit_log = []
        self.ref_brand_data = None  # Enhancement #1022: Referenz-Marke für Brand Universe

        # Tracking für Audit-Metriken
        self.timing = {}
        self.start_time = time.time()
        self.api_call_count = 0

    @property
    def project_path(self):
        """Alias für base_path für Backward-Kompatibilität mit Export-Tools."""
        return self.base_path

    def log(self, message, level="INFO"):
        """Zentrales Logging."""
        now = datetime.now().strftime("%H:%M:%S")
        prefix = "[*]" if level == "INFO" else "[+]" if level == "SUCCESS" else "[!]"
        log_entry = f"[{now}] {prefix} {message}"
        try:
            print(log_entry)
        except UnicodeEncodeError:
            # Fallback für Windows-Konsolen mit eingeschränktem Encoding
            print(log_entry.encode('ascii', errors='replace').decode('ascii'))
        self.audit_log.append({"timestamp": now, "level": level, "message": message})

    def initialize_project(self):
        """Erstellt die notwendige Ordnerstruktur."""
        self.log(f"Initialisiere Projekt: {self.project_name} (CLAUDE AI)")
        self.data_path.mkdir(parents=True, exist_ok=True)
        return self.base_path

    @staticmethod
    def get_available_claude_models(api_key: str) -> list:
        """Ruft verfügbare Claude-Modelle über die API ab."""
        try:
            headers = {
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01"
            }
            response = requests.get(
                "https://api.anthropic.com/v1/models",
                headers=headers,
                timeout=10
            )

            if response.status_code != 200:
                return []

            models_data = response.json()
            # Filtere nur Claude-Modelle und sortiere nach Erstellungsdatum (neueste zuerst)
            claude_models = [
                m for m in models_data.get("data", [])
                if "claude" in m.get("id", "").lower()
            ]
            claude_models.sort(key=lambda x: x.get("created_at", ""), reverse=True)

            return [
                {
                    "id": m["id"],
                    "display_name": m.get("display_name", m["id"]),
                    "type": m.get("type", "text")
                }
                for m in claude_models
            ]
        except Exception as e:
            return []

    def ask_ai(self, system_prompt, user_prompt, json_mode=False):
        """Zentrale Schnittstelle für Claude AI API."""
        if not self.api_key:
            return {"error": "Kein API Key für Claude hinterlegt."} if json_mode else "Error: Kein API Key."

        start = time.time()
        try:
            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }

            # Claude JSON Prompt Engineering
            final_system = system_prompt
            if json_mode:
                final_system += " WICHTIG: Antworte AUSSCHLIESSLICH mit validem JSON. Kein Intro, kein Markdown um das JSON herum."

            # Dynamisches Token-Limit basierend auf Modell
            token_limits = {
                "claude-opus-4-5": 8192,
                "claude-sonnet-4-5": 8192,
                "claude-3-5-sonnet": 8192,
                "claude-3-5-haiku": 8192,
                "claude-3-opus": 4096,
                "claude-3-haiku": 4096,
            }

            max_tokens = 4096
            for model_prefix, limit in token_limits.items():
                if self.model.startswith(model_prefix):
                    max_tokens = limit
                    break

            payload = {
                "model": self.model,
                "max_tokens": max_tokens,
                "system": final_system,
                "messages": [
                    {"role": "user", "content": user_prompt}
                ]
            }

            response = requests.post("https://api.anthropic.com/v1/messages", json=payload, headers=headers)

            if response.status_code != 200:
                self.log(f"Claude API Fehler: {response.text}", "ERROR")
                return {"error": f"API Error {response.status_code}"} if json_mode else f"API Error: {response.text}"

            response_data = response.json()
            content = response_data['content'][0]['text']

            # Timing tracken
            duration = time.time() - start
            self.api_call_count += 1
            operation_name = f"api_call_{self.api_call_count}"
            self.timing[operation_name] = duration

            if json_mode:
                clean_json = content.replace('```json', '').replace('```', '').strip()
                try:
                    return json.loads(clean_json)
                except json.JSONDecodeError:
                    self.log(f"JSON Parse Fehler bei Claude. Raw: {content[:50]}...", "ERROR")
                    return {"error": "JSON Decode Error", "raw": content}

            return content

        except Exception as e:
            self.log(f"Claude Connection Fehler: {e}", "ERROR")
            return {"error": str(e)} if json_mode else f"Claude Error: {e}"

    def _get_url_context(self, url):
        """Liest den Textinhalt der Referenz-URL."""
        if not url:
            return ""

        # Normalize URL - add https:// if missing
        if not url.startswith("http"):
            url = f"https://{url}"

        self.log(f"Starte Kontext-Extraktion: {url}")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
                content = page.evaluate("""() => {
                    return `Title: ${document.title} | Desc: ${document.querySelector('meta[name="description"]')?.content || ""} | H1: ${document.querySelector('h1')?.innerText || ""} | Body: ${document.body.innerText.slice(0, 3000)}`;
                }""")
                browser.close()
                return content
        except Exception as e:
            return f"(Fehler: {e})"

    def _validate_url(self, url, timeout=5):
        """
        Validiert ob eine URL erreichbar ist.

        Returns:
            dict: {'valid': bool, 'status': int/None, 'error': str/None}
        """
        try:
            # Normalize URL
            if not url.startswith('http'):
                url = f"https://{url}"

            response = requests.head(url, timeout=timeout, allow_redirects=True)

            # Status codes 200-399 = valid
            if 200 <= response.status_code < 400:
                return {'valid': True, 'status': response.status_code, 'error': None}
            else:
                return {'valid': False, 'status': response.status_code, 'error': f"HTTP {response.status_code}"}

        except requests.exceptions.SSLError:
            # SSL-Fehler - versuche ohne Verifikation
            try:
                response = requests.head(url, timeout=timeout, allow_redirects=True, verify=False)
                if 200 <= response.status_code < 400:
                    return {'valid': True, 'status': response.status_code, 'error': 'SSL-Warning'}
                return {'valid': False, 'status': response.status_code, 'error': f"SSL + HTTP {response.status_code}"}
            except Exception as e:
                return {'valid': False, 'status': None, 'error': f"SSL + {str(e)[:50]}"}

        except requests.exceptions.Timeout:
            return {'valid': False, 'status': None, 'error': 'Timeout'}
        except requests.exceptions.ConnectionError:
            return {'valid': False, 'status': None, 'error': 'Connection refused'}
        except Exception as e:
            return {'valid': False, 'status': None, 'error': str(e)[:50]}

    @staticmethod
    def extract_text_from_pdf(file_bytes) -> str:
        """Extrahiert Text aus PDF-Upload."""
        try:
            from pypdf import PdfReader

            pdf_file = io.BytesIO(file_bytes)
            reader = PdfReader(pdf_file)

            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"

            return text.strip()
        except Exception as e:
            return f"[PDF-Fehler: {e}]"

    @staticmethod
    def extract_text_from_docx(file_bytes) -> str:
        """Extrahiert Text aus DOCX-Upload."""
        try:
            from docx import Document

            docx_file = io.BytesIO(file_bytes)
            doc = Document(docx_file)

            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"

            # Optional: Tabellen extrahieren
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"

            return text.strip()
        except Exception as e:
            return f"[DOCX-Fehler: {e}]"

    @staticmethod
    def process_uploaded_briefing(uploaded_file) -> str:
        """Router für verschiedene Dokumenttypen."""
        file_bytes = uploaded_file.read()

        if uploaded_file.name.endswith(".pdf"):
            return BrandScouter.extract_text_from_pdf(file_bytes)
        elif uploaded_file.name.endswith(".docx"):
            return BrandScouter.extract_text_from_docx(file_bytes)
        elif uploaded_file.name.endswith(".doc"):
            return "[.doc-Format nicht unterstützt. Bitte in .docx konvertieren.]"
        else:
            return "[Unbekanntes Format]"

    def analyze_market_environment(self):
        """
        DEPRECATED: Nutze stattdessen suggest_competitors_with_fit_scores().
        Diese Methode bleibt nur für Backward-Kompatibilität erhalten.
        """
        self.log("⚠️ analyze_market_environment() ist veraltet. Leite zu suggest_competitors_with_fit_scores() weiter...", "INFO")

        # Leite an neue Methode weiter (10 Kandidaten, validiert)
        result = self.suggest_competitors_with_fit_scores(max_competitors=10, min_valid_competitors=3)

        # Setze Attribute für Backward-Kompatibilität
        self.industry_info = {'branche': result.get('branche', 'Unbekannt')}
        self.competitors = result.get('competitors', [])[:5]  # Nur erste 5 für alte Logik

        # Erstelle Ordnerstruktur
        for comp in self.competitors:
            brand_folder = self.data_path / comp['name'].replace(" ", "_")
            (brand_folder / "assets").mkdir(parents=True, exist_ok=True)
            (brand_folder / "images").mkdir(parents=True, exist_ok=True)

        return result

    def suggest_competitors_with_fit_scores(self, max_competitors=30, min_valid_competitors=3):
        """
        Identifiziert bis zu 30 Wettbewerber mit Fit-Scores und URL-Validierung.

        Args:
            max_competitors: Maximale Anzahl Wettbewerber (default: 30)
            min_valid_competitors: Mindestanzahl valider URLs, sonst Fallback (default: 3)

        Returns:
            {
                'branche': str,
                'competitors': [
                    {
                        'name': str,
                        'url': str,
                        'fit_score': int (50-100%),
                        'reasoning': str (kurze Begründung),
                        'url_valid': bool (nach Validierung)
                    }
                ]
            }
        """
        self.log("=" * 60, "INFO")
        self.log("SCHRITT 1: Extrahiere Referenz-Kontext", "INFO")
        self.log("=" * 60, "INFO")

        url_context = ""
        if self.ref_url:
            url_context = self._get_url_context(self.ref_url)
            if url_context:
                self.log(f"✓ URL-Kontext: {len(url_context)} Zeichen", "SUCCESS")
            else:
                self.log("⚠️ Kein URL-Kontext extrahiert", "ERROR")

        self.log("=" * 60, "INFO")
        self.log("SCHRITT 2: AI Wettbewerber-Identifikation", "INFO")
        self.log("=" * 60, "INFO")

        # Verbesserte Prompts: Briefing gleichberechtigt, URL-Qualität betonen
        system_prompt = """Du bist ein Senior Markenstratege mit Expertise in Wettbewerbsanalyse.

AUFGABE: Identifiziere relevante Wettbewerber mit professioneller Web-Präsenz.

WICHTIG - URL-QUALITÄT:
- NUR Websites mit aktiven Inhalten (keine Parking-Domains, keine "Under Construction")
- NUR etablierte Marken mit funktionierender Website
- URLs müssen vollständig sein (https://www.example.com)
- Vermeide registrierte aber leere Domains
- Priorisiere bekannte, etablierte Player im Markt

BEWERTUNG (Fit-Score 50-100%):
- Business Modell (40%): Wie ähnlich ist das Geschäftsmodell?
- Produkt (30%): Wie stark überschneiden sich Produkte/Services?
- Zielgruppe (30%): Wie vergleichbar ist die Zielgruppe?

QUALITÄT vor QUANTITÄT: Lieber 5 hochwertige Wettbewerber als 15 fragwürdige."""

        user_prompt = f"""REFERENZ-UNTERNEHMEN:
URL: {self.ref_url}
Website-Inhalt: {url_context[:2000] if url_context else '[URL nicht erreichbar]'}

BRIEFING (GLEICHWERTIG ZUR URL):
{self.client_briefing}

AUFGABE:
Identifiziere bis zu {max_competitors} Wettbewerber basierend auf BEIDEN Quellen (URL + Briefing).
Fokussiere auf etablierte Marken mit funktionierenden Websites.

Antworte im JSON-Format:
{{
    "branche": "Präzise Branchenbezeichnung",
    "competitors": [
        {{
            "name": "Firmenname",
            "url": "https://www.example.com",
            "fit_score": 85,
            "reasoning": "Kurze Begründung (max 100 Zeichen)"
        }}
    ]
}}"""

        data = self.ask_ai(system_prompt, user_prompt, json_mode=True)

        if not isinstance(data, dict) or "competitors" not in data:
            self.log("❌ AI-Antwort ungültig", "ERROR")
            return {"branche": "Unbekannt", "competitors": []}

        competitors = data.get("competitors", [])
        self.log(f"✓ AI lieferte {len(competitors)} Kandidaten", "SUCCESS")

        # SCHRITT 3: Parallele URL-Validierung
        self.log("=" * 60, "INFO")
        self.log("SCHRITT 3: URL-Validierung (parallel)", "INFO")
        self.log("=" * 60, "INFO")

        from concurrent.futures import ThreadPoolExecutor, as_completed

        def validate_competitor(comp):
            """Validiert einen einzelnen Wettbewerber."""
            url = comp.get('url', '')
            result = self._validate_url(url, timeout=8)
            comp['url_valid'] = result['valid']
            comp['url_status'] = result.get('status')
            comp['url_error'] = result.get('error')
            return comp

        # Parallele Validierung (max 10 gleichzeitig)
        validated = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(validate_competitor, comp): comp for comp in competitors}
            for future in as_completed(futures):
                comp = future.result()
                validated.append(comp)
                status = "✓" if comp['url_valid'] else "✗"
                self.log(f"{status} {comp['name']}: {comp['url']} ({comp.get('url_error', 'OK')})")

        # Filtere valide URLs
        valid_competitors = [c for c in validated if c['url_valid']]
        invalid_competitors = [c for c in validated if not c['url_valid']]

        self.log(f"✓ {len(valid_competitors)} valide URLs, {len(invalid_competitors)} ungültig", "SUCCESS")

        # SCHRITT 4: Fallback bei zu wenig validen URLs
        if len(valid_competitors) < min_valid_competitors:
            self.log("=" * 60, "INFO")
            self.log(f"SCHRITT 4: FALLBACK (nur {len(valid_competitors)} valide URLs)", "INFO")
            self.log("=" * 60, "INFO")

            fallback_prompt = f"""Die ersten Vorschläge hatten ungültige URLs. Nenne {max_competitors} ALTERNATIVE Wettbewerber.

BEREITS GETESTET (VERMEIDE DIESE):
{', '.join([c['name'] for c in validated])}

ANFORDERUNG: Nur etablierte Marken mit GARANTIERT funktionierenden Websites.

Gleiches JSON-Format wie vorher."""

            fallback_data = self.ask_ai(system_prompt, fallback_prompt, json_mode=True)

            if isinstance(fallback_data, dict) and "competitors" in fallback_data:
                fallback_comps = fallback_data["competitors"]
                self.log(f"✓ Fallback lieferte {len(fallback_comps)} neue Kandidaten")

                # Validiere Fallback-Kandidaten
                validated_fallback = []
                with ThreadPoolExecutor(max_workers=10) as executor:
                    futures = {executor.submit(validate_competitor, comp): comp for comp in fallback_comps}
                    for future in as_completed(futures):
                        comp = future.result()
                        validated_fallback.append(comp)
                        status = "✓" if comp['url_valid'] else "✗"
                        self.log(f"{status} {comp['name']}: {comp['url']} ({comp.get('url_error', 'OK')})")

                # Merge valide Fallback-Kandidaten
                valid_competitors.extend([c for c in validated_fallback if c['url_valid']])

        # Sortiere nach Fit-Score
        valid_competitors = sorted(valid_competitors, key=lambda x: x.get('fit_score', 0), reverse=True)

        # Limitiere auf max_competitors
        valid_competitors = valid_competitors[:max_competitors]

        self.log("=" * 60, "INFO")
        self.log(f"ERGEBNIS: {len(valid_competitors)} valide Wettbewerber", "SUCCESS")
        self.log("=" * 60, "INFO")

        return {
            "branche": data.get("branche", "Unbekannt"),
            "competitors": valid_competitors
        }

    def _extract_with_beautifulsoup(self, url, brand_folder, name):
        """Enhancement #1012: Fallback-Methode mit BeautifulSoup für statische Sites."""
        try:
            self.log(f"Fallback: Verwende BeautifulSoup für {name}")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extrahiere Farben aus Style-Attributen
            colors = []
            for element in soup.find_all(style=True):
                style = element.get('style', '')
                # Suche nach Hex-Farben
                hex_colors = re.findall(r'#[0-9A-Fa-f]{6}', style)
                colors.extend(hex_colors)

            # Extrahiere Fonts
            fonts = set()
            for element in soup.find_all(style=True):
                style = element.get('style', '')
                if 'font-family' in style.lower():
                    match = re.search(r'font-family:\s*([^;]+)', style, re.IGNORECASE)
                    if match:
                        fonts.add(match.group(1).strip().strip('"').strip("'"))

            # Extrahiere Meta-Description
            description = ""
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                description = meta_desc.get('content', '')

            # Extrahiere Logo
            logo_path = None
            logo_selectors = [
                soup.find('img', class_=re.compile('logo', re.I)),
                soup.find('img', id=re.compile('logo', re.I)),
                soup.find('img', alt=re.compile('logo', re.I))
            ]
            for logo in logo_selectors:
                if logo and logo.get('src'):
                    logo_src = logo.get('src')
                    if not logo_src.startswith('data:'):
                        full_logo_url = urljoin(url, logo_src)
                        try:
                            r = requests.get(full_logo_url, headers=headers, timeout=5)
                            if r.status_code == 200:
                                # Validate image before saving
                                from io import BytesIO
                                Image.open(BytesIO(r.content)).verify()
                                ext = os.path.splitext(urlparse(full_logo_url).path)[1] or ".png"
                                logo_path = brand_folder / f"logo{ext}"
                                with open(logo_path, "wb") as f:
                                    f.write(r.content)
                                logo_path = str(logo_path)
                                break
                        except:
                            continue

            # Extrahiere Bilder
            images = []
            for i, img in enumerate(soup.find_all('img')[:10]):
                src = img.get('src')
                if src and not src.startswith('data:'):
                    full_url = urljoin(url, src)
                    try:
                        r = requests.get(full_url, headers=headers, timeout=5)
                        if r.status_code == 200:
                            ext = os.path.splitext(urlparse(full_url).path)[1] or ".png"
                            path = brand_folder / "images" / f"asset_{i}{ext}"
                            path.parent.mkdir(parents=True, exist_ok=True)
                            with open(path, "wb") as f:
                                f.write(r.content)
                            images.append(str(path))
                    except:
                        continue

            self.log(f"✓ BeautifulSoup: {len(colors)} Farben, {len(fonts)} Fonts, {len(images)} Bilder", "SUCCESS")

            return {
                "colors": list(set(colors))[:20],  # Deduplizieren und limitieren
                "fonts": list(fonts)[:5],
                "images": images,
                "icons": [],
                "videos": [],
                "logo": logo_path,
                "url": url,
                "folder": str(brand_folder),
                "description": description[:200],
                "scraping_method": "beautifulsoup"
            }

        except Exception as e:
            self.log(f"BeautifulSoup Fallback fehlgeschlagen: {e}", "ERROR")
            return None

    def extract_design_assets(self, brand_obj):
        """Scraping mit Playwright (Stealth & Auto-Scroll). Enhancement #1012: Mit Fallback-Methoden."""
        name = brand_obj['name']
        url = brand_obj['url']
        brand_folder = self.data_path / name.replace(" ", "_")

        # Stelle sicher, dass die Ordnerstruktur existiert
        (brand_folder / "assets").mkdir(parents=True, exist_ok=True)
        (brand_folder / "images").mkdir(parents=True, exist_ok=True)

        if not url or not url.startswith("http"):
            self.competitor_data[name] = {"error": "Invalid URL"}
            return

        self.log(f"Scraping: {name}")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled", "--no-sandbox"])
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                    viewport={"width": 1920, "height": 1080}
                )
                context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                page = context.new_page()
                
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    page.evaluate("""async () => {
                        await new Promise((resolve) => {
                            var totalHeight = 0;
                            var distance = 300;
                            var timer = setInterval(() => {
                                var scrollHeight = document.body.scrollHeight;
                                window.scrollBy(0, distance);
                                totalHeight += distance;
                                if(totalHeight >= scrollHeight || totalHeight > 10000){
                                    clearInterval(timer);
                                    resolve();
                                }
                            }, 100);
                        });
                    }""")
                    time.sleep(3)
                except Exception as e:
                    self.log(f"Navigation/Scroll Hinweis bei {name}: {e}", "INFO")

                design_data = {"colors": [], "color_weights": {}, "fonts": [], "description": ""}
                for attempt in range(3):
                    try:
                        design_data = page.evaluate("""() => {
                            const colorData = new Map(); // color -> weight
                            const fonts = new Set();

                            const rgbToHex = (rgb) => {
                                if (!rgb) return null;
                                const m = rgb.match(/^rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
                                return m ? "#" + ("0" + parseInt(m[1]).toString(16)).slice(-2) + ("0" + parseInt(m[2]).toString(16)).slice(-2) + ("0" + parseInt(m[3]).toString(16)).slice(-2) : rgb;
                            };

                            const addColor = (color, weight) => {
                                if (!color || color === 'rgba(0, 0, 0, 0)') return;
                                const hex = rgbToHex(color);
                                if (hex && hex.length >= 4) {
                                    colorData.set(hex, (colorData.get(hex) || 0) + weight);
                                }
                            };

                            // STUFE 1: CSS Variables (Gewicht: 10)
                            try {
                                for(const sheet of document.styleSheets) {
                                    try {
                                        for(const rule of sheet.cssRules) {
                                            if (rule.style) {
                                                for (let i=0; i<rule.style.length; i++) {
                                                    const prop = rule.style[i];
                                                    if(prop.startsWith('--') && (prop.includes('color') || prop.includes('brand') || prop.includes('primary'))) {
                                                        const val = rule.style.getPropertyValue(prop).trim();
                                                        if (val.startsWith('#') || val.startsWith('rgb')) {
                                                            addColor(val, 10);
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    } catch(e){}
                                }
                            } catch(e){}

                            // STUFE 2: Brand Classes (Gewicht: 5)
                            document.querySelectorAll('[class*="brand"], [class*="primary"], [id*="brand"], [id*="primary"]').forEach(el => {
                                try {
                                    const s = getComputedStyle(el);
                                    addColor(s.backgroundColor, 5);
                                    addColor(s.color, 5);
                                } catch(e) {}
                            });

                            // STUFE 3: Buttons & CTAs (Gewicht: 3)
                            document.querySelectorAll('button, .btn, [class*="button"], [class*="cta"], a[class*="btn"]').forEach(el => {
                                try {
                                    const s = getComputedStyle(el);
                                    addColor(s.backgroundColor, 3);
                                    addColor(s.color, 3);
                                } catch(e) {}
                            });

                            // STUFE 4: Headers (Gewicht: 2)
                            document.querySelectorAll('h1, h2, h3, header, nav').forEach(el => {
                                try {
                                    const s = getComputedStyle(el);
                                    addColor(s.backgroundColor, 2);
                                    addColor(s.color, 2);
                                } catch(e) {}
                            });

                            // STUFE 5: Body & Links (Gewicht: 1)
                            document.querySelectorAll('body, a, p, footer').forEach(el => {
                                try {
                                    const s = getComputedStyle(el);
                                    addColor(s.backgroundColor, 1);
                                    addColor(s.color, 1);
                                    if (s.fontFamily) fonts.add(s.fontFamily.split(',')[0].replace(/['"]/g, '').trim());
                                } catch(e) {}
                            });

                            // Convert Map to Objects
                            const colorWeights = {};
                            colorData.forEach((weight, color) => {
                                colorWeights[color] = weight;
                            });

                            return {
                                colors: Array.from(colorData.keys()),
                                color_weights: colorWeights,
                                fonts: Array.from(fonts).slice(0, 10),
                                description: document.querySelector('meta[name="description"]')?.content || ""
                            };
                        }""")
                        break
                    except Exception as e:
                        if attempt < 2: time.sleep(3); continue
                        break

                # Logo-Extraktion
                logo_path = None
                try:
                    # Versuche Logo zu finden (häufige Selektoren)
                    logo_selectors = [
                        'img[alt*="logo" i]',
                        'img[class*="logo" i]',
                        'img[id*="logo" i]',
                        'a[class*="logo" i] img',
                        'header img:first-of-type',
                        '.logo img',
                        '#logo img'
                    ]

                    logo_element = None
                    for selector in logo_selectors:
                        logo_element = page.query_selector(selector)
                        if logo_element:
                            break

                    if logo_element:
                        logo_src = logo_element.get_attribute("src")
                        if logo_src and not logo_src.startswith("data:"):
                            full_logo_url = urljoin(url, logo_src)
                            r = requests.get(full_logo_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
                            if r.status_code == 200:
                                # Validate image before saving
                                try:
                                    from io import BytesIO
                                    Image.open(BytesIO(r.content)).verify()
                                    ext = os.path.splitext(urlparse(full_logo_url).path)[1] or ".png"
                                    logo_path = brand_folder / f"logo{ext}"
                                    with open(logo_path, "wb") as f:
                                        f.write(r.content)
                                    logo_path = str(logo_path)
                                except Exception as e:
                                    self.log(f"Heruntergeladenes Logo ist ungültig: {e}", "INFO")

                    # Fallback: Screenshot der Seite
                    if not logo_path:
                        screenshot_path = brand_folder / "screenshot.png"
                        page.screenshot(path=str(screenshot_path), full_page=False)
                        logo_path = str(screenshot_path)

                except Exception as e:
                    self.log(f"Logo-Extraktion fehlgeschlagen für {name}: {e}", "INFO")

                # Enhancement #1013: Icon-Extraktion
                icons = []
                try:
                    self.log(f"Extrahiere Icons für {name}...")

                    # 1. Favicon
                    favicon_selectors = [
                        'link[rel="icon"]',
                        'link[rel="shortcut icon"]',
                        'link[rel="apple-touch-icon"]'
                    ]
                    for selector in favicon_selectors:
                        favicon = page.query_selector(selector)
                        if favicon:
                            favicon_href = favicon.get_attribute("href")
                            if favicon_href and not favicon_href.startswith("data:"):
                                full_icon_url = urljoin(url, favicon_href)
                                try:
                                    r = requests.get(full_icon_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
                                    if r.status_code == 200:
                                        ext = os.path.splitext(urlparse(full_icon_url).path)[1] or ".png"
                                        icon_path = brand_folder / "assets" / "icons" / f"favicon{ext}"
                                        icon_path.parent.mkdir(parents=True, exist_ok=True)
                                        with open(icon_path, "wb") as f:
                                            f.write(r.content)
                                        icons.append(str(icon_path))
                                        break
                                except:
                                    continue

                    # 2. SVG Icons
                    svg_elements = page.query_selector_all("svg")
                    for i, svg in enumerate(svg_elements[:10]):  # Max 10 SVGs
                        try:
                            svg_html = svg.inner_html()
                            if svg_html and len(svg_html) < 50000:  # Skip sehr große SVGs
                                svg_path = brand_folder / "assets" / "icons" / f"icon_{i}.svg"
                                svg_path.parent.mkdir(parents=True, exist_ok=True)
                                with open(svg_path, "w", encoding="utf-8") as f:
                                    f.write(f'<svg xmlns="http://www.w3.org/2000/svg">{svg_html}</svg>')
                                icons.append(str(svg_path))
                        except:
                            continue

                    # 3. Icon-Klassen (img mit icon/fa Klassen)
                    icon_img_selectors = [
                        'img[class*="icon" i]',
                        'img[class*="fa-" i]',
                        'i[class*="icon" i]',  # Font-Icons
                        '.icon img',
                        '[class*="Icon"] img'
                    ]
                    for selector in icon_img_selectors:
                        icon_imgs = page.query_selector_all(selector)
                        for i, icon_img in enumerate(icon_imgs[:5]):  # Max 5 pro Selector
                            try:
                                src = icon_img.get_attribute("src")
                                if src and not src.startswith("data:"):
                                    full_url = urljoin(url, src)
                                    r = requests.get(full_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
                                    if r.status_code == 200:
                                        ext = os.path.splitext(urlparse(full_url).path)[1] or ".png"
                                        icon_path = brand_folder / "assets" / "icons" / f"icon_img_{len(icons)}_{i}{ext}"
                                        icon_path.parent.mkdir(parents=True, exist_ok=True)
                                        with open(icon_path, "wb") as f:
                                            f.write(r.content)
                                        icons.append(str(icon_path))
                            except:
                                continue

                    self.log(f"✓ {len(icons)} Icons extrahiert", "SUCCESS")
                except Exception as e:
                    self.log(f"Icon-Extraktion fehlgeschlagen für {name}: {e}", "INFO")

                # Enhancement #1014: Video-Analyse
                videos = []
                try:
                    self.log(f"Analysiere Videos für {name}...")

                    # 1. HTML5 <video> Tags
                    video_elements = page.query_selector_all("video")
                    for i, video in enumerate(video_elements[:5]):  # Max 5 Videos
                        try:
                            video_data = {
                                'type': 'html5',
                                'index': i
                            }

                            # Quelle extrahieren
                            src = video.get_attribute("src")
                            if not src:
                                source = video.query_selector("source")
                                if source:
                                    src = source.get_attribute("src")

                            if src:
                                video_data['url'] = urljoin(url, src)

                            # Poster/Thumbnail
                            poster = video.get_attribute("poster")
                            if poster:
                                full_poster_url = urljoin(url, poster)
                                try:
                                    r = requests.get(full_poster_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
                                    if r.status_code == 200:
                                        thumb_path = brand_folder / "assets" / "videos" / f"video_{i}_thumb.jpg"
                                        thumb_path.parent.mkdir(parents=True, exist_ok=True)
                                        with open(thumb_path, "wb") as f:
                                            f.write(r.content)
                                        video_data['thumbnail'] = str(thumb_path)
                                except:
                                    pass

                            videos.append(video_data)
                        except:
                            continue

                    # 2. YouTube iframes
                    youtube_iframes = page.query_selector_all('iframe[src*="youtube.com"], iframe[src*="youtu.be"]')
                    for i, iframe in enumerate(youtube_iframes[:3]):  # Max 3 YouTube Videos
                        try:
                            iframe_src = iframe.get_attribute("src")
                            if iframe_src:
                                video_data = {
                                    'type': 'youtube',
                                    'url': iframe_src,
                                    'index': len(videos) + i
                                }

                                # Video-ID extrahieren
                                import re
                                match = re.search(r'(?:embed/|v=|youtu\.be/)([a-zA-Z0-9_-]{11})', iframe_src)
                                if match:
                                    video_id = match.group(1)
                                    video_data['video_id'] = video_id
                                    # YouTube Thumbnail URL
                                    video_data['thumbnail_url'] = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"

                                videos.append(video_data)
                        except:
                            continue

                    # 3. Vimeo iframes
                    vimeo_iframes = page.query_selector_all('iframe[src*="vimeo.com"]')
                    for i, iframe in enumerate(vimeo_iframes[:3]):  # Max 3 Vimeo Videos
                        try:
                            iframe_src = iframe.get_attribute("src")
                            if iframe_src:
                                video_data = {
                                    'type': 'vimeo',
                                    'url': iframe_src,
                                    'index': len(videos) + i
                                }

                                # Video-ID extrahieren
                                import re
                                match = re.search(r'vimeo\.com/(?:video/)?(\d+)', iframe_src)
                                if match:
                                    video_data['video_id'] = match.group(1)

                                videos.append(video_data)
                        except:
                            continue

                    self.log(f"✓ {len(videos)} Videos gefunden", "SUCCESS")
                except Exception as e:
                    self.log(f"Video-Analyse fehlgeschlagen für {name}: {e}", "INFO")

                images = []
                img_els = page.query_selector_all("img")
                headers = {'User-Agent': 'Mozilla/5.0'}

                for i, img in enumerate(img_els[:20]):
                    try:
                        src = img.get_attribute("src")
                        if src and not src.startswith("data:"):
                            full_url = urljoin(url, src)
                            if any(x in full_url.lower() for x in ['.jpg','.png','.webp','.svg']) and "pixel" not in full_url:
                                r = requests.get(full_url, headers=headers, timeout=5)
                                if r.status_code == 200:
                                    ext = os.path.splitext(urlparse(full_url).path)[1] or ".png"
                                    path = brand_folder / "images" / f"asset_{i}{ext}"
                                    with open(path, "wb") as f: f.write(r.content)
                                    images.append(str(path))
                    except: continue

                # Farbfilterung anwenden
                raw_colors = design_data.get('colors', [])
                color_weights = design_data.get('color_weights', {})
                filtered_colors = self._filter_brand_colors(raw_colors, color_weights)

                self.competitor_data[name] = {
                    "colors": filtered_colors,
                    "raw_colors": raw_colors,  # Original-Daten für Debugging
                    "color_weights": color_weights,
                    "fonts": design_data.get('fonts', []),
                    "images": images,
                    "icons": icons,  # Enhancement #1013
                    "videos": videos,  # Enhancement #1014
                    "logo": logo_path,
                    "url": url,
                    "folder": str(brand_folder),
                    "description": design_data.get('description', "")
                }

                # Enhancement: Speichere Design-Cache für Export-Tools
                self._save_design_cache(name, self.competitor_data[name])

                context.close()
                browser.close()
                self.log(f"Scraping erfolgreich: {len(images)} Bilder.", "SUCCESS")
                
        except Exception as e:
            self.log(f"Playwright-Fehler bei {name}: {e}", "ERROR")

            # Enhancement #1012: Fallback auf BeautifulSoup
            fallback_data = self._extract_with_beautifulsoup(url, brand_folder, name)
            if fallback_data:
                self.competitor_data[name] = fallback_data
                # Enhancement: Speichere Design-Cache auch bei Fallback
                self._save_design_cache(name, fallback_data)
                self.log(f"✓ Fallback erfolgreich für {name}", "SUCCESS")
            else:
                self.competitor_data[name] = {"error": str(e), "scraping_method": "failed"}

    def extract_ref_brand_assets(self):
        """Enhancement #1022: Extrahiere Design-Assets von der Referenz-URL für Brand Universe."""
        if not self.ref_url or not self.ref_url.startswith("http"):
            self.log("Keine gültige Referenz-URL vorhanden", "INFO")
            return

        self.log(f"Extrahiere Design-Assets von Referenz-URL: {self.ref_url}")

        # Erstelle ein temporäres Brand-Objekt für die Referenz-URL
        temp_brand = {
            'name': self.project_name or "Eigene Marke",
            'url': self.ref_url
        }

        # Verwende die bestehende extract_design_assets Methode
        # Speichere die Daten temporär
        temp_name = f"__ref_brand__{self.project_name}"
        self.competitor_data[temp_name] = {}

        # Rufe extract_design_assets auf (wird in competitor_data unter temp_name gespeichert)
        self.extract_design_assets({'name': temp_name, 'url': self.ref_url})

        # Übertrage die Daten in ein separates Feld
        if temp_name in self.competitor_data and 'error' not in self.competitor_data[temp_name]:
            self.ref_brand_data = self.competitor_data[temp_name]
            self.ref_brand_data['display_name'] = self.project_name or "Eigene Marke"
            self.ref_brand_data['url'] = self.ref_url
            # Entferne temporären Eintrag aus competitor_data
            del self.competitor_data[temp_name]
            self.log(f"✓ Referenz-Marke Assets extrahiert: {len(self.ref_brand_data.get('colors', []))} Farben", "SUCCESS")

            # Erstelle strategisches Briefing für die Referenz-Marke
            self._create_ref_brand_briefing()
        else:
            self.log("⚠️ Konnte Referenz-Marke nicht scrapen", "WARNING")
            self.ref_brand_data = None

    def _create_ref_brand_briefing(self):
        """Erstellt ein strategisches Briefing für die Referenz-Marke (eigene URL)."""
        if not self.ref_brand_data:
            return

        display_name = self.ref_brand_data.get('display_name', 'Eigene Marke')
        colors = self.ref_brand_data.get('colors', [])
        fonts = self.ref_brand_data.get('fonts', [])[:3]
        description = self.ref_brand_data.get('description', '')[:200]

        self.log(f"Erstelle Briefing für Referenz-Marke: {display_name}")

        system_prompt = "Du bist ein erfahrener Brand Strategist. Erstelle prägnante, strategische Analysen im Markdown-Format."

        user_prompt = f"""
BRAND INTEL REPORT – REFERENZ-MARKE (Auftraggeber)

Marke: {display_name}
URL: {self.ref_url}
Branche: {self.industry_info.get('branche', 'wird ermittelt')}
Primärfarben: {colors}
Typografie: {fonts}
Meta-Description: {description}
Kunden-Briefing: {self.client_briefing[:500]}

ANALYSE-ANFORDERUNG:
1. Marken-Archetyp (Hero, Sage, Rebel, etc.) mit Begründung
2. Visuelle Strategie: Wirkung von Farbe+Typo auf die Zielgruppe
3. Stärken der aktuellen Markenidentität
4. 2-3 konkrete Optimierungspotenziale für die visuelle Positionierung

Format: Markdown, prägnant (max. 400 Wörter)
"""

        content = self.ask_ai(system_prompt, user_prompt)

        # Speichere Briefing als Datei
        ref_folder = self.data_path / display_name.replace(" ", "_")
        ref_folder.mkdir(parents=True, exist_ok=True)
        briefing_path = ref_folder / "briefing.md"
        with open(briefing_path, "w", encoding="utf-8") as f:
            f.write(content)
        self.ref_brand_data['briefing_path'] = str(briefing_path)
        self.log(f"✓ Referenz-Briefing erstellt: {briefing_path}", "SUCCESS")

        # Kurzbeschreibung generieren
        summary_prompt = f"""
Erstelle eine prägnante 2-3 Satz Kurzbeschreibung der Markenpositionierung für {display_name}.

Kontext:
- Branche: {self.industry_info.get('branche', 'wird ermittelt')}
- URL: {self.ref_url}
- Meta-Description: {description}
- Primärfarben: {colors[:3]}

Anforderung: Max. 200 Zeichen, marketingorientiert, keine technischen Details.
Format: Nur der Text, keine Überschriften oder Markdown.
"""
        summary = self.ask_ai("Du bist ein Brand Copywriter.", summary_prompt)
        self.ref_brand_data['summary'] = summary.strip()
        self.log(f"✓ Referenz-Kurzbeschreibung generiert", "SUCCESS")

    def extract_design_assets_concurrent(self, competitors, max_workers=3, progress_callback=None):
        """
        Extrahiere Design-Assets für mehrere Wettbewerber gleichzeitig.

        Performance Optimization: Statt sequentiell (15+ Minuten für 15 Wettbewerber)
        werden max_workers (default: 3) parallel verarbeitet.

        Args:
            competitors: Liste von Wettbewerber-Objekten
            max_workers: Maximale Anzahl paralleler Browser-Instanzen (default: 3)
            progress_callback: Optional callback(current, total, comp_name) für UI updates
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed

        total = len(competitors)
        completed = 0

        def scrape_with_progress(comp):
            """Wrapper für extract_design_assets mit Progress-Tracking."""
            self.extract_design_assets(comp)
            return comp['name']

        self.log(f"Starte concurrent scraping für {total} Wettbewerber mit {max_workers} Workern", "INFO")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all jobs
            future_to_comp = {
                executor.submit(scrape_with_progress, comp): comp
                for comp in competitors
            }

            # Process as they complete
            for future in as_completed(future_to_comp):
                comp = future_to_comp[future]
                try:
                    comp_name = future.result()
                    completed += 1
                    if progress_callback:
                        progress_callback(completed, total, comp_name)
                    self.log(f"✓ Completed {completed}/{total}: {comp_name}", "SUCCESS")
                except Exception as e:
                    self.log(f"✗ Error scraping {comp['name']}: {e}", "ERROR")
                    completed += 1

    def create_strategic_briefing(self, brand_name: str):
        """Strategisches Dossier erstellen (Enhancement #1005: inkl. Kurzbeschreibung)."""
        data = self.competitor_data.get(brand_name, {})
        if "error" in data:
            return

        system_prompt = "Du bist ein erfahrener Brand Strategist. Erstelle prägnante, strategische Analysen im Markdown-Format."

        # Alle gefilterten Brand Colors verwenden (bereits auf 6-8 reduziert)
        colors = data.get('colors', [])
        fonts = data.get('fonts', [])[:3]
        description = data.get('description', '')[:200]  # Erste 200 Zeichen

        user_prompt = f"""
BRAND INTEL REPORT

Marke: {brand_name}
Branche: {self.industry_info.get('branche')}
Primärfarben: {colors}
Typografie: {fonts}
Meta-Description: {description}

ANALYSE-ANFORDERUNG:
1. Marken-Archetyp (Hero, Sage, Rebel, etc.) mit Begründung
2. Visuelle Strategie: Wirkung von Farbe+Typo auf die Zielgruppe
3. 2-3 konkrete Differenzierungspunkte zur Referenzmarke

Format: Markdown, prägnant (max. 300 Wörter)
"""

        content = self.ask_ai(system_prompt, user_prompt)

        path = self.data_path / brand_name.replace(" ", "_") / "briefing.md"
        # Stelle sicher, dass der Ordner existiert
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f: f.write(content)
        self.log(f"Briefing erstellt: {path}", "SUCCESS")

        # Enhancement #1005: Generiere Kurzbeschreibung für UI
        summary_prompt = f"""
Erstelle eine prägnante 2-3 Satz Kurzbeschreibung der Markenpositionierung für {brand_name}.

Kontext:
- Branche: {self.industry_info.get('branche')}
- Meta-Description: {description}
- Primärfarben: {colors[:3]}

Anforderung: Max. 200 Zeichen, marketingorientiert, keine technischen Details.
Format: Nur der Text, keine Überschriften oder Markdown.
"""
        summary = self.ask_ai("Du bist ein Brand Copywriter.", summary_prompt)

        # Speichere Summary in competitor_data (für UI-Zugriff)
        self.competitor_data[brand_name]['summary'] = summary.strip()
        self.log(f"Kurzbeschreibung generiert für {brand_name}", "SUCCESS")

    def _calculate_metrics(self):
        """Berechnet strukturierte Metriken für Audit."""
        total_brands = len(self.competitors)
        successful_scrapes = sum(
            1 for d in self.competitor_data.values()
            if 'error' not in d and d.get('colors')
        )

        # Fehleranalyse
        errors = [l for l in self.audit_log if l['level'] == 'ERROR']
        error_types = {'SSL': 0, 'Timeout': 0, 'Other': 0}
        error_details = []

        for e in errors:
            msg = e['message']
            if 'SSL' in msg or 'CERT' in msg:
                error_types['SSL'] += 1
                # Extrahiere Brand-Name aus Message
                brand = msg.split('bei ')[-1].split(':')[0] if 'bei ' in msg else 'Unknown'
                error_details.append({
                    'brand': brand,
                    'type': 'SSL',
                    'message': msg
                })
            elif 'Timeout' in msg or 'timeout' in msg:
                error_types['Timeout'] += 1
            else:
                error_types['Other'] += 1

        # Datenqualität
        quality_data = []
        for name, data in self.competitor_data.items():
            if 'error' in data:
                quality_data.append({
                    'brand': name,
                    'colors': 0,
                    'fonts': 0,
                    'images': 0,
                    'icons': 0,  # Enhancement #1013
                    'videos': 0,  # Enhancement #1014
                    'briefing': False,
                    'status': '❌'
                })
            else:
                colors = len(data.get('colors', []))
                fonts = len(data.get('fonts', []))
                images = len(data.get('images', []))
                icons = len(data.get('icons', []))  # Enhancement #1013
                videos = len(data.get('videos', []))  # Enhancement #1014

                # Status-Logik
                status = '✓'
                if colors < 15 or images == 0:
                    status = '⚠️ SSL' if any(
                        e['brand'] == name and e['type'] == 'SSL'
                        for e in error_details
                    ) else '⚠️'

                quality_data.append({
                    'brand': name,
                    'colors': colors,
                    'fonts': fonts,
                    'images': images,
                    'icons': icons,  # Enhancement #1013
                    'videos': videos,  # Enhancement #1014
                    'briefing': True,
                    'status': status
                })

        # Durchschnittswerte (nur erfolgreiche)
        successful_data = [d for d in quality_data if d['status'] in ['✓', '⚠️']]
        avg_colors = sum(d['colors'] for d in successful_data) / len(successful_data) if successful_data else 0
        avg_fonts = sum(d['fonts'] for d in successful_data) / len(successful_data) if successful_data else 0
        avg_images = sum(d['images'] for d in successful_data) / len(successful_data) if successful_data else 0
        avg_icons = sum(d['icons'] for d in successful_data) / len(successful_data) if successful_data else 0  # Enhancement #1013
        avg_videos = sum(d['videos'] for d in successful_data) / len(successful_data) if successful_data else 0  # Enhancement #1014

        return {
            'total_brands': total_brands,
            'successful_scrapes': successful_scrapes,
            'success_rate': successful_scrapes / total_brands if total_brands else 0,
            'avg_colors': avg_colors,
            'avg_fonts': avg_fonts,
            'avg_images': avg_images,
            'avg_icons': avg_icons,  # Enhancement #1013
            'avg_videos': avg_videos,  # Enhancement #1014
            'error_types': error_types,
            'error_details': error_details,
            'quality_data': quality_data,
            'total_runtime': time.time() - self.start_time,
            'api_calls': self.api_call_count
        }

    def create_audit_report(self):
        """Erstellt strukturiertes Audit-Report mit ML-Feedback-Metriken."""
        metrics = self._calculate_metrics()
        path = self.base_path / "system_audit.md"

        try:
            with open(path, "w", encoding="utf-8") as f:
                # Header
                f.write(f"# System Audit Report\n\n")
                f.write(f"**Projekt:** {self.project_name} | **Generiert:** {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                f.write(f"**Modell:** {self.model} | **Laufzeit:** {metrics['total_runtime']//60:.0f}m {metrics['total_runtime']%60:.0f}s\n\n")
                f.write("---\n\n")

                # Executive Summary
                f.write("## Executive Summary\n\n")
                f.write("| Metrik | Wert | Status |\n")
                f.write("|--------|------|--------|\n")

                success_rate = metrics['success_rate']
                rate_status = "✓" if success_rate >= 0.8 else "⚠️" if success_rate >= 0.5 else "❌"

                f.write(f"| Wettbewerber gesamt | {metrics['total_brands']} | ✓ |\n")
                f.write(f"| Scraping-Erfolgsrate | {metrics['successful_scrapes']}/{metrics['total_brands']} ({success_rate:.0%}) | {rate_status} |\n")
                f.write(f"| Farben Ø pro Brand | {metrics['avg_colors']:.1f} | {'✓' if metrics['avg_colors'] >= 15 else '⚠️'} |\n")
                f.write(f"| Bilder Ø pro Brand | {metrics['avg_images']:.1f} | {'✓' if metrics['avg_images'] >= 10 else '⚠️'} |\n")
                f.write(f"| Icons Ø pro Brand | {metrics['avg_icons']:.1f} | {'✓' if metrics['avg_icons'] >= 3 else '⚠️'} |\n")  # Enhancement #1013
                f.write(f"| Videos Ø pro Brand | {metrics['avg_videos']:.1f} | {'✓' if metrics['avg_videos'] >= 1 else '⚠️'} |\n")  # Enhancement #1014
                f.write(f"| Claude API Calls | {metrics['api_calls']} | ✓ |\n")

                total_errors = sum(metrics['error_types'].values())
                f.write(f"| Fehler (kritisch) | {total_errors} | {'✓' if total_errors == 0 else '⚠️'} |\n\n")

                # Qualitätsbewertung
                if success_rate >= 0.8:
                    quality = "✓ Hoch"
                elif success_rate >= 0.5:
                    quality = f"⚠️ Mittel ({total_errors} Fehler)"
                else:
                    quality = f"❌ Niedrig ({total_errors} Fehler, {success_rate:.0%} Erfolg)"
                f.write(f"**Qualitätsbewertung:** {quality}\n\n")
                f.write("---\n\n")

                # Fehleranalyse
                if metrics['error_details']:
                    f.write("## Fehleranalyse\n\n")
                    f.write(f"### Kritische Fehler ({len(metrics['error_details'])})\n\n")

                    for i, err in enumerate(metrics['error_details'], 1):
                        f.write(f"**{i}. {err['brand']} - {err['type']}-Fehler**\n")
                        f.write(f"- Fehler: `{err['message'][:100]}`\n")

                        # Impact aus quality_data
                        brand_quality = next((q for q in metrics['quality_data'] if q['brand'] == err['brand']), None)
                        if brand_quality:
                            f.write(f"- Impact: {brand_quality['images']} Bilder, {brand_quality['colors']} Farben\n")

                        if err['type'] == 'SSL':
                            f.write(f"- Empfehlung: Aktiviere `ignore_https_errors=True` bei Playwright Context (Zeile 297)\n\n")
                        else:
                            f.write(f"- Empfehlung: URL-Validierung vor Scraping\n\n")

                    # Pattern-Analyse
                    f.write("### Pattern-Analyse\n")
                    ssl_errors = metrics['error_types']['SSL']
                    if ssl_errors > 0:
                        f.write(f"- SSL-Fehler → 100% Bildverlust ({ssl_errors}/{ssl_errors} Fälle)\n")

                    low_color_brands = [q for q in metrics['quality_data'] if q['colors'] < 15 and q['colors'] > 0]
                    if low_color_brands:
                        f.write(f"- Brands mit <15 Farben → Vermutlich Scraping-Problem oder minimalistische Sites ({len(low_color_brands)} Fälle)\n")

                    f.write("\n---\n\n")

                # Datenqualität Details
                f.write("## Datenqualität Details\n\n")
                f.write("| Brand | Farben | Fonts | Bilder | Briefing | Status |\n")
                f.write("|-------|--------|-------|--------|----------|--------|\n")

                for q in metrics['quality_data']:
                    briefing_icon = "✓" if q['briefing'] else "❌"
                    f.write(f"| {q['brand']} | {q['colors']} | {q['fonts']} | {q['images']} | {briefing_icon} | {q['status']} |\n")

                # Durchschnitt nur erfolgreiche
                successful_quality = [q for q in metrics['quality_data'] if q['status'] in ['✓', '⚠️']]
                if successful_quality:
                    avg_c = sum(q['colors'] for q in successful_quality) / len(successful_quality)
                    avg_f = sum(q['fonts'] for q in successful_quality) / len(successful_quality)
                    avg_i = sum(q['images'] for q in successful_quality) / len(successful_quality)
                    f.write(f"\n**Durchschnitt (erfolgreiche Scrapes):** {avg_c:.1f} Farben | {avg_f:.1f} Fonts | {avg_i:.1f} Bilder\n\n")

                f.write("---\n\n")

                # API Performance (falls timing vorhanden)
                if self.timing:
                    f.write("## API Performance\n\n")
                    f.write("| Operation | Dauer |\n")
                    f.write("|-----------|-------|\n")

                    for op, duration in self.timing.items():
                        f.write(f"| {op} | {duration:.1f}s |\n")

                    total_api_time = sum(self.timing.values())
                    avg_api_time = total_api_time / len(self.timing) if self.timing else 0
                    f.write(f"\n**Total API Zeit:** {total_api_time:.1f}s | **Ø pro Call:** {avg_api_time:.1f}s\n\n")
                    f.write("---\n\n")

                # ML-Feedback Insights
                f.write("## ML-Feedback Insights\n\n")
                f.write("### Positive Patterns ✓\n")

                high_color_brands = [q for q in metrics['quality_data'] if q['colors'] >= 20]
                if high_color_brands:
                    f.write(f"- Brands mit klarer Corporate Identity liefern 20+ Farben ({len(high_color_brands)} Fälle)\n")

                high_font_brands = [q for q in metrics['quality_data'] if q['fonts'] >= 3]
                if high_font_brands:
                    f.write(f"- 3+ Fonts = professionelle Typografie-Strategie erkannt ({len(high_font_brands)} Fälle)\n")

                f.write("\n### Problematische Patterns ⚠️\n")

                if metrics['error_types']['SSL'] > 0:
                    ssl_brands_no_images = [q for q in metrics['quality_data'] if q['images'] == 0 and '⚠️ SSL' in q['status']]
                    f.write(f"- SSL-Fehler korrelieren mit 0 Bildern ({len(ssl_brands_no_images)}/{metrics['error_types']['SSL']} Fälle)\n")

                if low_color_brands:
                    f.write(f"- Brands <15 Farben = minimalistische Sites ODER Scraping-Problem ({len(low_color_brands)} Fälle)\n")

                f.write("\n### Empfehlungen für nächsten Run\n")

                if metrics['error_types']['SSL'] > 0:
                    f.write("1. Aktiviere `ignore_https_errors=True` bei Playwright Context (Zeile 297)\n")

                zero_image_brands = [q for q in metrics['quality_data'] if q['images'] == 0]
                if zero_image_brands:
                    f.write("2. Erhöhe Image-Retry-Logic von 0 auf 2 Versuche\n")

                if low_color_brands:
                    f.write("3. Filter: Brands mit <10 Farben → Log Warning für manuelle Review\n")

                f.write("\n---\n\n")

                # Trace Log
                f.write("## Trace Log\n\n```log\n")
                for l in self.audit_log:
                    f.write(f"{l['timestamp']} {l['level']} {l['message']}\n")
                f.write("```\n")

            self.log(f"Audit Report generiert: {path}", "SUCCESS")

        except Exception as e:
            self.log(f"Fehler bei Audit Report: {e}", "ERROR")

    # --- VISUALIZATION HELPERS ---
    def _hex_to_hsv(self, hex_code):
        hex_code = hex_code.lstrip('#')
        try:
            r, g, b = tuple(int(hex_code[i:i+2], 16) for i in (0, 2, 4))
            return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
        except ValueError:
            return (0, 0, 0)

    def _hex_to_rgb(self, hex_code):
        """Phase 3.2: Convert HEX to RGB tuple for color palette display."""
        hex_code = hex_code.lstrip('#')
        try:
            r, g, b = tuple(int(hex_code[i:i+2], 16) for i in (0, 2, 4))
            return (r, g, b)
        except ValueError:
            return (0, 0, 0)

    def _filter_brand_colors(self, color_list, color_weights):
        """
        3-Stufen Filterung für präzise Brand Colors.

        Args:
            color_list: Liste aller Hex-Farben
            color_weights: Dict {hex: weight}

        Returns:
            Liste von 6-8 strategischen Brand-Farben
        """
        if not color_list:
            return []

        # Vorbereitung: Farben mit HSV-Werten anreichern
        color_data = []
        for hex_code in color_list:
            if not hex_code.startswith('#') or len(hex_code) != 7:
                continue

            h, s, v = self._hex_to_hsv(hex_code)
            weight = color_weights.get(hex_code, 1)

            # Basis-Filter: Extreme ausschließen
            if v < 0.10 or v > 0.95:  # Near-black/near-white
                continue
            if s < 0.05 and not (s < 0.15 and 0.3 < v < 0.7):  # Pure grays (außer mittlere Grautöne)
                continue

            color_data.append({
                'hex': hex_code,
                'h': h,
                's': s,
                'v': v,
                'weight': weight
            })

        if not color_data:
            return []

        # STUFE 2: Color Clustering (k-Means im HSV-Raum)
        # Ziel: Ähnliche Farben zusammenfassen

        # Vorbereitung für k-Means: HSV als Features (H gewichtet wegen Zirkularität)
        X = np.array([
            [
                np.sin(c['h'] * 2 * np.pi),  # H als Sinus (zirkulär)
                np.cos(c['h'] * 2 * np.pi),  # H als Cosinus (zirkulär)
                c['s'],
                c['v']
            ]
            for c in color_data
        ])

        # Dynamische Cluster-Anzahl: min(Anzahl Farben / 3, 12)
        n_clusters = min(max(len(color_data) // 3, 6), 12)

        try:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(X)
        except Exception as e:
            self.log(f"k-Means Fehler: {e}. Fallback zu einfacher Filterung.", "INFO")
            # Fallback: Sortiere nach Gewicht und nimm Top 8
            color_data.sort(key=lambda x: x['weight'] * x['s'] * (1 - abs(x['v'] - 0.6)), reverse=True)
            return [c['hex'] for c in color_data[:8]]

        # Pro Cluster: Farbe mit höchstem Gewicht * Scoring behalten
        cluster_representatives = []
        for cluster_id in range(n_clusters):
            cluster_colors = [c for i, c in enumerate(color_data) if labels[i] == cluster_id]

            if not cluster_colors:
                continue

            # Scoring: Gewicht * Sättigung * (Präferenz für mittlere Helligkeit)
            for c in cluster_colors:
                c['score'] = c['weight'] * c['s'] * (1 - abs(c['v'] - 0.6))

            best = max(cluster_colors, key=lambda x: x['score'])
            cluster_representatives.append(best)

        # STUFE 3: Finale Selektion (Top 6-8)
        cluster_representatives.sort(key=lambda x: x['score'], reverse=True)

        # Sicherstellen: Diversität in Helligkeit
        final_colors = []
        has_dark = False
        has_light = False
        has_neutral = False

        for color in cluster_representatives:
            # Priorisiere wichtige Kategorien
            if color['v'] < 0.4 and not has_dark:
                final_colors.insert(0, color)  # Dunkle Farbe an den Anfang
                has_dark = True
            elif color['v'] > 0.7 and not has_light:
                final_colors.insert(min(1, len(final_colors)), color)
                has_light = True
            elif color['s'] < 0.2 and not has_neutral:
                final_colors.append(color)
                has_neutral = True
            elif len(final_colors) < 8:
                final_colors.append(color)

        # Falls zu wenig Farben: Top-Scores auffüllen
        if len(final_colors) < 6:
            for color in cluster_representatives:
                if color not in final_colors and len(final_colors) < 8:
                    final_colors.append(color)

        result = [c['hex'] for c in final_colors[:8]]

        self.log(f"Farbfilterung: {len(color_list)} → {len(result)} Brand Colors", "SUCCESS")
        return result

    def _save_design_cache(self, brand_name, design_data):
        """
        Speichert extrahierte Design-Daten als JSON-Cache für Export-Tools.
        Enhancement: Arbeitspaket 3 (#1015, #1010, #1011)

        Args:
            brand_name: Name des Competitors
            design_data: Dict mit colors, fonts, images, etc.
        """
        try:
            brand_folder = self.data_path / brand_name.replace(" ", "_")
            cache_path = brand_folder / "design_data.json"

            # Bereite Cache-Daten vor (ohne komplexe Objekte)
            cache_data = {
                "timestamp": datetime.now().isoformat(),
                "colors": design_data.get("colors", []),
                "raw_colors": design_data.get("raw_colors", []),
                "color_weights": design_data.get("color_weights", {}),
                "fonts": design_data.get("fonts", []),
                "url": design_data.get("url", ""),
                "description": design_data.get("description", ""),
                # Image-Pfade (relativ)
                "images": [
                    str(Path(img).name) if isinstance(img, str) else f"asset_{i}.png"
                    for i, img in enumerate(design_data.get("images", []))
                ],
                "icons": design_data.get("icons", []),
                "videos": design_data.get("videos", []),
                "logo": str(Path(design_data.get("logo", "")).name) if design_data.get("logo") else None
            }

            # Speichere als formatiertes JSON
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)

            self.log(f"✓ Design-Cache gespeichert: {cache_path.name}", "SUCCESS")

        except Exception as e:
            self.log(f"Cache-Speicherung fehlgeschlagen für {brand_name}: {e}", "INFO")

    def _get_dominant_brand_color(self, hex_list):
        """Identifiziert die dominante Markenfarbe mit verschärfter Filterung."""
        if not hex_list:
            return None

        candidates = []
        for hex_code in hex_list:
            if not hex_code.startswith('#') or len(hex_code) != 7:
                continue

            h, s, v = self._hex_to_hsv(hex_code)

            # VERSCHÄRFTE FILTER (statt v < 0.1 / v > 0.95 / s < 0.05):
            if v < 0.15 or v > 0.90:  # Near-Black/Near-White ausschließen
                continue
            if s < 0.15:  # Grautöne ausschließen
                continue

            # Scoring: Bevorzuge satte, mittelhelle Farben
            score = s * v * (1 - abs(v - 0.6))  # Peak bei v=0.6
            candidates.append((score, hex_code, h, s, v))

        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0] if candidates else None

    def generate_brand_universe_html(self):
        """Modern, clean Brand Universe with glassmorphism design."""

        brands_data = []

        # Collect competitors
        for name, data in self.competitor_data.items():
            if "error" in data or not data.get("colors"):
                continue

            best_color = self._get_dominant_brand_color(data["colors"])
            if best_color and best_color[0] > 0:
                score, hex_code, h, s, v = best_color
                radius_percent = 15 + (s * 30)
                angle_rad = h * 2 * math.pi
                left_pos = 50 + (radius_percent * math.sin(angle_rad))
                top_pos = 50 - (radius_percent * math.cos(angle_rad))

                brands_data.append({
                    'name': name,
                    'color': hex_code,
                    'left': left_pos,
                    'top': top_pos,
                    'colors': data.get('colors', [])[:5],
                    'fonts': data.get('fonts', [])[:3],
                    'saturation': s,
                    'hue': h,
                    'isRef': False
                })

        # Reference brand
        if self.ref_brand_data and self.ref_brand_data.get("colors"):
            best_color = self._get_dominant_brand_color(self.ref_brand_data["colors"])
            if best_color and best_color[0] > 0:
                score, hex_code, h, s, v = best_color
                radius_percent = 15 + (s * 30)
                angle_rad = h * 2 * math.pi
                left_pos = 50 + (radius_percent * math.sin(angle_rad))
                top_pos = 50 - (radius_percent * math.cos(angle_rad))
                ref_name = self.ref_brand_data.get('display_name', 'Eigene Marke')

                brands_data.append({
                    'name': ref_name,
                    'color': hex_code,
                    'left': left_pos,
                    'top': top_pos,
                    'colors': self.ref_brand_data.get('colors', [])[:5],
                    'fonts': self.ref_brand_data.get('fonts', [])[:3],
                    'saturation': s,
                    'hue': h,
                    'isRef': True
                })

        import json
        brands_json = json.dumps(brands_data)

        # Build clean HTML with glassmorphism
        html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Brand Universe</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600&display=swap');
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
:root {{
  --bg-base: #FAFAFA; --surface: #FFFFFF; --text-main: #18181B; --text-muted: #71717A;
  --border: #E4E4E7; --primary: #2B76F7; --accent: #FF7043;
  --shadow-card: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03);
  --shadow-glass: 0 8px 32px 0 rgba(31,38,135,0.07); --radius: 16px;
}}
@keyframes fadeIn {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:translateY(0); }} }}
body {{
  background: var(--bg-base);
  background-image: radial-gradient(at 10% 10%, rgba(43,118,247,0.08) 0, transparent 50%),
                    radial-gradient(at 90% 90%, rgba(255,112,67,0.08) 0, transparent 50%);
  background-attachment: fixed; color: var(--text-main); font-family: 'Inter', sans-serif;
  -webkit-font-smoothing: antialiased; padding: 40px 24px; min-height: 100vh;
}}
.container {{ max-width: 900px; margin: 0 auto; animation: fadeIn 0.6s ease-out; }}
.header {{ text-align: center; margin-bottom: 48px; }}
.header-badge {{
  display: inline-flex; align-items: center; gap: 6px; background: var(--surface);
  border: 1px solid var(--border); padding: 6px 12px; border-radius: 20px;
  font-size: 12px; font-weight: 600; color: var(--text-muted); margin-bottom: 16px;
}}
.header-dot {{ width: 8px; height: 8px; background: var(--accent); border-radius: 50%; }}
h1 {{
  font-family: 'Playfair Display', serif; font-size: 36px; color: var(--text-main);
  margin-bottom: 8px; letter-spacing: -0.5px;
}}
.subtitle {{ color: var(--text-muted); font-size: 14px; }}
.universe-wrapper {{
  background: rgba(255,255,255,0.65); backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px); border: 1px solid rgba(255,255,255,0.8);
  box-shadow: var(--shadow-glass); border-radius: var(--radius); padding: 48px;
  position: relative; min-height: 500px; display: flex; justify-content: center; align-items: center;
}}
.legend {{
  position: absolute; top: 20px; left: 20px; background: rgba(255,255,255,0.95);
  padding: 12px 16px; border-radius: 12px; border: 1px solid var(--border);
  font-size: 12px; z-index: 10; backdrop-filter: blur(8px);
}}
.legend-item {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-weight: 500; }}
.legend-item:last-child {{ margin-bottom: 0; }}
.legend-dot {{
  width: 10px; height: 10px; border-radius: 50%; box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}}
.color-wheel {{
  width: 400px; height: 400px; border-radius: 50%;
  background: radial-gradient(circle, #ffffff 0%, transparent 65%),
              conic-gradient(from 0deg, #f00, #ff0, #0f0, #0ff, #00f, #f0f, #f00);
  position: relative; box-shadow: inset 0 0 0 1px rgba(0,0,0,0.06); opacity: 0.85;
}}
.brand-point {{
  position: absolute; width: 14px; height: 14px; border-radius: 50%;
  border: 2.5px solid #fff; box-shadow: 0 3px 8px rgba(0,0,0,0.15), 0 0 0 1px rgba(0,0,0,0.05);
  transform: translate(-50%, -50%); cursor: pointer;
  transition: all 0.25s cubic-bezier(0.4,0,0.2,1); z-index: 5;
}}
.brand-point:hover {{
  width: 18px; height: 18px; box-shadow: 0 6px 16px rgba(0,0,0,0.2), 0 0 0 3px rgba(43,118,247,0.2);
  z-index: 15;
}}
.brand-point.ref {{
  width: 18px; height: 18px; border-color: var(--accent);
  box-shadow: 0 4px 12px rgba(255,112,67,0.3), 0 0 0 1px rgba(255,112,67,0.4); z-index: 10;
}}
.brand-point.ref:hover {{
  width: 22px; height: 22px; box-shadow: 0 8px 20px rgba(255,112,67,0.4), 0 0 0 4px rgba(255,112,67,0.2);
}}
.point-label {{
  position: absolute; transform: translate(-50%, 20px); background: var(--surface);
  padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600;
  white-space: nowrap; box-shadow: var(--shadow-card); pointer-events: none;
  opacity: 0; transition: opacity 0.2s; border: 1px solid var(--border); color: var(--text-main);
}}
.brand-point:hover .point-label {{ opacity: 1; }}
.details-panel {{
  position: fixed; right: -380px; top: 0; width: 360px; height: 100vh;
  background: linear-gradient(180deg, #FFFFFF 0%, #F9FAFB 100%);
  border-left: 1px solid var(--border); box-shadow: -4px 0 20px rgba(0,0,0,0.08);
  padding: 32px 24px; transition: right 0.4s cubic-bezier(0.4,0,0.2,1);
  z-index: 100; overflow-y: auto;
}}
.details-panel.open {{ right: 0; }}
.close-btn {{
  position: absolute; top: 20px; right: 20px; width: 32px; height: 32px;
  border-radius: 50%; background: var(--surface); border: 1px solid var(--border);
  color: var(--text-muted); font-size: 20px; cursor: pointer;
  display: flex; align-items: center; justify-content: center; transition: all 0.2s;
}}
.close-btn:hover {{
  background: var(--primary); color: #fff; border-color: var(--primary); transform: rotate(90deg);
}}
.panel-title {{ font-size: 22px; font-weight: 700; margin-bottom: 6px; color: var(--text-main); }}
.panel-badge {{
  display: inline-block; padding: 4px 10px; background: rgba(43,118,247,0.1);
  color: var(--primary); border-radius: 6px; font-size: 11px; font-weight: 600; margin-bottom: 24px;
}}
.panel-badge.ref {{ background: rgba(255,112,67,0.1); color: var(--accent); }}
.section {{ margin-bottom: 28px; }}
.section-title {{
  font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em;
  color: var(--text-muted); font-weight: 600; margin-bottom: 12px;
}}
.color-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
.color-swatch {{
  aspect-ratio: 1; border-radius: 10px; cursor: pointer; transition: transform 0.2s;
  box-shadow: 0 2px 6px rgba(0,0,0,0.08), inset 0 0 0 1px rgba(0,0,0,0.05);
}}
.color-swatch:hover {{ transform: scale(1.1); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }}
.font-list {{ list-style: none; }}
.font-list li {{
  padding: 10px 12px; background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; margin-bottom: 6px; font-size: 13px; transition: border-color 0.2s;
}}
.font-list li:hover {{ border-color: var(--primary); }}
.toast {{
  position: fixed; bottom: 24px; right: 24px; padding: 12px 20px;
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  box-shadow: var(--shadow-card); font-size: 13px; font-weight: 500;
  transform: translateY(100px); transition: transform 0.3s; z-index: 200;
}}
.toast.show {{ transform: translateY(0); }}
@media(max-width: 600px) {{
  h1 {{ font-size: 28px; }}
  .color-wheel {{ width: 300px; height: 300px; }}
  .universe-wrapper {{ padding: 32px 24px; }}
  .details-panel {{ width: 100%; right: -100%; }}
}}
</style>
</head>
<body>
<div class="container">
  <header class="header">
    <div class="header-badge"><div class="header-dot"></div>Brand Positioning Analysis</div>
    <h1>Brand Universe</h1>
    <p class="subtitle">Chromatic positioning map • Hue (angle) × Saturation (radius)</p>
  </header>
  <div class="universe-wrapper">
    <div class="legend" id="legend"></div>
    <div class="color-wheel"><div id="brandPoints"></div></div>
  </div>
</div>
<div class="details-panel" id="detailsPanel">
  <div class="close-btn" onclick="closeDetails()">×</div>
  <h2 class="panel-title" id="panelName">Brand Name</h2>
  <span class="panel-badge" id="panelBadge">Competitor</span>
  <div class="section">
    <h3 class="section-title">Color Palette</h3>
    <div class="color-grid" id="panelColors"></div>
  </div>
  <div class="section">
    <h3 class="section-title">Typography</h3>
    <ul class="font-list" id="panelFonts"></ul>
  </div>
  <div class="section">
    <h3 class="section-title">Metrics</h3>
    <div style="font-size:13px;color:var(--text-muted);">
      <div style="margin-bottom:6px;"><strong style="color:var(--text-main);">Saturation:</strong> <span id="metricSat">-</span></div>
      <div><strong style="color:var(--text-main);">Hue:</strong> <span id="metricHue">-</span></div>
    </div>
  </div>
</div>
<div class="toast" id="toast">Color copied!</div>
<script>
const brands = {brands_json};
const pointsContainer = document.getElementById('brandPoints');
brands.forEach(b => {{
  const point = document.createElement('div');
  point.className = 'brand-point' + (b.isRef ? ' ref' : '');
  point.style.left = b.left + '%';
  point.style.top = b.top + '%';
  point.style.background = b.color;
  point.onclick = () => showDetails(b);
  const label = document.createElement('div');
  label.className = 'point-label';
  label.textContent = b.name;
  point.appendChild(label);
  pointsContainer.appendChild(point);
}});
const legend = document.getElementById('legend');
const refBrands = brands.filter(b => b.isRef);
const compBrands = brands.filter(b => !b.isRef).slice(0, 5);
if (refBrands.length > 0) {{
  refBrands.forEach(b => {{
    const item = document.createElement('div');
    item.className = 'legend-item';
    item.innerHTML = `<div class="legend-dot" style="background:${{b.color}};border:2px solid #FF7043;"></div><span>${{b.name}} (Ref)</span>`;
    legend.appendChild(item);
  }});
}}
compBrands.forEach(b => {{
  const item = document.createElement('div');
  item.className = 'legend-item';
  item.innerHTML = `<div class="legend-dot" style="background:${{b.color}}"></div><span>${{b.name}}</span>`;
  legend.appendChild(item);
}});
function showDetails(brand) {{
  document.getElementById('panelName').textContent = brand.name;
  const badge = document.getElementById('panelBadge');
  badge.textContent = brand.isRef ? 'Reference Brand' : 'Competitor';
  badge.className = 'panel-badge' + (brand.isRef ? ' ref' : '');
  const colorGrid = document.getElementById('panelColors');
  colorGrid.innerHTML = brand.colors.map(c => `<div class="color-swatch" style="background:${{c}}" onclick="copyColor('${{c}}')" title="${{c}}"></div>`).join('');
  const fontList = document.getElementById('panelFonts');
  fontList.innerHTML = brand.fonts.length > 0 ? brand.fonts.map(f => `<li>${{f}}</li>`).join('') : '<li style="color:var(--text-muted);border-style:dashed;">No fonts detected</li>';
  document.getElementById('metricSat').textContent = Math.round(brand.saturation * 100) + '%';
  document.getElementById('metricHue').textContent = Math.round(brand.hue * 360) + '°';
  document.getElementById('detailsPanel').classList.add('open');
}}
function closeDetails() {{ document.getElementById('detailsPanel').classList.remove('open'); }}
function copyColor(hex) {{
  navigator.clipboard.writeText(hex).then(() => {{
    const toast = document.getElementById('toast');
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 2000);
  }});
}}
</script>
</body>
</html>"""
        return html_content

    def _encode_logo_base64(self, file_path, max_size_kb=500):
        """Encodiert ein Bild als base64 Data-URI fuer Inline-Embedding."""
        try:
            p = Path(file_path)
            if not p.exists():
                return ""
            if p.stat().st_size > max_size_kb * 1024:
                return ""
            mime_map = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
                        '.gif': 'image/gif', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.ico': 'image/x-icon'}
            mime = mime_map.get(p.suffix.lower(), 'image/png')
            import base64
            data = base64.b64encode(p.read_bytes()).decode('utf-8')
            return f"data:{mime};base64,{data}"
        except Exception:
            return ""

    def _generate_key_insights(self):
        """Generiert strategische Key Insights via 1 Claude API Call."""
        brands_summary = []
        all_brands = list(self.competitor_data.items())
        if self.ref_brand_data:
            ref_name = self.ref_brand_data.get('display_name', 'Eigene Marke')
            all_brands.insert(0, (ref_name, self.ref_brand_data))

        for name, data in all_brands:
            if "error" in data:
                continue
            brands_summary.append({
                "name": name,
                "colors": data.get("colors", [])[:5],
                "fonts": data.get("fonts", [])[:3],
                "summary": data.get("summary", "")[:150]
            })

        if not brands_summary:
            return {
                "differentiation_opportunities": ["Keine Daten verfuegbar"],
                "color_trends": "Keine Farbdaten vorhanden.",
                "font_patterns": "Keine Font-Daten vorhanden.",
                "market_position_summary": "Analyse konnte nicht durchgefuehrt werden."
            }

        system_prompt = (
            "Du bist ein Senior Brand Strategist. Analysiere die Wettbewerbslandschaft "
            "und identifiziere strategische Differenzierungschancen. "
            "WICHTIG: Antworte AUSSCHLIESSLICH mit validem JSON."
        )
        user_prompt = f"""Analysiere diese Marken-Daten und erstelle strategische Insights.

MARKEN-DATEN:
{json.dumps(brands_summary, ensure_ascii=False, indent=2)}

BRANCHE: {self.industry_info.get('branche', 'Unbekannt')}

Antworte mit exakt diesem JSON-Format:
{{
  "differentiation_opportunities": ["Chance 1", "Chance 2", "Chance 3"],
  "color_trends": "2-3 Saetze ueber Farbtrends im Markt",
  "font_patterns": "1-2 Saetze ueber Typografie-Muster",
  "market_position_summary": "2-3 Saetze ueber die Marktpositionierung"
}}"""

        result = self.ask_ai(system_prompt, user_prompt, json_mode=True)
        if isinstance(result, dict) and "error" not in result:
            return result
        return {
            "differentiation_opportunities": ["Daten noch nicht analysiert"],
            "color_trends": "Analyse ausstehend.",
            "font_patterns": "Analyse ausstehend.",
            "market_position_summary": "Analyse ausstehend."
        }

    def _build_universe_dots_svg(self):
        """Erstellt eine statische SVG-Version der Brand Universe Map."""
        svg_width, svg_height = 500, 500
        cx, cy = svg_width / 2, svg_height / 2
        max_r = svg_width * 0.42

        dots_svg = ""
        # Hintergrund-Kreise
        for frac in [0.33, 0.66, 1.0]:
            r = max_r * frac
            dots_svg += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2a2f45" stroke-width="1" stroke-dasharray="4,4"/>\n'

        # Achsenkreuz
        dots_svg += f'<line x1="{cx}" y1="{cy - max_r}" x2="{cx}" y2="{cy + max_r}" stroke="#2a2f45" stroke-width="1"/>\n'
        dots_svg += f'<line x1="{cx - max_r}" y1="{cy}" x2="{cx + max_r}" y2="{cy}" stroke="#2a2f45" stroke-width="1"/>\n'

        # Wettbewerber-Dots
        for name, data in self.competitor_data.items():
            if "error" in data or not data.get("colors"):
                continue
            best = self._get_dominant_brand_color(data["colors"])
            if not best or best[0] <= 0:
                continue
            _score, hex_code, h, s, _v = best
            radius_frac = 0.15 + (s * 0.30)
            angle_rad = h * 2 * math.pi
            x = cx + (max_r * radius_frac * math.sin(angle_rad) / 0.45)
            y = cy - (max_r * radius_frac * math.cos(angle_rad) / 0.45)
            short_name = name[:12] + "..." if len(name) > 12 else name
            dots_svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{hex_code}" stroke="#fff" stroke-width="2" opacity="0.9"/>\n'
            dots_svg += f'<text x="{x:.1f}" y="{y + 28:.1f}" text-anchor="middle" fill="#8b949e" font-size="10" font-family="Inter,sans-serif">{short_name}</text>\n'

        # Referenz-Marke
        if self.ref_brand_data and self.ref_brand_data.get("colors"):
            best = self._get_dominant_brand_color(self.ref_brand_data["colors"])
            if best and best[0] > 0:
                _score, hex_code, h, s, _v = best
                radius_frac = 0.15 + (s * 0.30)
                angle_rad = h * 2 * math.pi
                x = cx + (max_r * radius_frac * math.sin(angle_rad) / 0.45)
                y = cy - (max_r * radius_frac * math.cos(angle_rad) / 0.45)
                ref_name = self.ref_brand_data.get('display_name', 'Eigene Marke')
                short_name = ref_name[:12] + "..." if len(ref_name) > 12 else ref_name
                dots_svg += f'<polygon points="{x},{y-18} {x+6},{y-6} {x+18},{y-6} {x+8},{y+3} {x+12},{y+16} {x},{y+9} {x-12},{y+16} {x-8},{y+3} {x-18},{y-6} {x-6},{y-6}" fill="{hex_code}" stroke="#FF7043" stroke-width="2"/>\n'
                dots_svg += f'<text x="{x:.1f}" y="{y + 30:.1f}" text-anchor="middle" fill="#FF7043" font-size="11" font-weight="600" font-family="Inter,sans-serif">{short_name}</text>\n'

        return f'<svg viewBox="0 0 {svg_width} {svg_height}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:500px;height:auto;">\n<rect width="{svg_width}" height="{svg_height}" rx="16" fill="#0d1117"/>\n{dots_svg}</svg>'

    def _build_report_html(self, all_brands, insights, universe_svg, briefing_excerpts):
        """Erstellt das vollstaendige HTML-Template fuer den Brand Report."""
        date_str = datetime.now().strftime("%d.%m.%Y")
        industry = self.industry_info.get('branche', 'Marktanalyse')
        logo_svg_inline = LOGO_SVG.replace('width="512"', 'width="36"').replace('height="512"', 'height="36"')

        # --- Section 1: Header ---
        header_html = f"""
        <header class="report-header">
            <div class="header-left">
                <div class="logo-mark">{logo_svg_inline}</div>
                <div>
                    <h1 class="report-title">{self.project_name}</h1>
                    <p class="report-subtitle">Brand Competitive Analysis &middot; {industry}</p>
                </div>
            </div>
            <div class="header-right">
                <span class="header-date">{date_str}</span>
                {f'<span class="header-url">{self.ref_url}</span>' if self.ref_url else ''}
            </div>
        </header>"""

        # --- Section 2: Referenz-Marke ---
        ref_section = ""
        if self.ref_brand_data and "error" not in self.ref_brand_data:
            ref = self.ref_brand_data
            ref_name = ref.get('display_name', 'Eigene Marke')
            ref_colors_html = "".join(
                f'<div class="color-dot" style="background:{c};" title="{c}"></div>'
                for c in ref.get('colors', [])[:8]
            )
            ref_fonts = ", ".join(ref.get('fonts', [])[:3]) or "N/A"
            ref_summary = ref.get('summary', '')
            ref_logo_uri = self._encode_logo_base64(ref.get('logo', ''))
            ref_logo_html = f'<img src="{ref_logo_uri}" class="brand-logo" alt="{ref_name}">' if ref_logo_uri else f'<div class="brand-logo-placeholder">{ref_name[0]}</div>'

            ref_section = f"""
        <section class="section ref-section">
            <div class="section-badge">YOUR BRAND</div>
            <div class="ref-card">
                <div class="ref-header">
                    {ref_logo_html}
                    <div class="ref-info">
                        <h2>{ref_name}</h2>
                        <p class="ref-summary">{ref_summary}</p>
                    </div>
                </div>
                <div class="ref-details">
                    <div class="detail-group">
                        <span class="detail-label">Colors</span>
                        <div class="color-row">{ref_colors_html}</div>
                    </div>
                    <div class="detail-group">
                        <span class="detail-label">Typography</span>
                        <span class="detail-value">{ref_fonts}</span>
                    </div>
                </div>
            </div>
        </section>"""

        # --- Section 3: Competitive Landscape (Grid Cards) ---
        cards_html = ""
        for name, data in self.competitor_data.items():
            if "error" in data:
                continue
            logo_uri = self._encode_logo_base64(data.get('logo', ''))
            logo_el = f'<img src="{logo_uri}" class="card-logo" alt="{name}">' if logo_uri else f'<div class="card-logo-placeholder">{name[0]}</div>'
            colors_html = "".join(
                f'<div class="color-dot-sm" style="background:{c};"></div>'
                for c in data.get('colors', [])[:5]
            )
            fonts = ", ".join(data.get('fonts', [])[:2]) or "N/A"
            summary = data.get('summary', '')[:120]
            cards_html += f"""
                <div class="comp-card">
                    <div class="card-header">
                        {logo_el}
                        <h3>{name}</h3>
                    </div>
                    <p class="card-summary">{summary}</p>
                    <div class="card-meta">
                        <div class="color-row-sm">{colors_html}</div>
                        <span class="card-fonts">{fonts}</span>
                    </div>
                </div>"""

        landscape_section = f"""
        <section class="section">
            <h2 class="section-title">Competitive Landscape</h2>
            <div class="cards-grid">{cards_html}
            </div>
        </section>""" if cards_html else ""

        # --- Section 4: Color Comparison ---
        color_rows_html = ""
        # Referenz zuerst
        if self.ref_brand_data and "error" not in self.ref_brand_data:
            ref_name = self.ref_brand_data.get('display_name', 'Eigene Marke')
            ref_swatches = "".join(
                f'<div class="swatch" style="background:{c};" title="{c}"><span class="swatch-label">{c}</span></div>'
                for c in self.ref_brand_data.get('colors', [])[:8]
            )
            color_rows_html += f'<div class="palette-row ref-palette"><span class="palette-name">{ref_name}</span><div class="palette-swatches">{ref_swatches}</div></div>\n'

        for name, data in self.competitor_data.items():
            if "error" in data or not data.get("colors"):
                continue
            swatches = "".join(
                f'<div class="swatch" style="background:{c};" title="{c}"><span class="swatch-label">{c}</span></div>'
                for c in data.get('colors', [])[:8]
            )
            color_rows_html += f'<div class="palette-row"><span class="palette-name">{name}</span><div class="palette-swatches">{swatches}</div></div>\n'

        color_section = f"""
        <section class="section">
            <h2 class="section-title">Color Comparison</h2>
            <div class="palettes-container">{color_rows_html}</div>
        </section>""" if color_rows_html else ""

        # --- Section 5: Brand Universe SVG ---
        universe_section = f"""
        <section class="section">
            <h2 class="section-title">Brand Universe</h2>
            <p class="section-desc">Polar map: Hue = angle, Saturation = distance from center</p>
            <div class="universe-container">{universe_svg}</div>
        </section>""" if universe_svg else ""

        # --- Section 6: Key Insights ---
        opps_html = "".join(f"<li>{o}</li>" for o in insights.get("differentiation_opportunities", []))
        insights_section = f"""
        <section class="section insights-section">
            <h2 class="section-title">Key Insights</h2>
            <div class="insights-grid">
                <div class="insight-card">
                    <h3>Differentiation Opportunities</h3>
                    <ul>{opps_html}</ul>
                </div>
                <div class="insight-card">
                    <h3>Color Trends</h3>
                    <p>{insights.get('color_trends', '')}</p>
                </div>
                <div class="insight-card">
                    <h3>Font Patterns</h3>
                    <p>{insights.get('font_patterns', '')}</p>
                </div>
                <div class="insight-card full-width">
                    <h3>Market Position</h3>
                    <p>{insights.get('market_position_summary', '')}</p>
                </div>
            </div>
        </section>"""

        # --- Section 7: Deep Dives (Accordions) ---
        accordions_html = ""
        for idx, (name, excerpt) in enumerate(briefing_excerpts.items()):
            data = self.competitor_data.get(name, {})
            full_colors = "".join(
                f'<div class="swatch" style="background:{c};" title="{c}"><span class="swatch-label">{c}</span></div>'
                for c in data.get('colors', [])[:12]
            )
            accordions_html += f"""
                <details class="deep-dive">
                    <summary>{name}</summary>
                    <div class="dive-content">
                        <div class="dive-briefing">{excerpt}</div>
                        <div class="dive-palette">{full_colors}</div>
                    </div>
                </details>"""

        dives_section = f"""
        <section class="section">
            <h2 class="section-title">Deep Dives</h2>
            {accordions_html}
        </section>""" if accordions_html else ""

        # --- Footer ---
        footer_html = f"""
        <footer class="report-footer">
            <span>Generated by Brand Scouter &middot; {date_str} &middot; Model: {self.model}</span>
        </footer>"""

        # --- Full HTML ---
        html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{self.project_name} - Brand Report</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*{{box-sizing:border-box;margin:0;padding:0;}}
:root{{
  --bg:#0a0e1a;--bg2:#111827;--surface:#161b22;--surface2:#1e2433;
  --border:#2a2f45;--text:#e6edf3;--muted:#8b949e;
  --primary:#2B76F7;--accent:#FF7043;--accent-glow:rgba(255,112,67,0.15);
  --radius:12px;--radius-lg:16px;
}}
body{{
  background:linear-gradient(135deg,var(--bg) 0%,#1a1f35 100%);
  color:var(--text);font-family:'Inter',system-ui,sans-serif;
  line-height:1.6;padding:0;margin:0;
}}
.report-wrap{{max-width:1100px;margin:0 auto;padding:40px 32px;}}

/* Header */
.report-header{{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:32px;border-bottom:1px solid var(--border);margin-bottom:40px;}}
.header-left{{display:flex;align-items:center;gap:16px;}}
.logo-mark{{flex-shrink:0;}}
.report-title{{font-size:28px;font-weight:800;letter-spacing:-0.5px;color:var(--text);}}
.report-subtitle{{font-size:14px;color:var(--muted);margin-top:4px;}}
.header-right{{text-align:right;display:flex;flex-direction:column;gap:4px;}}
.header-date{{font-size:13px;color:var(--muted);}}
.header-url{{font-size:12px;color:var(--primary);word-break:break-all;max-width:260px;}}

/* Sections */
.section{{margin-bottom:48px;}}
.section-title{{font-size:20px;font-weight:700;margin-bottom:16px;padding-bottom:8px;border-bottom:2px solid var(--accent);display:inline-block;}}
.section-desc{{font-size:13px;color:var(--muted);margin-bottom:16px;}}
.section-badge{{display:inline-block;background:var(--accent);color:#fff;font-size:11px;font-weight:700;padding:4px 12px;border-radius:6px;margin-bottom:12px;letter-spacing:0.5px;}}

/* Ref Section */
.ref-section{{}}
.ref-card{{background:var(--surface);border:2px solid var(--accent);border-radius:var(--radius-lg);padding:24px;}}
.ref-header{{display:flex;align-items:center;gap:16px;margin-bottom:16px;}}
.brand-logo{{width:64px;height:64px;object-fit:contain;border-radius:var(--radius);background:var(--bg2);padding:4px;}}
.brand-logo-placeholder{{width:64px;height:64px;display:flex;align-items:center;justify-content:center;background:var(--accent);color:#fff;font-size:28px;font-weight:700;border-radius:var(--radius);}}
.ref-info h2{{font-size:22px;font-weight:700;}}
.ref-summary{{font-size:14px;color:var(--accent);font-style:italic;margin-top:4px;}}
.ref-details{{display:flex;gap:32px;flex-wrap:wrap;}}
.detail-group{{display:flex;flex-direction:column;gap:6px;}}
.detail-label{{font-size:11px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:0.5px;}}
.detail-value{{font-size:14px;color:var(--text);}}
.color-row{{display:flex;gap:6px;flex-wrap:wrap;}}
.color-dot{{width:28px;height:28px;border-radius:50%;border:2px solid rgba(255,255,255,0.15);}}

/* Cards Grid */
.cards-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px;}}
.comp-card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:20px;transition:border-color 0.2s;}}
.comp-card:hover{{border-color:var(--primary);}}
.card-header{{display:flex;align-items:center;gap:12px;margin-bottom:10px;}}
.card-logo{{width:40px;height:40px;object-fit:contain;border-radius:8px;background:var(--bg2);padding:2px;}}
.card-logo-placeholder{{width:40px;height:40px;display:flex;align-items:center;justify-content:center;background:var(--primary);color:#fff;font-size:18px;font-weight:700;border-radius:8px;}}
.card-header h3{{font-size:16px;font-weight:600;}}
.card-summary{{font-size:13px;color:var(--muted);margin-bottom:12px;line-height:1.5;}}
.card-meta{{display:flex;justify-content:space-between;align-items:center;}}
.color-row-sm{{display:flex;gap:4px;}}
.color-dot-sm{{width:18px;height:18px;border-radius:50%;border:1.5px solid rgba(255,255,255,0.1);}}
.card-fonts{{font-size:11px;color:var(--muted);}}

/* Color Comparison */
.palettes-container{{display:flex;flex-direction:column;gap:12px;}}
.palette-row{{display:flex;align-items:center;gap:16px;padding:12px 16px;background:var(--surface);border-radius:var(--radius);border:1px solid var(--border);}}
.palette-row.ref-palette{{border-color:var(--accent);border-width:2px;}}
.palette-name{{min-width:140px;font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.palette-swatches{{display:flex;gap:4px;flex-wrap:wrap;flex:1;}}
.swatch{{width:48px;height:32px;border-radius:6px;position:relative;border:1px solid rgba(255,255,255,0.08);}}
.swatch-label{{position:absolute;bottom:-16px;left:50%;transform:translateX(-50%);font-size:8px;color:var(--muted);white-space:nowrap;font-family:monospace;opacity:0;transition:opacity 0.2s;}}
.swatch:hover .swatch-label{{opacity:1;}}

/* Universe */
.universe-container{{display:flex;justify-content:center;padding:16px 0;}}

/* Insights */
.insights-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;}}
.insight-card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;}}
.insight-card.full-width{{grid-column:1/-1;}}
.insight-card h3{{font-size:14px;font-weight:600;color:var(--accent);margin-bottom:10px;}}
.insight-card p{{font-size:13px;color:var(--muted);line-height:1.6;}}
.insight-card ul{{list-style:none;padding:0;}}
.insight-card li{{font-size:13px;color:var(--muted);padding:6px 0;border-bottom:1px solid var(--border);line-height:1.5;}}
.insight-card li:last-child{{border-bottom:none;}}
.insight-card li::before{{content:"→ ";color:var(--accent);font-weight:600;}}

/* Deep Dives */
.deep-dive{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);margin-bottom:8px;overflow:hidden;}}
.deep-dive summary{{padding:16px 20px;font-weight:600;font-size:15px;cursor:pointer;list-style:none;display:flex;align-items:center;gap:8px;}}
.deep-dive summary::before{{content:"▶";font-size:10px;color:var(--accent);transition:transform 0.2s;}}
.deep-dive[open] summary::before{{transform:rotate(90deg);}}
.dive-content{{padding:0 20px 20px;}}
.dive-briefing{{font-size:13px;color:var(--muted);line-height:1.7;white-space:pre-wrap;margin-bottom:16px;}}
.dive-palette{{display:flex;gap:4px;flex-wrap:wrap;}}

/* Footer */
.report-footer{{text-align:center;padding-top:32px;border-top:1px solid var(--border);margin-top:48px;}}
.report-footer span{{font-size:12px;color:var(--muted);}}

/* Print Styles */
@media print{{
  body{{background:#fff !important;color:#1a1a1a !important;-webkit-print-color-adjust:exact;print-color-adjust:exact;}}
  .report-wrap{{max-width:100%;padding:20px;}}
  .report-header{{border-bottom-color:#ddd;}}
  .section-title{{color:#1a1a1a;border-bottom-color:var(--accent);}}
  .comp-card,.ref-card,.insight-card,.deep-dive,.palette-row{{background:#f9f9f9 !important;border-color:#ddd !important;}}
  .card-summary,.ref-summary,.dive-briefing,.insight-card p,.insight-card li{{color:#444 !important;}}
  .palette-name,.card-fonts,.detail-label,.header-date{{color:#666 !important;}}
  .report-footer span{{color:#999 !important;}}
  .deep-dive{{break-inside:avoid;}}
}}
@media(max-width:768px){{
  .report-wrap{{padding:20px 16px;}}
  .report-header{{flex-direction:column;gap:16px;}}
  .header-right{{text-align:left;}}
  .cards-grid{{grid-template-columns:1fr;}}
  .insights-grid{{grid-template-columns:1fr;}}
  .palette-name{{min-width:80px;font-size:11px;}}
}}
</style>
</head>
<body>
<div class="report-wrap">
{header_html}
{ref_section}
{landscape_section}
{color_section}
{universe_section}
{insights_section}
{dives_section}
{footer_html}
</div>
</body>
</html>"""
        return html

    def generate_brand_report_html(self):
        """Orchestriert die Erstellung des One-Page Brand Reports."""
        self.log("Starte Brand Report Generierung...")

        # 1. Key Insights generieren (1 API call)
        insights = self._generate_key_insights()

        # 2. Brand Universe SVG
        universe_svg = self._build_universe_dots_svg()

        # 3. Briefing-Excerpts laden
        briefing_excerpts = {}
        for name in self.competitor_data:
            if "error" in self.competitor_data[name]:
                continue
            briefing_path = self.data_path / name.replace(" ", "_") / "briefing.md"
            if briefing_path.exists():
                try:
                    text = briefing_path.read_text(encoding="utf-8")
                    # Kuerze auf ~500 Zeichen fuer den Report
                    briefing_excerpts[name] = text[:800] + ("..." if len(text) > 800 else "")
                except Exception:
                    briefing_excerpts[name] = "(Briefing nicht lesbar)"

        # 4. HTML generieren
        html = self._build_report_html(
            all_brands=self.competitor_data,
            insights=insights,
            universe_svg=universe_svg,
            briefing_excerpts=briefing_excerpts
        )

        # 5. Speichern
        report_path = self.base_path / "brand_report.html"
        try:
            report_path.write_text(html, encoding="utf-8")
            self.log(f"Brand Report gespeichert: {report_path}", "SUCCESS")
        except Exception as e:
            self.log(f"Fehler beim Speichern des Brand Reports: {e}", "ERROR")

        return html

    def generate_palette_view(self):
        """Phase 3.2: Interaktive Color Palette Display mit Copy-to-Clipboard und Details-Panel."""
        st.subheader("🎨 Brand Color Analysis")
        st.caption("Intelligente Filterung: Gewichtung → Clustering → Finale Selektion")

        # Brand Universe Map (falls vorhanden)
        st.divider()
        st.subheader("🌌 Brand Universe Map")
        st.caption("Polar visualization: Hue (angle) × Saturation (radius)")

        universe_html = self.generate_brand_universe_html()
        if universe_html:
            import streamlit.components.v1 as components
            components.html(universe_html, height=700, scrolling=False)
        else:
            st.info("Nicht genügend Farbdaten für Brand Universe verfügbar.")

        st.divider()

        for name, data in self.competitor_data.items():
            if "error" in data:
                # Empty State for missing data
                with st.expander(f"⚠️ {name} - Daten nicht verfügbar", expanded=False):
                    st.markdown(f"""
                    <div class="empty-state" style="padding: 30px; text-align: center;">
                        {get_warning_icon(48)}
                        <p style="margin-top: 12px; color: #8B949E;">
                            Daten konnten nicht geladen werden
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                continue

            colors = data.get('colors', [])
            raw_colors = data.get('raw_colors', [])
            color_weights = data.get('color_weights', {})

            if not colors:
                # Empty State for no colors
                with st.expander(f"⚠️ {name} - Keine Farben gefunden", expanded=False):
                    st.markdown(f"""
                    <div class="empty-state" style="padding: 30px; text-align: center;">
                        {get_info_icon(48)}
                        <h4 style="margin-top: 12px; color: #E6EDF3;">No colors detected</h4>
                        <p style="color: #8B949E; font-size: 14px;">
                            We couldn't extract any color information from this website.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                continue

            st.markdown(f"### {name}")

            # Phase 3.2: Enhanced Color Palette with Animations
            st.markdown("**🎯 Brand Colors** (click to copy)")

            # Generate unique ID for this brand
            brand_id = name.replace(" ", "_").replace("-", "_").lower()

            # Build color swatches HTML with enhanced interactivity
            swatches_html = ""
            for idx, hex_code in enumerate(colors[:8]):  # Limit to 8 primary colors
                weight = color_weights.get(hex_code, 0)
                h, s, v = self._hex_to_hsv(hex_code)
                rgb = self._hex_to_rgb(hex_code)

                swatches_html += f"""
                <div class="color-swatch-card" onclick="showColorDetails_{brand_id}('{hex_code}', {h}, {s}, {v}, {rgb[0]}, {rgb[1]}, {rgb[2]}, {weight})" style="animation-delay: {idx * 0.05}s;">
                    <div class="color-preview" style="background-color: {hex_code};"></div>
                    <div class="color-info">
                        <span class="color-code">{hex_code}</span>
                        <span class="color-weight">Weight: {weight}</span>
                    </div>
                </div>
                """

            # Metadaten
            hsv_values = [self._hex_to_hsv(c) for c in colors]
            avg_sat = sum(h[1] for h in hsv_values) / len(hsv_values)
            avg_val = sum(h[2] for h in hsv_values) / len(hsv_values)

            # Phase 3.2: Enhanced Color Palette HTML
            palette_html = f"""
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

                .color-palette-container {{
                    padding: 20px 0;
                    font-family: 'Inter', sans-serif;
                }}

                .color-swatches-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
                    gap: 16px;
                    margin-bottom: 20px;
                }}

                @keyframes fadeInUp {{
                    from {{
                        opacity: 0;
                        transform: translateY(20px);
                    }}
                    to {{
                        opacity: 1;
                        transform: translateY(0);
                    }}
                }}

                .color-swatch-card {{
                    background: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 12px;
                    padding: 8px;
                    cursor: pointer;
                    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
                    animation: fadeInUp 0.5s ease-out forwards;
                    opacity: 0;
                }}

                .color-swatch-card:hover {{
                    transform: scale(1.1) translateY(-4px);
                    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
                    border-color: #1f6feb;
                }}

                .color-preview {{
                    width: 100%;
                    padding-bottom: 100%;
                    border-radius: 8px;
                    margin-bottom: 8px;
                    box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
                    transition: transform 0.2s ease;
                }}

                .color-swatch-card:hover .color-preview {{
                    transform: scale(1.05);
                }}

                .color-info {{
                    display: flex;
                    flex-direction: column;
                    gap: 4px;
                }}

                .color-code {{
                    font-family: 'JetBrains Mono', monospace;
                    font-size: 11px;
                    font-weight: 500;
                    color: #e6edf3;
                }}

                .color-weight {{
                    font-size: 9px;
                    color: #8b949e;
                }}

                /* Phase 3.2: Color Details Modal */
                .color-details-modal {{
                    display: none;
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background: rgba(0,0,0,0.75);
                    backdrop-filter: blur(4px);
                    z-index: 10000;
                    justify-content: center;
                    align-items: center;
                    animation: fadeIn 0.3s ease;
                }}

                .color-details-modal.show {{
                    display: flex;
                }}

                @keyframes fadeIn {{
                    from {{ opacity: 0; }}
                    to {{ opacity: 1; }}
                }}

                @keyframes slideIn {{
                    from {{
                        opacity: 0;
                        transform: scale(0.9) translateY(-20px);
                    }}
                    to {{
                        opacity: 1;
                        transform: scale(1) translateY(0);
                    }}
                }}

                .modal-content {{
                    background: linear-gradient(135deg, #161b22 0%, #0d1117 100%);
                    border: 1px solid #30363d;
                    border-radius: 16px;
                    padding: 30px;
                    max-width: 450px;
                    width: 90%;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
                    animation: slideIn 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                    position: relative;
                }}

                .modal-close {{
                    position: absolute;
                    top: 15px;
                    right: 15px;
                    width: 32px;
                    height: 32px;
                    border-radius: 50%;
                    background: #0d1117;
                    border: 1px solid #30363d;
                    color: #8b949e;
                    font-size: 20px;
                    cursor: pointer;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    transition: all 0.2s ease;
                }}

                .modal-close:hover {{
                    background: #f85149;
                    color: #fff;
                    border-color: #f85149;
                    transform: rotate(90deg);
                }}

                .modal-color-preview {{
                    width: 100%;
                    height: 200px;
                    border-radius: 12px;
                    margin-bottom: 25px;
                    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
                }}

                .modal-color-values {{
                    display: grid;
                    gap: 15px;
                }}

                .color-value-row {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    padding: 12px 16px;
                    background: #0d1117;
                    border: 1px solid #30363d;
                    border-radius: 10px;
                    transition: all 0.2s ease;
                    cursor: pointer;
                }}

                .color-value-row:hover {{
                    border-color: #1f6feb;
                    background: rgba(31, 111, 235, 0.1);
                }}

                .color-value-label {{
                    font-size: 12px;
                    font-weight: 600;
                    color: #8b949e;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}

                .color-value-code {{
                    font-family: 'JetBrains Mono', monospace;
                    font-size: 14px;
                    font-weight: 500;
                    color: #e6edf3;
                }}

                .copy-btn {{
                    padding: 10px 20px;
                    background: #1f6feb;
                    border: none;
                    border-radius: 8px;
                    color: #fff;
                    font-size: 14px;
                    font-weight: 600;
                    cursor: pointer;
                    transition: all 0.2s ease;
                    margin-top: 20px;
                    width: 100%;
                }}

                .copy-btn:hover {{
                    background: #1158c7;
                    transform: scale(1.02);
                }}

                .copy-btn:active {{
                    transform: scale(0.98);
                }}

                @keyframes checkmark {{
                    0% {{
                        transform: scale(0);
                        opacity: 0;
                    }}
                    50% {{
                        transform: scale(1.2);
                        opacity: 1;
                    }}
                    100% {{
                        transform: scale(1);
                        opacity: 1;
                    }}
                }}

                .copy-btn.copied {{
                    background: #3fb950;
                }}

                .copy-btn.copied::before {{
                    content: "✓ ";
                    animation: checkmark 0.3s ease;
                }}

                .stats-section {{
                    margin-top: 20px;
                    padding-top: 20px;
                    border-top: 1px solid #30363d;
                }}

                .stats-grid {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 10px;
                }}

                .stat-item {{
                    text-align: center;
                    padding: 10px;
                    background: #0d1117;
                    border-radius: 8px;
                }}

                .stat-value {{
                    font-size: 20px;
                    font-weight: 700;
                    color: #1f6feb;
                }}

                .stat-label {{
                    font-size: 11px;
                    color: #8b949e;
                    margin-top: 4px;
                }}

                .palette-stats {{
                    display: flex;
                    gap: 20px;
                    padding: 15px;
                    background: rgba(31, 111, 235, 0.05);
                    border: 1px solid rgba(31, 111, 235, 0.2);
                    border-radius: 10px;
                    margin-top: 15px;
                    font-size: 13px;
                    color: #8b949e;
                }}

                .palette-stats strong {{
                    color: #e6edf3;
                }}
            </style>

            <div class="color-palette-container">
                <div class="color-swatches-grid">
                    {swatches_html}
                </div>

                <div class="palette-stats">
                    <div>✓ <strong>{len(colors)}</strong> strategische Farben (von {len(raw_colors)} extrahiert)</div>
                    <div>Sättigung Ø: <strong>{avg_sat:.0%}</strong></div>
                    <div>Helligkeit Ø: <strong>{avg_val:.0%}</strong></div>
                </div>
            </div>

            <!-- Color Details Modal -->
            <div class="color-details-modal" id="colorModal_{brand_id}">
                <div class="modal-content">
                    <div class="modal-close" onclick="closeColorModal_{brand_id}()">×</div>
                    <div class="modal-color-preview" id="modalColorPreview_{brand_id}"></div>

                    <div class="modal-color-values">
                        <div class="color-value-row" onclick="copyValue_{brand_id}('hex')">
                            <span class="color-value-label">HEX</span>
                            <span class="color-value-code" id="modalHex_{brand_id}"></span>
                        </div>
                        <div class="color-value-row" onclick="copyValue_{brand_id}('rgb')">
                            <span class="color-value-label">RGB</span>
                            <span class="color-value-code" id="modalRgb_{brand_id}"></span>
                        </div>
                        <div class="color-value-row" onclick="copyValue_{brand_id}('hsl')">
                            <span class="color-value-label">HSL</span>
                            <span class="color-value-code" id="modalHsl_{brand_id}"></span>
                        </div>
                    </div>

                    <div class="stats-section">
                        <div class="stats-grid">
                            <div class="stat-item">
                                <div class="stat-value" id="modalWeight_{brand_id}">-</div>
                                <div class="stat-label">Weight</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value" id="modalSat_{brand_id}">-</div>
                                <div class="stat-label">Saturation</div>
                            </div>
                        </div>
                    </div>

                    <button class="copy-btn" id="copyBtn_{brand_id}" onclick="copyHexValue_{brand_id}()">
                        Copy HEX Code
                    </button>
                </div>
            </div>

            <script>
                let currentColorHex_{brand_id} = '';

                function showColorDetails_{brand_id}(hex, h, s, v, r, g, b, weight) {{
                    currentColorHex_{brand_id} = hex;

                    // Update modal content
                    document.getElementById('modalColorPreview_{brand_id}').style.backgroundColor = hex;
                    document.getElementById('modalHex_{brand_id}').textContent = hex.toUpperCase();
                    document.getElementById('modalRgb_{brand_id}').textContent = `rgb(${{r}}, ${{g}}, ${{b}})`;

                    // Convert to HSL for display
                    const hsl_h = Math.round(h * 360);
                    const hsl_s = Math.round(s * 100);
                    const hsl_l = Math.round(v * 100);
                    document.getElementById('modalHsl_{brand_id}').textContent = `hsl(${{hsl_h}}, ${{hsl_s}}%, ${{hsl_l}}%)`;

                    document.getElementById('modalWeight_{brand_id}').textContent = weight;
                    document.getElementById('modalSat_{brand_id}').textContent = Math.round(s * 100) + '%';

                    // Show modal
                    document.getElementById('colorModal_{brand_id}').classList.add('show');
                }}

                function closeColorModal_{brand_id}() {{
                    document.getElementById('colorModal_{brand_id}').classList.remove('show');
                    document.getElementById('copyBtn_{brand_id}').classList.remove('copied');
                    document.getElementById('copyBtn_{brand_id}').textContent = 'Copy HEX Code';
                }}

                function copyHexValue_{brand_id}() {{
                    navigator.clipboard.writeText(currentColorHex_{brand_id}).then(() => {{
                        const btn = document.getElementById('copyBtn_{brand_id}');
                        btn.classList.add('copied');
                        btn.textContent = 'Copied!';
                        setTimeout(() => {{
                            btn.classList.remove('copied');
                            btn.textContent = 'Copy HEX Code';
                        }}, 2000);
                    }});
                }}

                function copyValue_{brand_id}(type) {{
                    let value = '';
                    if (type === 'hex') {{
                        value = document.getElementById('modalHex_{brand_id}').textContent;
                    }} else if (type === 'rgb') {{
                        value = document.getElementById('modalRgb_{brand_id}').textContent;
                    }} else if (type === 'hsl') {{
                        value = document.getElementById('modalHsl_{brand_id}').textContent;
                    }}

                    navigator.clipboard.writeText(value).then(() => {{
                        // Visual feedback
                        const rows = document.querySelectorAll('.color-value-row');
                        rows.forEach(row => {{
                            row.style.borderColor = '#30363d';
                            row.style.background = '#0d1117';
                        }});
                        event.currentTarget.style.borderColor = '#3fb950';
                        event.currentTarget.style.background = 'rgba(63, 185, 80, 0.1)';

                        setTimeout(() => {{
                            event.currentTarget.style.borderColor = '#30363d';
                            event.currentTarget.style.background = '#0d1117';
                        }}, 1000);
                    }});
                }}

                // Close modal on outside click
                document.getElementById('colorModal_{brand_id}').addEventListener('click', function(e) {{
                    if (e.target === this) {{
                        closeColorModal_{brand_id}();
                    }}
                }});
            </script>
            """

            # Use components.html for complex HTML with JavaScript
            import streamlit.components.v1 as components
            components.html(palette_html, height=600, scrolling=True)

            # RAW DATA (Collapsible)
            with st.expander("🔍 Rohdaten anzeigen"):
                st.caption(f"Alle {len(raw_colors)} extrahierten Farben (vor Filterung)")
                raw_cols = st.columns(15)
                for i, hex_code in enumerate(raw_colors[:30]):
                    raw_cols[i%15].markdown(
                        f"<div style='background:{hex_code};width:30px;height:30px;"
                        f"border-radius:4px;border:1px solid #ddd;'></div>",
                        unsafe_allow_html=True
                    )
                if len(raw_colors) > 30:
                    st.caption(f"... und {len(raw_colors) - 30} weitere")

            st.divider()

# --- THEME (delegiert zu design_config.py) ---
def apply_theme(dark_mode: bool):
    """Wendet Custom CSS für Dark/Light Mode an."""
    css = get_theme_css(dark_mode)
    st.markdown(css, unsafe_allow_html=True)

def load_animation_assets():
    """Lädt nur essentielle, performante CSS-Animationen (kein JavaScript)."""
    # Skip if already loaded
    if st.session_state.get("animations_loaded", False):
        return

    # Load simplified CSS - only essential animations
    simple_css_path = Path(__file__).parent / "assets" / "animations" / "simple_animations.css"
    if simple_css_path.exists():
        try:
            with open(simple_css_path, 'r', encoding='utf-8') as f:
                css_content = f.read()
                st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        except Exception:
            # Fail silently - animations are non-critical
            pass

    # Mark as loaded to prevent re-loading
    st.session_state.animations_loaded = True

# --- UI Helper Functions ---
def display_competitor_segment(title, competitors, color, segment_id):
    """Zeigt Wettbewerber ohne aufwendige Animationen (Performance-optimiert)."""
    # Show empty state if no competitors
    if not competitors:
        st.markdown(f"### {title}")
        st.markdown(f"""
        <div class="empty-state" style="padding: 20px; text-align: center; color: #8B949E;
                    background: rgba(31, 111, 235, 0.03); border-radius: 8px; margin: 10px 0;">
            {get_info_icon(32)}
            <p class="empty-state-text" style="margin: 8px 0 0 0; font-size: 14px;">
                Keine Wettbewerber in diesem Segment gefunden
            </p>
        </div>
        """, unsafe_allow_html=True)
        return

    st.markdown(f"### {title}")

    for idx, comp in enumerate(competitors):
        # Einfaches Container-Div ohne Animationen
        st.markdown('<div class="fade-in">', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([0.5, 3, 1])

        with col1:
            # Checkbox mit callback für State-Management
            # FIX: Include segment_id to prevent duplicate keys
            safe_name = comp['name'].replace(' ', '_').replace("'", '')
            checkbox_key = f"checkbox_{segment_id}_{safe_name}"
            is_selected = comp['name'] in st.session_state.selected_competitors

            def toggle_selection(name=comp['name']):
                if name in st.session_state.selected_competitors:
                    st.session_state.selected_competitors.remove(name)
                else:
                    st.session_state.selected_competitors.append(name)

            st.checkbox(
                "",
                key=checkbox_key,
                value=is_selected,
                label_visibility="collapsed",
                on_change=toggle_selection,
                args=(comp['name'],)
            )

        with col2:
            st.markdown(f"**{comp['name']}**")
            # URL-Validierungs-Status anzeigen
            url_valid = comp.get('url_valid', True)  # Default True für Backward-Kompatibilität
            url_icon = "✅" if url_valid else "⚠️"
            url_text = comp.get('url', 'N/A')
            st.caption(f"{url_icon} {url_text}")
            st.caption(f"💡 {comp.get('reasoning', 'Keine Begründung')}")

        with col3:
            # Subtile Hover-Effekt
            st.markdown(
                f"<div class='hover-scale transition-fast' style='background:{color};color:white;padding:6px 12px;"
                f"border-radius:8px;text-align:center;font-weight:600;font-size:14px;'>"
                f"{comp.get('fit_score', 0)}%</div>",
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

# --- UI ---
def run_ui():
    # Get favicon path relative to this script
    favicon_path = Path(__file__).parent / APP_CONFIG["favicon"]

    st.set_page_config(
        page_title=APP_CONFIG["title"],
        page_icon=str(favicon_path) if favicon_path.exists() else "🎯",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize session state
    if "briefing_text" not in st.session_state:
        st.session_state.briefing_text = ""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    if "competitor_suggestions" not in st.session_state:
        st.session_state.competitor_suggestions = []
    if "selected_competitors" not in st.session_state:
        st.session_state.selected_competitors = []
    if "analysis_phase" not in st.session_state:
        st.session_state.analysis_phase = "input"  # "input" | "selection" | "scraping" | "results"

    # Apply theme
    apply_theme(st.session_state.dark_mode)

    # === PHASE 4+5: LOAD ANIMATION ASSETS ===
    load_animation_assets()

    # Header mit Logo
    col1, col2 = st.columns([1, 20])
    with col1:
        st.markdown(get_logo_html(40, primary_color="#1f6feb"), unsafe_allow_html=True)
    with col2:
        st.title(APP_CONFIG["title"])
        st.caption(APP_CONFIG["subtitle"])

    with st.sidebar:
        # Dark Mode Toggle
        col1, col2 = st.columns([3, 1])
        with col1:
            st.header("Setup")
        with col2:
            if st.button("🌙" if not st.session_state.dark_mode else "☀️",
                         help="Theme umschalten"):
                st.session_state.dark_mode = not st.session_state.dark_mode
                st.rerun()

        # Use-Case Quick Start (3 Haupt-Szenarien als direkte Buttons)
        st.divider()
        st.caption("🎯 Quick Start – Use-Case wählen")

        # 3 Haupt-Use-Cases als Buttons
        QUICK_USE_CASES = [
            ("🚀 Tech Startup (SaaS)", DEMO_SCENARIOS["🚀 Tech Startup (SaaS)"]),
            ("🛒 E-Commerce (Fashion)", DEMO_SCENARIOS["🛒 E-Commerce (Fashion)"]),
            ("💼 B2B Software (Enterprise)", DEMO_SCENARIOS["💼 B2B Software (Enterprise)"]),
        ]

        for uc_label, uc_data in QUICK_USE_CASES:
            if st.button(uc_label, use_container_width=True, key=f"uc_{uc_label}"):
                st.session_state.briefing_text = uc_data["briefing"]
                st.session_state.briefing_input = uc_data["briefing"]  # Sync Widget-Key
                st.session_state.demo_project = uc_data["project_name"]
                st.session_state.demo_url = uc_data["ref_url"]
                ToastNotification.success(f"Use-Case '{uc_label}' geladen", title="Quick Start", duration=3000)
                st.rerun()

        # Weitere Szenarien aufklappbar
        with st.expander("Weitere Szenarien"):
            remaining = {k: v for k, v in DEMO_SCENARIOS.items() if k not in [uc[0] for uc in QUICK_USE_CASES]}
            for label, demo_data in remaining.items():
                if st.button(label, use_container_width=True, key=f"demo_{label}"):
                    st.session_state.briefing_text = demo_data["briefing"]
                    st.session_state.briefing_input = demo_data["briefing"]  # Sync Widget-Key
                    st.session_state.demo_project = demo_data["project_name"]
                    st.session_state.demo_url = demo_data["ref_url"]
                    ToastNotification.success(f"Use-Case '{label}' geladen", title="Quick Start", duration=3000)
                    st.rerun()

        st.divider()

        # Use demo values if loaded, otherwise default
        default_project = st.session_state.get("demo_project", "New Pitch")
        default_url = st.session_state.get("demo_url", "")

        project = st.text_input("Projekt", default_project)
        ref_url = st.text_input("Referenz-URL", placeholder="URL eingeben", value=default_url)

        # API Key (optional - falls User eigenen Key nutzen will)
        api_key_input = st.text_input(
            "Anthropic API Key (optional)",
            type="password",
            placeholder="Interner Key wird verwendet",
            help="Leer lassen für internen Key"
        )
        api_key = api_key_input if api_key_input else APP_CONFIG["default_api_key"]

        # Static fallback models
        fallback_models = [
            "claude-sonnet-4-5-20250929",      # ⚡ Default: Best balance
            "claude-opus-4-5-20251101",        # 🎯 Premium
            "claude-haiku-4-5-20251001",       # 💨 Fast
            "claude-opus-4-1-20250805",
            "claude-sonnet-4-20250514",
            "claude-3-7-sonnet-20250219",
            "claude-3-5-haiku-20241022",
            "claude-3-haiku-20240307"
        ]

        # Try to fetch models dynamically
        available_models = fallback_models
        col1, col2 = st.columns([3, 1])
        with col2:
            if st.button("🔄", help="Modelle von API laden"):
                with pulse_loader("Loading available models..."):
                    fetched = BrandScouter.get_available_claude_models(api_key)
                    if fetched:
                        available_models = [m["id"] for m in fetched]
                        st.success(f"✓ {len(fetched)}")
                    else:
                        st.warning("Fallback")

        model = st.selectbox(
            "Claude Modell",
            available_models,
            index=0,  # Default = Sonnet 4.5
            help="⚡ Sonnet 4.5: Beste Balance | 🎯 Opus: Höchste Qualität | 💨 Haiku: Schnell & effizient"
        )

        st.divider()
        st.caption("📄 Briefing hochladen")
        uploaded_file = st.file_uploader(
            "Kundenbriefing (PDF/DOCX)",
            type=["pdf", "docx"],
            help="Lade ein Dokument hoch, aus dem das Briefing extrahiert wird"
        )

        if uploaded_file:
            with pulse_loader("Extracting briefing from document..."):
                extracted_text = BrandScouter.process_uploaded_briefing(uploaded_file)

                if not extracted_text.startswith("["):  # Kein Fehler
                    st.session_state.briefing_text = extracted_text
                    st.session_state.briefing_input = extracted_text  # Sync Widget-Key
                    st.success(f"✓ {len(extracted_text)} Zeichen extrahiert")
                    st.rerun()
                else:
                    st.error(extracted_text)

        briefing = st.text_area(
            "Briefing",
            value=st.session_state.briefing_text,
            height=150,
            placeholder="Beschreiben Sie Ihr Projekt und die Zielmarke...",
            key="briefing_input",
            on_change=lambda: st.session_state.update(briefing_text=st.session_state.briefing_input)
        )
        # Sync: text_area return-Wert immer in briefing_text schreiben
        st.session_state.briefing_text = briefing

        # Phase-abhängiger Button
        if st.session_state.analysis_phase == "input":
            if st.button("🔍 Wettbewerber analysieren", type="primary", use_container_width=True):
                # Speichere Button-Klick in session_state
                st.session_state.start_analysis = True
                st.rerun()
        else:
            # Reset Button
            if st.button("🔄 Neue Analyse", use_container_width=True):
                st.session_state.analysis_phase = "input"
                st.session_state.competitor_suggestions = []
                st.session_state.selected_competitors = []
                st.session_state.scouter = None
                st.rerun()

            # Export-Buttons (nur bei abgeschlossener Analyse)
            if st.session_state.analysis_phase == "results" and st.session_state.scouter:
                st.divider()
                st.caption("📤 Export")

                # Brand Report Download
                report_html = st.session_state.get("brand_report_html", "")
                if report_html:
                    st.download_button(
                        label="📊 Download Brand Report",
                        data=report_html,
                        file_name=f"{st.session_state.scouter.project_name.replace(' ', '_')}_brand_report.html",
                        mime="text/html",
                        use_container_width=True,
                        key="download_brand_report_sidebar"
                    )

                # PowerPoint Export (#1015)
                if st.button("📊 PowerPoint Export", use_container_width=True):
                    with progress_indicator(
                        message="Creating PowerPoint presentation",
                        submessage="Generating slides and visualizations...",
                        estimated_duration=10
                    ):
                        try:
                            from export_ppt import export_to_ppt
                            project_folder = st.session_state.scouter.project_path
                            pptx_path = export_to_ppt(project_folder, project)

                            # Download-Button
                            with open(pptx_path, "rb") as f:
                                st.download_button(
                                    label="⬇️ Download .pptx",
                                    data=f,
                                    file_name=pptx_path.name,
                                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                    use_container_width=True
                                )
                            st.success(f"✓ Präsentation erstellt!")
                        except Exception as e:
                            st.error(f"Export-Fehler: {e}")

                # Miro Export (#1010)
                with st.expander("🎨 Miro Board Export", expanded=False):
                    miro_token = st.text_input(
                        "Miro API Token",
                        type="password",
                        placeholder="Personal Access Token",
                        help="Erstelle Token unter: https://miro.com/app/settings/user-profile/apps"
                    )

                    if st.button("📤 Miro Board erstellen", use_container_width=True, disabled=not miro_token):
                        with progress_indicator(
                            message="Creating Miro board",
                            submessage="Uploading visualizations and brand data...",
                            estimated_duration=12
                        ):
                            try:
                                from export_miro import export_to_miro
                                project_folder = st.session_state.scouter.project_path
                                board_url = export_to_miro(project_folder, miro_token, project)

                                st.success(f"✓ Board erstellt!")
                                st.markdown(f"🔗 [Board öffnen]({board_url})")
                            except Exception as e:
                                st.error(f"Miro Export-Fehler: {e}")

                # Figma Export (#1011)
                with st.expander("🎨 Figma File Export", expanded=False):
                    st.caption("⚠️ Figma API erlaubt kein direktes File-Creation. Export erstellt JSON für manuellen Import.")

                    figma_token = st.text_input(
                        "Figma Access Token (optional)",
                        type="password",
                        placeholder="Personal Access Token",
                        help="Token unter: https://www.figma.com/developers/api#access-tokens"
                    )

                    if st.button("📐 Figma Export erstellen", use_container_width=True):
                        with progress_indicator(
                            message="Creating Figma export",
                            submessage="Preparing design assets and color palettes...",
                            estimated_duration=8
                        ):
                            try:
                                from export_figma import export_to_figma
                                project_folder = st.session_state.scouter.project_path

                                # Token ist optional (für zukünftige API-Features)
                                result = export_to_figma(
                                    project_folder,
                                    figma_token or "placeholder",
                                    project
                                )

                                st.success(f"✓ Export erstellt: {result['competitors']} Competitors")

                                # Download JSON
                                with open(result["file_path"], "r", encoding="utf-8") as f:
                                    st.download_button(
                                        label="⬇️ Download Figma JSON",
                                        data=f.read(),
                                        file_name=Path(result["file_path"]).name,
                                        mime="application/json",
                                        use_container_width=True
                                    )

                                # Anweisungen
                                st.info(result["instructions"])

                            except Exception as e:
                                st.error(f"Figma Export-Fehler: {e}")

    # Phase 1: Wettbewerber-Vorschläge generieren
    if st.session_state.get("start_analysis", False) and st.session_state.briefing_text:
        # Reset flag immediately to prevent re-triggering
        st.session_state.start_analysis = False

        with progress_indicator(
            message="Analyzing market environment",
            submessage="Claude is identifying competitors...",
            show_percentage=False,
            estimated_duration=15
        ):
            temp_scouter = BrandScouter(project, st.session_state.briefing_text, ref_url, model, api_key)
            suggestions = temp_scouter.suggest_competitors_with_fit_scores(max_competitors=30)

            if suggestions and suggestions.get("competitors"):
                st.session_state.competitor_suggestions = suggestions
                st.session_state.analysis_phase = "selection"
                st.rerun()
            else:
                st.error("⚠️ Konnte keine Wettbewerber identifizieren. Bitte prüfen Sie die URL und das Briefing.")

    # Phase 2: Wettbewerber-Auswahl anzeigen
    if st.session_state.analysis_phase == "selection":
        st.divider()
        st.header("📊 Wettbewerber-Vorschläge")
        st.caption(f"**Branche:** {st.session_state.competitor_suggestions.get('branche', 'Unbekannt')}")
        st.caption("Wählen Sie mindestens 3 Wettbewerber für die Detailanalyse aus")

        suggestions = st.session_state.competitor_suggestions.get("competitors", [])

        # Segmentierung nach Fit-Score
        green_competitors = [c for c in suggestions if c.get('fit_score', 0) >= 80]
        yellow_competitors = [c for c in suggestions if 65 <= c.get('fit_score', 0) < 80]
        gray_competitors = [c for c in suggestions if 50 <= c.get('fit_score', 0) < 65]

        # Display segments with unique IDs
        display_competitor_segment("🟢 Hoher Fit (80-100%)", green_competitors, "#28a745", "green")
        display_competitor_segment("🟡 Mittlerer Fit (65-79%)", yellow_competitors, "#ffc107", "yellow")
        display_competitor_segment("⚪ Nebenwettbewerb (50-64%)", gray_competitors, "#6c757d", "gray")

        # Action Buttons
        selected_count = len(st.session_state.selected_competitors)
        button_disabled = selected_count < 3

        col1, col2 = st.columns([3, 1])
        with col1:
            if selected_count >= 15:
                st.warning(f"⚠️ Sie haben {selected_count} Wettbewerber ausgewählt. Das Scraping kann 30+ Minuten dauern.")
            elif selected_count > 0:
                st.info(f"✓ {selected_count} Wettbewerber ausgewählt")

        with col2:
            if st.button(
                f"🚀 Recherche starten ({selected_count})",
                type="primary",
                disabled=button_disabled,
                use_container_width=True,
                help="Mindestens 3 Wettbewerber erforderlich"
            ):
                st.session_state.analysis_phase = "scraping"
                st.rerun()

    # Phase 3: Scraping und Analyse
    if st.session_state.analysis_phase == "scraping":
        selected_names = st.session_state.selected_competitors
        all_suggestions = st.session_state.competitor_suggestions.get("competitors", [])

        # Filtere nur ausgewählte Wettbewerber
        selected_competitors = [
            c for c in all_suggestions
            if c['name'] in selected_names
        ]

        if not selected_competitors:
            st.error("Keine Wettbewerber ausgewählt.")
            st.session_state.analysis_phase = "selection"
            st.rerun()

        # Initialisiere Scouter
        scouter = BrandScouter(project, st.session_state.briefing_text, ref_url, model, api_key)
        st.session_state.scouter = scouter

        # Setze Wettbewerber direkt (ohne erneute AI-Analyse)
        scouter.competitors = selected_competitors
        scouter.industry_info = {'branche': st.session_state.competitor_suggestions.get('branche', 'Unbekannt')}

        scouter.initialize_project()

        st.info(f"🔍 Analyzing {len(selected_competitors)} competitors...")

        # Enhancement #1022: Extrahiere Referenz-Marke Assets
        if ref_url:
            with pulse_loader("Extracting reference brand assets..."):
                scouter.extract_ref_brand_assets()

        # Performance Optimization: Concurrent scraping
        # Use concurrent scraping for faster processing (3x speed improvement)
        use_concurrent = len(selected_competitors) >= 3  # Only for 3+ competitors

        if use_concurrent:
            st.info(f"🚀 Concurrent scraping enabled - Processing up to 3 competitors in parallel")
            progress_container = st.empty()
            completed_count = [0]  # Mutable counter for callback

            def update_progress(current, total, comp_name):
                """Callback für Progress-Updates."""
                completed_count[0] = current
                progress_container.progress(
                    current / total,
                    text=f"Scraped {current}/{total}: {comp_name}"
                )

            # Run concurrent scraping
            scouter.extract_design_assets_concurrent(
                selected_competitors,
                max_workers=3,
                progress_callback=update_progress
            )
            progress_container.success(f"✅ Scraped all {len(selected_competitors)} competitors")

            # AI briefing phase (still sequential due to API rate limits)
            st.info("📝 Generating strategic briefings...")
            briefing_progress = st.progress(0, text="Starting analysis...")
            for idx, comp in enumerate(selected_competitors, 1):
                briefing_progress.progress(
                    idx / len(selected_competitors),
                    text=f"Analyzing {comp['name']} ({idx}/{len(selected_competitors)})"
                )
                scouter.create_strategic_briefing(comp['name'])
            briefing_progress.success("✅ All briefings generated")
        else:
            # Fallback: Sequential processing for < 3 competitors
            for idx, comp in enumerate(selected_competitors, 1):
                # Scraping phase
                with radar_scanner(
                    message=f"Scouting {comp['name']}",
                    submessage="Extracting colors, fonts, and images...",
                    current=idx,
                    total=len(selected_competitors)
                ):
                    scouter.extract_design_assets(comp)

                # AI briefing phase
                with progress_indicator(
                    message=f"Analyzing {comp['name']}",
                    submessage="Claude is generating strategic insights...",
                    show_percentage=False,
                    estimated_duration=12
                ):
                    scouter.create_strategic_briefing(comp['name'])

        # Finalize
        with pulse_loader("Compiling final report..."):
            scouter.create_audit_report()

        with pulse_loader("Generating brand report..."):
            st.session_state.brand_report_html = scouter.generate_brand_report_html()

        st.session_state.analysis_phase = "results"
        st.success("🎉 Wettbewerbsanalyse abgeschlossen!")
        st.rerun()

    # Ergebnisse anzeigen (nur in Phase "results")
    if "scouter" not in st.session_state: st.session_state.scouter = None

    if st.session_state.analysis_phase == "results" and st.session_state.scouter and st.session_state.scouter.competitors:
        st.divider()

        # Tab-Liste aufbauen: Brand Report zuerst, dann Referenz-Marke (falls vorhanden), dann Wettbewerber
        scouter = st.session_state.scouter
        tab_names = ["📊 Brand Report"]
        has_ref_tab = scouter.ref_brand_data is not None
        if has_ref_tab:
            ref_display_name = scouter.ref_brand_data.get('display_name', 'Eigene Marke')
            tab_names.append(f"⭐ {ref_display_name}")
        tab_names += [c['name'] for c in scouter.competitors]
        tab_names += ["🎨 Farbanalyse", "⚙️ System Audit"]

        tabs = st.tabs(tab_names)

        # 0. Brand Report Tab
        with tabs[0]:
            report_html = st.session_state.get("brand_report_html", "")
            if report_html:
                import streamlit.components.v1 as components
                components.html(report_html, height=2000, scrolling=True)
                st.download_button(
                    label="📥 Download Brand Report (HTML)",
                    data=report_html,
                    file_name=f"{scouter.project_name.replace(' ', '_')}_brand_report.html",
                    mime="text/html",
                    key="download_brand_report_tab"
                )
            else:
                st.info("Brand Report wird generiert...")

        # Offset für Wettbewerber-Tabs (Report-Tab + optional Ref-Tab)
        comp_tab_offset = (2 if has_ref_tab else 1)

        # 1. Referenz-Marke Tab (eigene URL)
        if has_ref_tab:
            ref_data = scouter.ref_brand_data
            with tabs[1]:
                # Header mit Referenz-Markierung
                st.markdown(
                    f"""<div style="background: linear-gradient(135deg, rgba(255,112,67,0.1) 0%, rgba(43,118,247,0.1) 100%);
                    border: 2px solid #FF7043; border-radius: 16px; padding: 16px 24px; margin-bottom: 16px;">
                    <span style="background:#FF7043;color:white;padding:4px 12px;border-radius:8px;font-weight:700;font-size:12px;">
                    ⭐ IHRE MARKE</span>
                    <span style="margin-left:12px;font-size:13px;color:#8b949e;">Referenz-URL: {scouter.ref_url}</span>
                    </div>""",
                    unsafe_allow_html=True
                )

                header_col1, header_col2, header_col3 = st.columns([1, 2, 1])
                with header_col1:
                    if ref_data.get("logo") and Path(ref_data["logo"]).exists():
                        try:
                            st.image(ref_data["logo"], width=200)
                        except Exception:
                            st.caption("⚠️ Logo-Anzeige fehlgeschlagen")
                    else:
                        st.caption("⚠️ Kein Logo verfügbar")

                with header_col2:
                    st.subheader(ref_data.get('display_name', 'Eigene Marke'))
                    if ref_data.get("summary"):
                        st.markdown(
                            f"<div style='color:#FF7043;font-style:italic;font-size:14px;margin:8px 0 12px 0;line-height:1.4;'>{ref_data['summary']}</div>",
                            unsafe_allow_html=True
                        )
                    st.markdown(f"🔗 [Website öffnen]({scouter.ref_url})")

                with header_col3:
                    ref_folder_name = ref_data.get('display_name', 'Eigene Marke').replace(" ", "_")
                    ref_folder_path = scouter.data_path / ref_folder_name
                    if ref_folder_path.exists():
                        st.markdown(f"📁 **Lokaler Ordner:**")
                        st.code(str(ref_folder_path.absolute()), language=None)

                st.divider()

                # Briefing anzeigen
                briefing_path_str = ref_data.get('briefing_path')
                if briefing_path_str and Path(briefing_path_str).exists():
                    with st.expander("📄 **Visuelles Marken-Exposé**", expanded=True):
                        st.markdown(Path(briefing_path_str).read_text(encoding="utf-8"))
                else:
                    st.info("Kein Exposé verfügbar")

                # Marken-Details
                with st.expander("🎨 **Marken-Details**", expanded=False):
                    detail_col1, detail_col2 = st.columns([1, 1])

                    with detail_col1:
                        st.markdown("### Farben")
                        if ref_data.get("colors"):
                            color_cols = st.columns(6)
                            for j, color in enumerate(ref_data["colors"][:18]):
                                with color_cols[j % 6]:
                                    st.markdown(
                                        f"<div style='background:{color};height:50px;width:50px;"
                                        f"border-radius:8px;margin-bottom:5px;border:2px solid #ddd;'></div>"
                                        f"<div style='font-size:10px;font-family:monospace;text-align:center;'>{color}</div>",
                                        unsafe_allow_html=True
                                    )
                        else:
                            st.caption("Keine Farben extrahiert")

                        st.markdown("### Schriften")
                        if ref_data.get("fonts"):
                            for font in ref_data.get("fonts", []):
                                st.caption(f"• {font}")
                        else:
                            st.caption("Keine Schriften extrahiert")

                    with detail_col2:
                        st.markdown("### Bildmaterial")
                        if ref_data.get("images"):
                            img_cols = st.columns(2)
                            for j, img_path in enumerate(ref_data["images"][:4]):
                                with img_cols[j % 2]:
                                    if Path(img_path).exists():
                                        st.image(img_path, use_container_width=True)
                        else:
                            st.caption("Keine Bilder extrahiert")

        # 1. Wettbewerber Tabs
        for i, comp in enumerate(scouter.competitors):
            name = comp['name']
            data = scouter.competitor_data.get(name, {})
            with tabs[i + comp_tab_offset]:
                if not data:
                    st.info("Warte auf Daten...")
                elif "error" in data:
                    st.error(data["error"])
                else:
                    # Header mit Logo und Links
                    header_col1, header_col2, header_col3 = st.columns([1, 2, 1])

                    with header_col1:
                        # Logo anzeigen
                        if data.get("logo") and Path(data["logo"]).exists():
                            try:
                                st.image(data["logo"], width=200)
                            except Exception as e:
                                st.caption(f"⚠️ Logo-Anzeige fehlgeschlagen")
                        else:
                            st.caption("⚠️ Kein Logo verfügbar")

                    with header_col2:
                        st.subheader(name)
                        # Enhancement #1005: Kurzbeschreibung anzeigen
                        if data.get("summary"):
                            st.markdown(
                                f"<div style='color:#666;font-style:italic;font-size:14px;margin:8px 0 12px 0;line-height:1.4;'>{data['summary']}</div>",
                                unsafe_allow_html=True
                            )
                        # Link zur Website
                        if data.get("url"):
                            st.markdown(f"🔗 [Website öffnen]({data['url']})")

                    with header_col3:
                        # Link zum lokalen Ordner
                        if data.get("folder"):
                            folder_path = Path(data["folder"]).absolute()
                            st.markdown(f"📁 **Lokaler Ordner:**")
                            st.code(str(folder_path), language=None)
                            if st.button("📂 Ordner öffnen", key=f"open_folder_{name}"):
                                import subprocess
                                subprocess.run(['explorer', str(folder_path)])

                    st.divider()

                    # Exposé (standardmäßig geöffnet)
                    briefing_path = scouter.data_path / name.replace(" ", "_") / "briefing.md"
                    if briefing_path.exists():
                        with st.expander("📄 **Visuelles Marken-Exposé**", expanded=True):
                            st.markdown(briefing_path.read_text(encoding="utf-8"))
                    else:
                        st.warning("Kein Exposé verfügbar")

                    # Marken-Details (aufklappbar, standardmäßig geschlossen)
                    with st.expander("🎨 **Marken-Details**", expanded=False):
                        detail_col1, detail_col2 = st.columns([1, 1])

                        with detail_col1:
                            st.markdown("### Farben")
                            if data.get("colors"):
                                # Zeige Farben als Grid
                                color_cols = st.columns(6)
                                for j, color in enumerate(data["colors"][:18]):
                                    with color_cols[j % 6]:
                                        st.markdown(
                                            f"<div style='background:{color};height:50px;width:50px;"
                                            f"border-radius:8px;margin-bottom:5px;border:2px solid #ddd;'></div>"
                                            f"<div style='font-size:10px;font-family:monospace;text-align:center;'>{color}</div>",
                                            unsafe_allow_html=True
                                        )
                            else:
                                st.caption("Keine Farben extrahiert")

                            st.markdown("### Schriften")
                            if data.get("fonts"):
                                for font in data.get("fonts", []):
                                    st.caption(f"• {font}")
                            else:
                                st.caption("Keine Schriften extrahiert")

                        with detail_col2:
                            st.markdown("### Bildmaterial")
                            if data.get("images"):
                                # Zeige erste 4 Bilder als Grid
                                img_cols = st.columns(2)
                                for j, img_path in enumerate(data["images"][:4]):
                                    with img_cols[j % 2]:
                                        if Path(img_path).exists():
                                            st.image(img_path, use_container_width=True)
                            else:
                                st.caption("Keine Bilder extrahiert")

                    # Enhancement #1013 & #1014: Icons und Videos
                    st.divider()

                    media_col1, media_col2 = st.columns([1, 1])

                    with media_col1:
                        st.markdown("### 🎨 Icons")
                        if data.get("icons"):
                            st.caption(f"{len(data['icons'])} Icons gefunden")
                            icon_cols = st.columns(4)
                            for j, icon_path in enumerate(data["icons"][:8]):
                                with icon_cols[j % 4]:
                                    if Path(icon_path).exists():
                                        try:
                                            st.image(icon_path, width=50)
                                        except:
                                            st.caption(f"Icon {j+1}")
                        else:
                            st.caption("Keine Icons extrahiert")

                    with media_col2:
                        st.markdown("### 🎬 Videos")
                        if data.get("videos"):
                            st.caption(f"{len(data['videos'])} Videos gefunden")
                            for video in data["videos"][:3]:
                                with st.expander(f"Video {video.get('index', 0) + 1} ({video.get('type', 'unknown')})"):
                                    if video.get('thumbnail'):
                                        st.image(video['thumbnail'], width=200)
                                    elif video.get('thumbnail_url'):
                                        st.image(video['thumbnail_url'], width=200)

                                    if video.get('url'):
                                        st.markdown(f"[Video öffnen]({video['url']})")

                                    if video.get('video_id'):
                                        st.caption(f"ID: {video['video_id']}")
                        else:
                            st.caption("Keine Videos gefunden")

        # 2. Farbanalyse Tab
        with tabs[-2]:
            scouter.generate_palette_view()

        # 3. System Audit Tab
        with tabs[-1]:
            path = scouter.base_path / "system_audit.md"
            if path.exists(): st.markdown(path.read_text(encoding="utf-8"))

if __name__ == "__main__":
    try:
        import streamlit.runtime.scriptrunner as sr
        run_ui()
    except ImportError:
        print("Run with: python -m streamlit run brand_scouter.py")