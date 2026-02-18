"""
Enhanced Design Asset Extractor

Erweiterte Extraktion von Design-Assets:
- Farben (CSS, Gradients, SVGs, Bild-Paletten)
- Typographie (Font-Details, Hierarchie)
- Bilder (priorisiert: Logo > Hero > Content)
- Design-Tokens (CSS-Variablen kategorisiert)
- Design-Patterns (Borders, Shadows, Spacing)
"""

import re
import json
from pathlib import Path
from urllib.parse import urljoin
from typing import Dict, List, Tuple, Optional

try:
    from colorthief import ColorThief
    COLORTHIEF_AVAILABLE = True
except ImportError:
    print("[!] ColorThief nicht installiert: pip install colorthief")
    COLORTHIEF_AVAILABLE = False

try:
    import webcolors
    WEBCOLORS_AVAILABLE = True
except ImportError:
    print("[!] webcolors nicht installiert: pip install webcolors")
    WEBCOLORS_AVAILABLE = False


class EnhancedAssetExtractor:
    """
    Erweiterte Asset-Extraktion mit intelligenter Priorisierung
    und mehrschichtiger Analyse.
    """

    # JavaScript für erweiterte Browser-Extraktion
    ENHANCED_EXTRACTION_SCRIPT = """
    () => {
        const data = {
            colors: {
                solid: new Set(),
                gradients: new Set(),
                svgColors: new Set()
            },
            typography: {
                fonts: new Map(),
                headingScale: {},
                textStyles: []
            },
            designTokens: {
                colors: {},
                spacing: {},
                typography: {},
                borders: {},
                shadows: {},
                other: {}
            },
            patterns: {
                borderRadius: new Set(),
                boxShadows: new Set(),
                spacing: new Set()
            }
        };

        // Helper: RGB zu Hex
        const rgbToHex = (rgb) => {
            if (!rgb) return null;
            const m = rgb.match(/^rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
            return m ? "#" + ("0" + parseInt(m[1]).toString(16)).slice(-2) +
                             ("0" + parseInt(m[2]).toString(16)).slice(-2) +
                             ("0" + parseInt(m[3]).toString(16)).slice(-2) : rgb;
        };

        // Helper: Farbe extrahieren (auch rgb, hsl)
        const extractColor = (value) => {
            if (!value) return null;
            // Hex
            if (value.startsWith('#')) return value;
            // RGB/RGBA
            if (value.startsWith('rgb')) return rgbToHex(value);
            // Named colors
            if (/^[a-z]+$/i.test(value)) return value;
            return null;
        };

        // 1. ERWEITERTE FARB-EXTRAKTION
        const colorSelectors = [
            'body', 'header', 'footer', 'nav', 'main', 'section',
            'h1', 'h2', 'h3', 'button', 'a',
            '.btn', '.button', '.card', '.hero',
            '[class*="primary"]', '[class*="secondary"]', '[class*="accent"]',
            '[class*="brand"]', '[class*="bg-"]'
        ];

        colorSelectors.forEach(sel => {
            document.querySelectorAll(sel).forEach(el => {
                try {
                    const style = getComputedStyle(el);

                    // Solid Colors
                    const bgColor = extractColor(style.backgroundColor);
                    const textColor = extractColor(style.color);
                    const borderColor = extractColor(style.borderColor);

                    if (bgColor && bgColor !== 'rgba(0, 0, 0, 0)') data.colors.solid.add(bgColor);
                    if (textColor) data.colors.solid.add(textColor);
                    if (borderColor && borderColor !== 'rgba(0, 0, 0, 0)') data.colors.solid.add(borderColor);

                    // Gradients
                    const bgImage = style.backgroundImage;
                    if (bgImage && bgImage.includes('gradient')) {
                        data.colors.gradients.add(bgImage);
                    }

                    // Border Radius Pattern
                    const br = style.borderRadius;
                    if (br && br !== '0px') data.patterns.borderRadius.add(br);

                    // Box Shadow Pattern
                    const bs = style.boxShadow;
                    if (bs && bs !== 'none') data.patterns.boxShadows.add(bs);

                } catch(e) {}
            });
        });

        // SVG Colors
        document.querySelectorAll('svg [fill], svg [stroke]').forEach(el => {
            const fill = el.getAttribute('fill');
            const stroke = el.getAttribute('stroke');
            if (fill && fill !== 'none') data.colors.svgColors.add(fill);
            if (stroke && stroke !== 'none') data.colors.svgColors.add(stroke);
        });

        // 2. ERWEITERTE TYPOGRAPHIE-EXTRAKTION
        const semanticElements = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'button', 'a', 'span'];
        semanticElements.forEach(tag => {
            const elements = document.querySelectorAll(tag);
            if (elements.length === 0) return;

            // Sample erstes Element pro Tag
            const el = elements[0];
            const style = getComputedStyle(el);

            const fontData = {
                family: style.fontFamily.split(',')[0].replace(/['"]/g, '').trim(),
                weight: style.fontWeight,
                size: style.fontSize,
                lineHeight: style.lineHeight,
                letterSpacing: style.letterSpacing,
                textTransform: style.textTransform
            };

            // Heading Scale
            if (tag.startsWith('h')) {
                data.typography.headingScale[tag] = fontData;
            }

            // Unique Fonts tracken
            const key = fontData.family + '-' + fontData.weight;
            if (!data.typography.fonts.has(key)) {
                data.typography.fonts.set(key, fontData);
            }
        });

        // 3. CSS CUSTOM PROPERTIES (Design Tokens)
        const rootStyles = getComputedStyle(document.documentElement);
        for (let i = 0; i < rootStyles.length; i++) {
            const prop = rootStyles[i];
            if (prop.startsWith('--')) {
                const value = rootStyles.getPropertyValue(prop).trim();

                // Kategorisiere nach Namen
                if (prop.includes('color') || prop.includes('bg')) {
                    data.designTokens.colors[prop] = value;
                } else if (prop.includes('space') || prop.includes('gap') || prop.includes('margin') || prop.includes('padding')) {
                    data.designTokens.spacing[prop] = value;
                } else if (prop.includes('font') || prop.includes('text') || prop.includes('line')) {
                    data.designTokens.typography[prop] = value;
                } else if (prop.includes('radius') || prop.includes('border')) {
                    data.designTokens.borders[prop] = value;
                } else if (prop.includes('shadow')) {
                    data.designTokens.shadows[prop] = value;
                } else {
                    data.designTokens.other[prop] = value;
                }
            }
        }

        // Parse CSS-Sheets für weitere Custom Props
        try {
            for (const sheet of document.styleSheets) {
                try {
                    for (const rule of sheet.cssRules) {
                        if (rule.style) {
                            for (let i = 0; i < rule.style.length; i++) {
                                const prop = rule.style[i];
                                if (prop.startsWith('--')) {
                                    const value = rule.style.getPropertyValue(prop).trim();

                                    if (prop.includes('color') || prop.includes('bg')) {
                                        data.designTokens.colors[prop] = value;
                                    } else if (prop.includes('space') || prop.includes('gap')) {
                                        data.designTokens.spacing[prop] = value;
                                    } else if (prop.includes('font') || prop.includes('text')) {
                                        data.designTokens.typography[prop] = value;
                                    } else if (prop.includes('radius') || prop.includes('border')) {
                                        data.designTokens.borders[prop] = value;
                                    } else if (prop.includes('shadow')) {
                                        data.designTokens.shadows[prop] = value;
                                    }
                                }
                            }
                        }
                    }
                } catch(e) {}
            }
        } catch(e) {}

        // 4. WEB FONTS ERKENNUNG
        const webFonts = [];
        document.querySelectorAll('link[href*="fonts.googleapis.com"], link[href*="fonts.adobe.com"], link[href*="use.typekit.net"]').forEach(link => {
            webFonts.push(link.href);
        });
        data.typography.webFontUrls = webFonts;

        // Konvertiere Sets/Maps zu Arrays für JSON
        return {
            colors: {
                solid: Array.from(data.colors.solid).filter(c => c && c.length >= 3),
                gradients: Array.from(data.colors.gradients),
                svgColors: Array.from(data.colors.svgColors).filter(c => c && c.length >= 3)
            },
            typography: {
                fonts: Array.from(data.typography.fonts.values()),
                headingScale: data.typography.headingScale,
                webFontUrls: webFonts
            },
            designTokens: data.designTokens,
            patterns: {
                borderRadius: Array.from(data.patterns.borderRadius),
                boxShadows: Array.from(data.patterns.boxShadows).slice(0, 10)
            },
            meta: {
                description: document.querySelector('meta[name="description"]')?.content || "",
                title: document.title || ""
            }
        };
    }
    """

    IMAGE_PRIORITY_SCRIPT = """
    () => {
        const prioritized = {
            logo: [],
            hero: [],
            content: [],
            favicon: null
        };

        // 1. Favicon
        const favicon = document.querySelector('link[rel*="icon"]');
        if (favicon) prioritized.favicon = favicon.href;

        // 2. Logo-Kandidaten
        const logoSelectors = [
            'img[alt*="logo" i]',
            'img[class*="logo" i]',
            'img[id*="logo" i]',
            'header img:first-of-type',
            'nav img:first-of-type',
            '[class*="brand"] img',
            '[class*="header"] img:first-of-type'
        ];

        const foundLogos = new Set();
        logoSelectors.forEach(sel => {
            document.querySelectorAll(sel).forEach(img => {
                const src = img.src || img.getAttribute('data-src');
                if (src && !foundLogos.has(src)) {
                    foundLogos.add(src);
                    prioritized.logo.push({
                        src: src,
                        alt: img.alt || '',
                        width: img.naturalWidth || img.width,
                        height: img.naturalHeight || img.height
                    });
                }
            });
        });

        // 3. Hero Images (große Bilder im First Viewport)
        const heroSelectors = [
            'img[class*="hero" i]',
            'img[class*="banner" i]',
            '[class*="hero"] img',
            'section:first-of-type img'
        ];

        const foundHero = new Set();
        heroSelectors.forEach(sel => {
            document.querySelectorAll(sel).forEach(img => {
                const src = img.src || img.getAttribute('data-src');
                if (src && !foundHero.has(src)) {
                    const rect = img.getBoundingClientRect();
                    // Große Bilder im Viewport
                    if ((img.naturalWidth > 500 || img.width > 500) && rect.top < 1200) {
                        foundHero.add(src);
                        prioritized.hero.push({
                            src: src,
                            alt: img.alt || '',
                            width: img.naturalWidth || img.width,
                            height: img.naturalHeight || img.height
                        });
                    }
                }
            });
        });

        // 4. Content-Bilder (Rest)
        document.querySelectorAll('img').forEach(img => {
            const src = img.src || img.getAttribute('data-src');
            if (!src || foundLogos.has(src) || foundHero.has(src)) return;

            // Filter Tracking Pixels
            if (img.width < 10 || img.height < 10) return;
            if (src.includes('pixel') || src.includes('track') || src.includes('analytics')) return;

            prioritized.content.push({
                src: src,
                alt: img.alt || '',
                width: img.naturalWidth || img.width,
                height: img.naturalHeight || img.height
            });
        });

        // Limitiere Content-Bilder
        prioritized.content = prioritized.content.slice(0, 15);

        return prioritized;
    }
    """

    @staticmethod
    def extract_design_data(page) -> Dict:
        """
        Extrahiert erweiterte Design-Daten via Browser-JavaScript.

        Args:
            page: Playwright Page Object

        Returns:
            Dict mit colors, typography, designTokens, patterns
        """
        try:
            data = page.evaluate(EnhancedAssetExtractor.ENHANCED_EXTRACTION_SCRIPT)
            return data
        except Exception as e:
            print(f"[!] Enhanced Extraction Fehler: {e}")
            return {
                "colors": {"solid": [], "gradients": [], "svgColors": []},
                "typography": {"fonts": [], "headingScale": {}, "webFontUrls": []},
                "designTokens": {"colors": {}, "spacing": {}, "typography": {}, "borders": {}, "shadows": {}},
                "patterns": {"borderRadius": [], "boxShadows": []},
                "meta": {"description": "", "title": ""}
            }

    @staticmethod
    def extract_prioritized_images(page) -> Dict:
        """
        Extrahiert priorisierte Bilder (Logo > Hero > Content).

        Args:
            page: Playwright Page Object

        Returns:
            Dict mit logo, hero, content, favicon Listen
        """
        try:
            images = page.evaluate(EnhancedAssetExtractor.IMAGE_PRIORITY_SCRIPT)
            return images
        except Exception as e:
            print(f"[!] Image Prioritization Fehler: {e}")
            return {
                "logo": [],
                "hero": [],
                "content": [],
                "favicon": None
            }

    @staticmethod
    def extract_palette_from_image(image_path: str, color_count: int = 5) -> List[str]:
        """
        Extrahiert dominante Farben aus einem Bild mit ColorThief.

        Args:
            image_path: Pfad zum Bild
            color_count: Anzahl der Farben

        Returns:
            Liste von Hex-Farben
        """
        if not COLORTHIEF_AVAILABLE:
            return []

        try:
            ct = ColorThief(image_path)
            palette = ct.get_palette(color_count=color_count, quality=1)
            return [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in palette]
        except Exception as e:
            print(f"[!] ColorThief Fehler für {image_path}: {e}")
            return []

    @staticmethod
    def filter_brand_colors(colors: List[str], min_saturation: float = 0.15,
                          min_value: float = 0.15, max_value: float = 0.90) -> List[str]:
        """
        Filtert Brand-Farben (entfernt Near-Black, Near-White, Grautöne).

        Args:
            colors: Liste von Hex-Farben
            min_saturation: Minimale Sättigung (0-1)
            min_value: Minimaler Value (0-1)
            max_value: Maximaler Value (0-1)

        Returns:
            Gefilterte Liste von Hex-Farben
        """
        import colorsys

        filtered = []
        for hex_color in colors:
            if not hex_color.startswith('#') or len(hex_color) != 7:
                continue

            try:
                # Hex zu RGB
                r = int(hex_color[1:3], 16) / 255.0
                g = int(hex_color[3:5], 16) / 255.0
                b = int(hex_color[5:7], 16) / 255.0

                # RGB zu HSV
                h, s, v = colorsys.rgb_to_hsv(r, g, b)

                # Filter
                if v < min_value or v > max_value:
                    continue
                if s < min_saturation:
                    continue

                filtered.append(hex_color)

            except Exception:
                continue

        return filtered

    @staticmethod
    def merge_and_deduplicate_colors(color_dict: Dict) -> List[str]:
        """
        Merged alle Farb-Quellen und entfernt Duplikate.

        Args:
            color_dict: Dict mit solid, gradients, svgColors, from_images

        Returns:
            Deduplizierte Liste von Hex-Farben
        """
        all_colors = set()

        # Solid Colors
        for color in color_dict.get('solid', []):
            if color.startswith('#'):
                all_colors.add(color.upper())

        # SVG Colors
        for color in color_dict.get('svgColors', []):
            if color.startswith('#'):
                all_colors.add(color.upper())

        # From Images
        for color in color_dict.get('from_images', []):
            if color.startswith('#'):
                all_colors.add(color.upper())

        # Filter und sortiere nach Häufigkeit (approximiert)
        filtered = EnhancedAssetExtractor.filter_brand_colors(list(all_colors))

        return filtered[:30]  # Top 30

    @staticmethod
    def format_typography_data(typo_data: Dict) -> Dict:
        """
        Formatiert Typographie-Daten für bessere Lesbarkeit.

        Args:
            typo_data: Raw Typography Data

        Returns:
            Formatiertes Dict
        """
        formatted = {
            "fonts": {},
            "headingScale": typo_data.get('headingScale', {}),
            "webFontUrls": typo_data.get('webFontUrls', [])
        }

        # Gruppiere Fonts
        for font in typo_data.get('fonts', []):
            family = font.get('family', 'Unknown')
            if family not in formatted['fonts']:
                formatted['fonts'][family] = []
            formatted['fonts'][family].append({
                'weight': font.get('weight'),
                'size': font.get('size'),
                'lineHeight': font.get('lineHeight')
            })

        return formatted

    @staticmethod
    def create_asset_report(data: Dict, output_path: Path) -> None:
        """
        Erstellt einen lesbaren Asset-Report als Markdown.

        Args:
            data: Extrahierte Design-Daten
            output_path: Pfad zur Output-Datei
        """
        report = f"""# Design Asset Report

## Meta
- **Title:** {data['meta']['title']}
- **Description:** {data['meta']['description'][:200]}...

## Colors ({len(data['colors']['solid'])} solid)

### Primary Colors
"""
        # Top 10 Farben
        for color in data['colors']['solid'][:10]:
            report += f"- `{color}`\n"

        if data['colors']['gradients']:
            report += f"\n### Gradients ({len(data['colors']['gradients'])})\n"
            for grad in data['colors']['gradients'][:3]:
                report += f"- `{grad[:80]}...`\n"

        # Typography
        report += f"\n## Typography\n\n### Fonts\n"
        for family, variants in data['typography']['fonts'].items():
            report += f"- **{family}** ({len(variants)} variants)\n"

        if data['typography']['headingScale']:
            report += f"\n### Heading Scale\n"
            for tag, style in data['typography']['headingScale'].items():
                report += f"- `{tag}`: {style.get('size')} / {style.get('weight')}\n"

        # Design Tokens
        report += f"\n## Design Tokens\n\n"
        for category, tokens in data['designTokens'].items():
            if tokens:
                report += f"### {category.title()} ({len(tokens)})\n"
                for key, value in list(tokens.items())[:5]:
                    report += f"- `{key}`: {value}\n"

        # Patterns
        if data['patterns']['borderRadius']:
            report += f"\n## Border Radius Patterns\n"
            for br in data['patterns']['borderRadius'][:5]:
                report += f"- {br}\n"

        # Images
        if 'images' in data:
            img_data = data['images']
            report += f"\n## Images\n"
            report += f"- Logo: {len(img_data.get('logo', []))} images\n"
            report += f"- Hero: {len(img_data.get('hero', []))} images\n"
            report += f"- Content: {len(img_data.get('content', []))} images\n"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)


if __name__ == "__main__":
    print("Enhanced Asset Extractor - Library Module")
    print("Import this in brand_scouter.py to use enhanced extraction.")
    print("\nExample:")
    print("  from enhanced_extractor import EnhancedAssetExtractor")
    print("  data = EnhancedAssetExtractor.extract_design_data(page)")
