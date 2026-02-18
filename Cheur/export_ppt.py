"""
PowerPoint Export Module für Brand Scouter
Enhancement #1015 - Arbeitspaket 3

Erstellt automatisch formatierte PowerPoint-Präsentationen aus
den lokal gespeicherten Competitor-Daten.

Autor: Claude Sonnet 4.5
Datum: 2026-02-09
"""

import json
from pathlib import Path
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from PIL import Image as PILImage


class PPTExporter:
    """PowerPoint-Export für Brand Scouter Projekte"""

    def __init__(self, template_path=None):
        """
        Initialisiert den PPT-Exporter.

        Args:
            template_path: Pfad zu einer .pptx Vorlage (optional)
        """
        self.template_path = template_path

    def create_presentation(self, project_folder, project_name="Brand Scouter Analyse"):
        """
        Erstellt PowerPoint-Präsentation aus Projektdaten.

        Args:
            project_folder: Pfad zum Projekt-Ordner (z.B. projects/Name_20260209/)
            project_name: Name für die Präsentation

        Returns:
            Path: Pfad zur generierten .pptx Datei
        """
        project_path = Path(project_folder)
        data_path = project_path / "data"

        if not data_path.exists():
            raise ValueError(f"Projekt-Daten nicht gefunden: {data_path}")

        # Lade oder erstelle Präsentation
        if self.template_path and Path(self.template_path).exists():
            prs = Presentation(self.template_path)
        else:
            prs = Presentation()
            prs.slide_width = Inches(10)
            prs.slide_height = Inches(7.5)

        # Titel-Slide
        self._create_title_slide(prs, project_name, data_path)

        # Pro Competitor: Ein Slide
        for competitor_dir in sorted(data_path.iterdir()):
            if not competitor_dir.is_dir():
                continue

            self._create_competitor_slide(prs, competitor_dir)

        # Speichere Präsentation
        output_path = project_path / f"{project_name.replace(' ', '_')}_BrandScouter.pptx"
        prs.save(str(output_path))

        return output_path

    def _create_title_slide(self, prs, project_name, data_path):
        """Erstellt Titel-Slide mit Übersicht"""
        slide = prs.slides.add_slide(prs.slide_layouts[0])  # Title layout

        # Titel
        title = slide.shapes.title
        title.text = project_name

        # Subtitle: Anzahl Competitors + Datum
        competitor_count = sum(1 for d in data_path.iterdir() if d.is_dir())
        if len(slide.placeholders) > 1:
            subtitle = slide.placeholders[1]
            subtitle.text = f"{competitor_count} Competitors analysiert\n{datetime.now().strftime('%d.%m.%Y')}"

    def _create_competitor_slide(self, prs, competitor_dir):
        """Erstellt Slide für einen Competitor"""
        competitor_name = competitor_dir.name.replace("_", " ")

        # Lade Design-Cache
        cache_path = competitor_dir / "design_data.json"
        design_data = {}

        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                design_data = json.load(f)

        # Blank Layout
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

        # Header: Competitor Name
        header_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3),
            Inches(9), Inches(0.8)
        )
        header_frame = header_box.text_frame
        header_para = header_frame.paragraphs[0]
        header_para.text = competitor_name
        header_para.font.size = Pt(32)
        header_para.font.bold = True
        header_para.alignment = PP_ALIGN.LEFT

        # URL
        url = design_data.get("url", "")
        if url:
            url_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(1.0),
                Inches(9), Inches(0.3)
            )
            url_frame = url_box.text_frame
            url_para = url_frame.paragraphs[0]
            url_para.text = url
            url_para.font.size = Pt(10)
            url_para.font.color.rgb = RGBColor(100, 100, 100)

        # Farbpalette
        colors = design_data.get("colors", [])
        if colors:
            self._add_color_palette(slide, colors, left=0.5, top=1.5)

        # Bilder (Top 3)
        images_dir = competitor_dir / "images"
        if images_dir.exists():
            image_files = sorted(images_dir.glob("*.png"))[:3]
            self._add_image_grid(slide, image_files, left=0.5, top=3.0)

        # Kurzbeschreibung aus Briefing
        briefing_path = competitor_dir / "briefing.md"
        if briefing_path.exists():
            self._add_briefing_summary(slide, briefing_path, left=6.0, top=1.5)

    def _add_color_palette(self, slide, colors, left, top):
        """Fügt Farbpalette als Rechtecke hinzu"""
        swatch_width = Inches(0.8)
        swatch_height = Inches(0.6)
        spacing = Inches(0.1)

        for i, hex_color in enumerate(colors[:6]):  # Max 6 Farben
            # Konvertiere HEX zu RGB
            try:
                hex_clean = hex_color.lstrip('#')
                r = int(hex_clean[0:2], 16)
                g = int(hex_clean[2:4], 16)
                b = int(hex_clean[4:6], 16)
            except:
                continue

            # Rechteck
            x_pos = left + i * (swatch_width + spacing)
            shape = slide.shapes.add_shape(
                1,  # Rectangle
                Inches(x_pos), Inches(top),
                swatch_width, swatch_height
            )

            # Farbe
            fill = shape.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor(r, g, b)

            # Kein Rahmen
            line = shape.line
            line.fill.background()

            # HEX-Code als Text darunter
            text_box = slide.shapes.add_textbox(
                Inches(x_pos), Inches(top + 0.7),
                swatch_width, Inches(0.3)
            )
            text_frame = text_box.text_frame
            text_para = text_frame.paragraphs[0]
            text_para.text = hex_color.upper()
            text_para.font.size = Pt(8)
            text_para.alignment = PP_ALIGN.CENTER

    def _add_image_grid(self, slide, image_files, left, top):
        """Fügt Bilder in Grid-Layout hinzu"""
        if not image_files:
            return

        img_width = Inches(1.6)
        img_height = Inches(1.2)
        spacing = Inches(0.2)

        for i, img_path in enumerate(image_files[:3]):
            try:
                # Berechne Position (horizontal angeordnet)
                x_pos = left + i * (img_width + spacing)

                # Füge Bild ein
                slide.shapes.add_picture(
                    str(img_path),
                    Inches(x_pos), Inches(top),
                    width=img_width
                )
            except Exception as e:
                print(f"Bild-Fehler {img_path}: {e}")
                continue

    def _add_briefing_summary(self, slide, briefing_path, left, top):
        """Extrahiert Zusammenfassung aus Briefing"""
        try:
            with open(briefing_path, "r", encoding="utf-8") as f:
                briefing_text = f.read()

            # Extrahiere ersten Absatz nach "## Markencharakter"
            summary = ""
            if "## Markencharakter" in briefing_text:
                parts = briefing_text.split("## Markencharakter")[1]
                lines = parts.split("\n")[:5]  # Erste 5 Zeilen
                summary = "\n".join(line.strip() for line in lines if line.strip())
            else:
                # Fallback: Erste 200 Zeichen
                summary = briefing_text[:200] + "..."

            # Textbox
            text_box = slide.shapes.add_textbox(
                Inches(left), Inches(top),
                Inches(3.5), Inches(3.5)
            )
            text_frame = text_box.text_frame
            text_frame.word_wrap = True

            para = text_frame.paragraphs[0]
            para.text = summary
            para.font.size = Pt(10)
            para.alignment = PP_ALIGN.LEFT

        except Exception as e:
            print(f"Briefing-Fehler: {e}")


def export_to_ppt(project_folder, project_name="Brand Scouter"):
    """
    Convenience-Funktion für schnellen Export.

    Args:
        project_folder: Pfad zum Projekt
        project_name: Name der Präsentation

    Returns:
        Path: Pfad zur .pptx Datei
    """
    exporter = PPTExporter()
    return exporter.create_presentation(project_folder, project_name)


if __name__ == "__main__":
    # Test mit letztem Projekt
    import sys

    if len(sys.argv) > 1:
        project_path = sys.argv[1]
    else:
        # Automatisch letztes Projekt finden
        projects_dir = Path("projects")
        if projects_dir.exists():
            project_folders = sorted(projects_dir.iterdir(), reverse=True)
            if project_folders:
                project_path = project_folders[0]
            else:
                print("Keine Projekte gefunden!")
                sys.exit(1)
        else:
            print("projects/ Verzeichnis nicht gefunden!")
            sys.exit(1)

    print(f"Exportiere: {project_path}")
    output = export_to_ppt(project_path)
    print(f"[OK] Präsentation erstellt: {output}")
