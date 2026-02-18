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
    from core.design_config import APP_CONFIG, get_theme_css, get_logo_html
except ImportError:
    try:
        from design_config import APP_CONFIG, get_theme_css, get_logo_html
    except ImportError:
        print("[!] design_config.py nicht gefunden. Bitte Datei im gleichen Ordner ablegen.")

class BrandScouter:
    """
    Logik-Kern für die automatisierte Markenrecherche.
    Nutzt ausschließlich Anthropic Claude (Cloud via REST API).
    """

    def __init__(self, project_name: str, client_briefing: str = "", ref_url: str = "", model: str = None, api_key: str = None, on_progress=None):
        self.project_name = project_name
        self.client_briefing = client_briefing
        self.ref_url = ref_url
        self.model = model or APP_CONFIG["default_model"]
        self.api_key = api_key or APP_CONFIG["default_api_key"]
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        self.on_progress = on_progress or (lambda msg: print(msg))

        # Pfad-Management
        self.base_path = Path(f"./projects/{self.project_name.replace(' ', '_')}_{self.timestamp}")
        self.data_path = self.base_path / "data"

        self.industry_info = {}
        self.competitors = []
        self.competitor_data = {}
        self.audit_log = []

        # Tracking für Audit-Metriken
        self.timing = {}
        self.start_time = time.time()
        self.api_call_count = 0 

    def log(self, message, level="INFO"):
        """Zentrales Logging."""
        now = datetime.now().strftime("%H:%M:%S")
        prefix = "[*]" if level == "INFO" else "[+]" if level == "SUCCESS" else "[!]"
        log_entry = f"[{now}] {prefix} {message}"
        try:
            print(log_entry)
        except UnicodeEncodeError:
            # Windows encoding fallback
            print(log_entry.encode('ascii', errors='ignore').decode('ascii'))
        self.audit_log.append({"timestamp": now, "level": level, "message": message})
        # Send progress update to callback
        self.on_progress({"level": level, "message": message, "timestamp": now})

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
        """Identifiziert Branche und Wettbewerber."""
        # MANDATORY: Analyze reference URL first to get context
        self.log("=" * 60, "INFO")
        self.log("SCHRITT 1: Analysiere Reference URL für Kontext", "INFO")
        self.log("=" * 60, "INFO")

        ref_context = ""
        if self.ref_url:
            ref_context = self._get_url_context(self.ref_url)
            if ref_context:
                self.log(f"URL-Kontext extrahiert: {len(ref_context)} Zeichen", "SUCCESS")
            else:
                self.log("WARNUNG: Kein Kontext von URL extrahiert!", "ERROR")
        else:
            self.log("WARNUNG: Keine Reference URL angegeben!", "ERROR")

        self.log("=" * 60, "INFO")
        self.log("SCHRITT 2: Marktanalyse mit Claude AI", "INFO")
        self.log("=" * 60, "INFO")
        self.log(f"Modell: {self.model}")

        system_prompt = """Du bist ein Senior Markenstratege mit 15 Jahren Erfahrung.

AUFGABE: Identifiziere die exakte Branche und 5 direkte Wettbewerber.

WICHTIG: Die Referenz-Website ist das HAUPTKRITERIUM. Analysiere zuerst ihren Inhalt,
um die Branche zu verstehen. Das Briefing gibt zusätzlichen Kontext.

ANFORDERUNGEN:
- Wettbewerber müssen in derselben Kategorie operieren (nicht nur thematisch verwandt)
- Die Branche MUSS auf der Referenz-Website basieren, NICHT auf dem Briefing
- URLs müssen valide sein (https://...)
- Bevorzuge etablierte Marken mit professioneller Web-Präsenz

OUTPUT: JSON-Format: {'branche': '...', 'competitors': [{'name': '...', 'url': '...'}]}"""

        user_prompt = f"""REFERENZ-WEBSITE (HAUPTQUELLE):
URL: {self.ref_url}
Inhalt: {ref_context[:2000] if ref_context else '[KEINE DATEN - URL konnte nicht geladen werden]'}

BRIEFING (ZUSATZKONTEXT):
{self.client_briefing}

Analysiere die Referenz-Website und identifiziere die Branche und 5 direkte Wettbewerber."""
        
        data = self.ask_ai(system_prompt, user_prompt, json_mode=True)
        
        if "error" in data:
            self.log(f"Fehler bei Marktanalyse: {data['error']}", "ERROR")
            return data

        self.industry_info = data
        self.competitors = data.get("competitors", [])
        self.log(f"Branche: {data.get('branche')}", "SUCCESS")
        
        for comp in self.competitors:
            brand_folder = self.data_path / comp['name'].replace(" ", "_")
            (brand_folder / "assets").mkdir(parents=True, exist_ok=True)
            (brand_folder / "images").mkdir(parents=True, exist_ok=True)
            
        return data

    def extract_design_assets(self, brand_obj):
        """Scraping mit Playwright (Stealth & Auto-Scroll)."""
        name = brand_obj['name']
        url = brand_obj['url']
        brand_folder = self.data_path / name.replace(" ", "_")
        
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
                                    # Store relative path from projects/ for static file serving
                                    relative_path = path.relative_to(Path("./projects"))
                                    images.append(str(relative_path).replace("\\", "/"))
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
                    "description": design_data.get('description', "")
                }
                
                context.close()
                browser.close()
                self.log(f"Scraping erfolgreich: {len(images)} Bilder.", "SUCCESS")
                
        except Exception as e:
            self.log(f"Fehler bei {name}: {e}", "ERROR")
            self.competitor_data[name] = {"error": str(e)}

    def create_strategic_briefing(self, brand_name: str):
        """Strategisches Dossier erstellen."""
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
        with open(path, "w", encoding="utf-8") as f: f.write(content)
        self.log(f"Briefing erstellt: {path}", "SUCCESS")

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
                    'briefing': False,
                    'status': '❌'
                })
            else:
                colors = len(data.get('colors', []))
                fonts = len(data.get('fonts', []))
                images = len(data.get('images', []))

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
                    'briefing': True,
                    'status': status
                })

        # Durchschnittswerte (nur erfolgreiche)
        successful_data = [d for d in quality_data if d['status'] in ['✓', '⚠️']]
        avg_colors = sum(d['colors'] for d in successful_data) / len(successful_data) if successful_data else 0
        avg_fonts = sum(d['fonts'] for d in successful_data) / len(successful_data) if successful_data else 0
        avg_images = sum(d['images'] for d in successful_data) / len(successful_data) if successful_data else 0

        return {
            'total_brands': total_brands,
            'successful_scrapes': successful_scrapes,
            'success_rate': successful_scrapes / total_brands if total_brands else 0,
            'avg_colors': avg_colors,
            'avg_fonts': avg_fonts,
            'avg_images': avg_images,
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
        """Erzeugt eine MINIMALISTISCHE Visualisierung (Clean Design)."""
        
        dots_html = ""
        
        for name, data in self.competitor_data.items():
            if "error" in data or not data.get("colors"): continue
            
            best_color = self._get_dominant_brand_color(data["colors"])
            if best_color and best_color[0] > 0:
                score, hex_code, h, s, v = best_color
                
                # Berechnung Position (Polar)
                radius_percent = 15 + (s * 30) # 15% - 45% Radius
                angle_rad = h * 2 * math.pi
                
                left_pos = 50 + (radius_percent * math.sin(angle_rad))
                top_pos = 50 - (radius_percent * math.cos(angle_rad))
                
                text_color = "#000" if v > 0.5 else "#666"
                
                dots_html += f"""
                <div class="brand-dot" style="top: {top_pos}%; left: {left_pos}%; background-color: {hex_code};">
                    <div class="tooltip">
                        <span style="font-weight:600">{name}</span><br>
                        <span style="font-family:monospace; font-size:9px">{hex_code}</span>
                    </div>
                </div>
                """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            @import url('[https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap](https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap)');
            
            body {{ 
                margin: 0; padding: 0; 
                background-color: #fafafa; 
                font-family: 'Inter', sans-serif; 
                overflow: hidden; 
            }}
            
            .canvas {{
                width: 100%;
                height: 500px;
                position: relative;
                display: flex;
                justify-content: center;
                align-items: center;
            }}
            
            /* Minimalist Axis & Rings */
            .axis-v, .axis-h {{
                position: absolute;
                background-color: #e0e0e0;
                z-index: 0;
            }}
            .axis-v {{ width: 1px; height: 80%; top: 10%; left: 50%; }}
            .axis-h {{ width: 80%; height: 1px; top: 50%; left: 10%; }}

            .ring-outer {{
                position: absolute;
                width: 70%;
                padding-bottom: 70%; /* Aspect Ratio Hack */
                border-radius: 50%;
                border: 1px dashed #e0e0e0;
                z-index: 0;
            }}

            /* Data Points */
            .brand-dot {{
                position: absolute;
                width: 16px;
                height: 16px;
                border-radius: 50%;
                transform: translate(-50%, -50%);
                cursor: pointer;
                border: 2px solid #fff;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
                z-index: 10;
            }}
            
            .brand-dot:hover {{
                transform: translate(-50%, -50%) scale(1.5);
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                z-index: 20;
            }}
            
            /* Tooltip (Clean) */
            .tooltip {{
                visibility: hidden;
                background-color: #fff;
                color: #333;
                text-align: center;
                padding: 6px 10px;
                position: absolute;
                bottom: 24px;
                left: 50%;
                transform: translateX(-50%);
                font-size: 11px;
                white-space: nowrap;
                border: 1px solid #eee;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
                border-radius: 4px;
                opacity: 0;
                transition: opacity 0.2s;
                pointer-events: none;
            }}
            
            .brand-dot:hover .tooltip {{
                visibility: visible;
                opacity: 1;
            }}
            
            .label-legend {{
                position: absolute;
                bottom: 20px;
                right: 20px;
                font-size: 10px;
                color: #999;
                text-align: right;
            }}
        </style>
        </head>
        <body>
            <div class="canvas">
                <div class="axis-v"></div>
                <div class="axis-h"></div>
                <div class="ring-outer"></div>
                {dots_html}
                <div class="label-legend">
                    Radius = Saturation<br>Angle = Hue
                </div>
            </div>
        </body>
        </html>
        """
        return html_content

    def generate_palette_view(self):
        """Zeigt gefilterte Brand Colors + Rohdaten als Vergleich."""
        st.subheader("🎨 Brand Color Analysis")
        st.caption("Intelligente Filterung: Gewichtung → Clustering → Finale Selektion")

        for name, data in self.competitor_data.items():
            if "error" in data:
                st.warning(f"**{name}** - Keine Daten verfügbar")
                continue

            colors = data.get('colors', [])
            raw_colors = data.get('raw_colors', [])
            color_weights = data.get('color_weights', {})

            if not colors:
                continue

            st.markdown(f"### {name}")

            # FILTERED BRAND COLORS (Primary Display)
            st.markdown("**🎯 Brand Colors** (gefiltert)")
            cols = st.columns(min(len(colors), 8))
            for i, hex_code in enumerate(colors):
                weight = color_weights.get(hex_code, 0)
                cols[i].markdown(
                    f"<div style='background:{hex_code};width:50px;height:50px;"
                    f"border-radius:8px;border:2px solid #ddd;'></div>"
                    f"<div style='font-size:10px;font-family:monospace;margin-top:4px;'>{hex_code}</div>"
                    f"<div style='font-size:9px;color:#999;'>Gewicht: {weight}</div>",
                    unsafe_allow_html=True
                )

            # Metadaten
            hsv_values = [self._hex_to_hsv(c) for c in colors]
            avg_sat = sum(h[1] for h in hsv_values) / len(hsv_values)
            avg_val = sum(h[2] for h in hsv_values) / len(hsv_values)

            st.caption(
                f"✓ {len(colors)} strategische Farben (von {len(raw_colors)} extrahiert) | "
                f"Sättigung Ø: {avg_sat:.0%} | Helligkeit Ø: {avg_val:.0%}"
            )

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

    def get_results(self) -> dict:
        """Return all data as dict for API responses"""
        return {
            "industry": self.industry_info,
            "competitors": [
                {
                    "name": comp["name"],
                    "url": comp["url"],
                    "colors": self.competitor_data.get(comp["name"], {}).get("colors", []),
                    "fonts": self.competitor_data.get(comp["name"], {}).get("fonts", []),
                    "images": self.competitor_data.get(comp["name"], {}).get("images", []),
                    "briefing_path": str(self.data_path / comp["name"] / "briefing.md")
                }
                for comp in self.competitors
            ],
            "base_path": str(self.base_path),
            "audit_path": str(self.base_path / "system_audit.md")
        }

# --- THEME (delegiert zu design_config.py) ---
def apply_theme(dark_mode: bool):
    """Wendet Custom CSS für Dark/Light Mode an."""
    css = get_theme_css(dark_mode)
    st.markdown(css, unsafe_allow_html=True)

# --- UI ---
def run_ui():
    st.set_page_config(
        page_title=APP_CONFIG["title"],
        page_icon=APP_CONFIG["icon"],
        layout="wide"
    )

    # Initialize session state
    if "briefing_text" not in st.session_state:
        st.session_state.briefing_text = ""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    # Apply theme
    apply_theme(st.session_state.dark_mode)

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

        project = st.text_input("Projekt", "New Pitch")
        ref_url = st.text_input("Referenz-URL", placeholder="URL eingeben", value="")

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
                with st.spinner("Lade..."):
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
            with st.spinner("Extrahiere Briefing aus Dokument..."):
                extracted_text = BrandScouter.process_uploaded_briefing(uploaded_file)

                if not extracted_text.startswith("["):  # Kein Fehler
                    st.session_state.briefing_text = extracted_text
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

        start = st.button("🚀 Start Scan", type="primary", use_container_width=True)

    if start and st.session_state.briefing_text:
        scouter = BrandScouter(project, st.session_state.briefing_text, ref_url, model, api_key)
        st.session_state.scouter = scouter

        scouter.initialize_project()

        with st.status("Working...", expanded=True):
            st.write("🔍 Marktanalyse...")
            data = scouter.analyze_market_environment()

            if "competitors" in data:
                for comp in data["competitors"]:
                    st.write(f"🌍 Scraping: {comp['name']}")
                    scouter.extract_design_assets(comp)
                    st.write(f"📝 Strategie: {comp['name']}")
                    scouter.create_strategic_briefing(comp['name'])
                    time.sleep(1)
                scouter.create_audit_report()
                st.success("Fertig!")
            else:
                st.error("Keine Wettbewerber gefunden.")

    # Ergebnisse anzeigen
    if "scouter" not in st.session_state: st.session_state.scouter = None
    
    if st.session_state.scouter and st.session_state.scouter.competitors:
        st.divider()

        tabs = st.tabs([c['name'] for c in st.session_state.scouter.competitors] + ["🎨 Farbanalyse", "⚙️ System Audit"])

        # 1. Wettbewerber Tabs
        for i, comp in enumerate(st.session_state.scouter.competitors):
            name = comp['name']
            data = st.session_state.scouter.competitor_data.get(name, {})
            with tabs[i]:
                if not data: st.info("Warte auf Daten...")
                elif "error" in data: st.error(data["error"])
                else:
                    c1, c2 = st.columns([1, 2])
                    c1.write("**Farben:**")
                    if data.get("colors"):
                        cols = c1.columns(5)
                        for j, c in enumerate(data["colors"][:15]):
                             cols[j%5].markdown(f"<div style='background:{c};height:30px;width:30px;border-radius:50%;margin-bottom:5px;border:1px solid #eee;'></div>", unsafe_allow_html=True)
                    
                    c1.write("**Schriften:**")
                    for f in data.get("fonts", []): c1.caption(f)
                    
                    c1.write("**Bilder:**")
                    for img in data.get("images", [])[:4]: c1.image(img)
                    
                    c2.subheader("Briefing")
                    path = st.session_state.scouter.data_path / name.replace(" ", "_") / "briefing.md"
                    if path.exists(): c2.markdown(path.read_text(encoding="utf-8"))

        # 2. Farbanalyse Tab
        with tabs[-2]:
            st.session_state.scouter.generate_palette_view()

        # 3. System Audit Tab
        with tabs[-1]:
            path = st.session_state.scouter.base_path / "system_audit.md"
            if path.exists(): st.markdown(path.read_text(encoding="utf-8"))

if __name__ == "__main__":
    try:
        import streamlit.runtime.scriptrunner as sr
        run_ui()
    except ImportError:
        print("Run with: python -m streamlit run brand_scouter.py")