"""
Test Script für Enhanced Asset Extractor

Testet die Extraktion mit einer einfachen Test-Website.
"""

import sys
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

try:
    from enhanced_extractor import EnhancedAssetExtractor
    print("[OK] Enhanced Extractor importiert")
except ImportError as e:
    print(f"[ERROR] Import-Fehler: {e}")
    print("  Installiere dependencies: pip install colorthief webcolors")
    sys.exit(1)


def test_extraction(url: str = "https://stripe.com"):
    """
    Testet Enhanced Extraction mit einer Website.

    Args:
        url: Test-URL (default: stripe.com - bekannt für gutes Design)
    """
    print("=" * 60)
    print(f"ENHANCED EXTRACTOR TEST")
    print("=" * 60)
    print(f"Test-URL: {url}\n")

    try:
        with sync_playwright() as p:
            print("[1/5] Starte Browser...")
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                viewport={"width": 1920, "height": 1080}
            )
            page = context.new_page()

            print(f"[2/5] Navigiere zu {url}...")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)

            # Auto-Scroll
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

            print("[3/5] Extrahiere Design-Daten...")
            design_data = EnhancedAssetExtractor.extract_design_data(page)

            print("[4/5] Extrahiere priorisierte Bilder...")
            prioritized_images = EnhancedAssetExtractor.extract_prioritized_images(page)

            print("[5/5] Schließe Browser...\n")
            context.close()
            browser.close()

            # Ergebnisse anzeigen
            print("=" * 60)
            print("ERGEBNISSE")
            print("=" * 60)

            # Colors
            solid_colors = design_data['colors']['solid']
            gradients = design_data['colors']['gradients']
            svg_colors = design_data['colors']['svgColors']

            print(f"\n[FARBEN]")
            print(f"  Solid Colors: {len(solid_colors)}")
            print(f"  Gradients: {len(gradients)}")
            print(f"  SVG Colors: {len(svg_colors)}")

            if solid_colors:
                print(f"\n  Top 10 Farben:")
                for color in solid_colors[:10]:
                    print(f"    - {color}")

            if gradients:
                print(f"\n  Beispiel Gradient:")
                print(f"    {gradients[0][:80]}...")

            # Typography
            fonts = design_data['typography']['fonts']
            heading_scale = design_data['typography']['headingScale']
            web_fonts = design_data['typography']['webFontUrls']

            print(f"\n[TYPOGRAPHIE]")
            print(f"  Fonts gefunden: {len(fonts)}")
            print(f"  Heading Scale: {len(heading_scale)} levels")
            print(f"  Web Font URLs: {len(web_fonts)}")

            if fonts:
                print(f"\n  Fonts:")
                for font in fonts[:5]:
                    print(f"    - {font.get('family')} - {font.get('weight')} / {font.get('size')}")

            if heading_scale:
                print(f"\n  Heading Scale:")
                for tag, style in heading_scale.items():
                    print(f"    - {tag}: {style.get('size')} (weight: {style.get('weight')})")

            # Design Tokens
            tokens = design_data['designTokens']
            total_tokens = sum(len(v) for v in tokens.values())

            print(f"\n[DESIGN TOKENS]")
            print(f"  Total: {total_tokens}")
            for category, token_dict in tokens.items():
                if token_dict:
                    print(f"  {category.title()}: {len(token_dict)}")

            # Patterns
            patterns = design_data['patterns']
            print(f"\n[PATTERNS]")
            print(f"  Border Radius: {len(patterns['borderRadius'])} unique values")
            print(f"  Box Shadows: {len(patterns['boxShadows'])} unique values")

            if patterns['borderRadius']:
                print(f"  Beispiel Radii: {', '.join(list(patterns['borderRadius'])[:3])}")

            # Images
            logo_count = len(prioritized_images.get('logo', []))
            hero_count = len(prioritized_images.get('hero', []))
            content_count = len(prioritized_images.get('content', []))

            print(f"\n[BILDER (priorisiert)]")
            print(f"  Logo-Kandidaten: {logo_count}")
            print(f"  Hero Images: {hero_count}")
            print(f"  Content Images: {content_count}")

            if prioritized_images.get('favicon'):
                print(f"  Favicon: {prioritized_images['favicon']}")

            # Meta
            print(f"\n[META]")
            print(f"  Title: {design_data['meta']['title']}")
            print(f"  Description: {design_data['meta']['description'][:100]}...")

            # Speichere Test-Results
            output_dir = Path("./test_results")
            output_dir.mkdir(exist_ok=True)

            output_file = output_dir / "test_extraction_result.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'url': url,
                    'design_data': design_data,
                    'prioritized_images': {
                        'logo_count': logo_count,
                        'hero_count': hero_count,
                        'content_count': content_count,
                        'favicon': prioritized_images.get('favicon')
                    }
                }, f, indent=2, ensure_ascii=False)

            print(f"\n[OK] Test-Ergebnisse gespeichert: {output_file}")

            # Qualitäts-Check
            print("\n" + "=" * 60)
            print("QUALITÄTS-CHECK")
            print("=" * 60)

            checks = [
                ("Farben extrahiert", len(solid_colors) >= 8, f"{len(solid_colors)} Farben"),
                ("Fonts extrahiert", len(fonts) >= 2, f"{len(fonts)} Fonts"),
                ("Design Tokens gefunden", total_tokens >= 5, f"{total_tokens} Tokens"),
                ("Bilder priorisiert", logo_count + hero_count > 0, f"{logo_count + hero_count} wichtige Bilder"),
                ("Heading Scale erkannt", len(heading_scale) >= 3, f"{len(heading_scale)} Levels")
            ]

            passed = 0
            for check_name, passed_check, details in checks:
                status = "[OK]" if passed_check else "[X]"
                print(f"  {status} {check_name}: {details}")
                if passed_check:
                    passed += 1

            print(f"\n-> {passed}/{len(checks)} Checks bestanden")

            if passed >= 4:
                print("\n[OK] Enhanced Extractor funktioniert gut!")
            elif passed >= 2:
                print("\n[!] Enhanced Extractor funktioniert teilweise. Prüfe Logs.")
            else:
                print("\n[X] Enhanced Extractor hat Probleme. Prüfe Dependencies.")

    except Exception as e:
        print(f"\n[X] Fehler während des Tests: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test Enhanced Asset Extractor")
    parser.add_argument('--url', type=str, default="https://stripe.com",
                       help='Test-URL (default: stripe.com)')

    args = parser.parse_args()

    success = test_extraction(args.url)
    sys.exit(0 if success else 1)
