"""
Figma Export Module für Brand Scouter
Enhancement #1011 - Arbeitspaket 3

Erstellt Figma Files mit Brand-Daten (Farben, Fonts, Bilder).
Nutzt lokale Assets via Base64-Encoding für kleine Dateien (<500 KB)
und lokale Dateipfade für große Dateien (da Bilder bereits in Projektordnern liegen).

Autor: Claude Sonnet 4.5
Datum: 2026-02-09
"""

import json
import requests
import base64
from pathlib import Path
from datetime import datetime


class FigmaExporter:
    """Figma File Export für Brand Scouter"""

    # Figma API Base URL
    API_BASE = "https://api.figma.com/v1"

    # Threshold: Dateien > 500 KB werden hochgeladen, kleinere als Base64 embedded
    MAX_BASE64_SIZE = 500_000  # 500 KB

    def __init__(self, access_token):
        """
        Initialisiert Figma Exporter.

        Args:
            access_token: Figma Personal Access Token
        """
        if not access_token:
            raise ValueError("Figma Access Token erforderlich!")

        self.access_token = access_token
        self.headers = {
            "X-Figma-Token": access_token,
            "Content-Type": "application/json"
        }

    def create_file(self, project_folder, file_name="Brand Scouter Analysis"):
        """
        Erstellt Figma File aus Projektdaten.

        WICHTIG: Figma API erlaubt KEIN direktes File-Creation via REST API.
        Stattdessen erstellen wir einen lokalen Figma-Export als JSON
        (Figma Plugin API Format), den User manuell importieren kann.

        Alternative: Nutze Figma Plugin API (erfordert lokales Plugin)

        Args:
            project_folder: Pfad zum Projekt-Ordner
            file_name: Name des Figma Files

        Returns:
            dict: Strukturierte Daten für manuellen Import
        """
        project_path = Path(project_folder)
        data_path = project_path / "data"

        if not data_path.exists():
            raise ValueError(f"Projekt-Daten nicht gefunden: {data_path}")

        # Sammle Competitor-Daten
        competitors = []
        for competitor_dir in sorted(data_path.iterdir()):
            if not competitor_dir.is_dir():
                continue

            cache_path = competitor_dir / "design_data.json"
            if cache_path.exists():
                with open(cache_path, "r", encoding="utf-8") as f:
                    design_data = json.load(f)

                competitors.append({
                    "name": competitor_dir.name.replace("_", " "),
                    "folder": competitor_dir,
                    "data": design_data
                })

        # Generiere Figma-kompatible Struktur
        figma_structure = self._build_figma_structure(competitors, file_name)

        # Speichere als JSON (für manuellen Import)
        output_path = project_path / f"{file_name.replace(' ', '_')}_figma_export.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(figma_structure, f, indent=2, ensure_ascii=False)

        return {
            "status": "success",
            "message": "Figma-Struktur erstellt. Manueller Import erforderlich.",
            "file_path": str(output_path),
            "competitors": len(competitors),
            "instructions": self._get_import_instructions()
        }

    def _build_figma_structure(self, competitors, file_name):
        """
        Erstellt Figma-kompatible JSON-Struktur.

        Diese kann als Vorlage für Figma Plugin Import dienen.
        """
        frames = []

        for idx, competitor in enumerate(competitors):
            frame_data = {
                "type": "FRAME",
                "name": competitor["name"],
                "x": idx * 400,
                "y": 0,
                "width": 350,
                "height": 600,
                "children": []
            }

            # 1. Name als Text
            frame_data["children"].append({
                "type": "TEXT",
                "name": "Competitor Name",
                "characters": competitor["name"],
                "fontSize": 24,
                "fontWeight": 700,
                "x": 20,
                "y": 20
            })

            # 2. URL
            url = competitor["data"].get("url", "")
            if url:
                frame_data["children"].append({
                    "type": "TEXT",
                    "name": "URL",
                    "characters": url,
                    "fontSize": 12,
                    "x": 20,
                    "y": 60
                })

            # 3. Farben als Rechtecke
            colors = competitor["data"].get("colors", [])
            for i, hex_color in enumerate(colors[:6]):
                frame_data["children"].append({
                    "type": "RECTANGLE",
                    "name": f"Color {hex_color}",
                    "x": 20 + (i * 55),
                    "y": 100,
                    "width": 50,
                    "height": 50,
                    "fills": [{
                        "type": "SOLID",
                        "color": self._hex_to_figma_color(hex_color)
                    }]
                })

            # 4. Bilder (Base64 embedded für kleine Dateien)
            images_dir = competitor["folder"] / "images"
            if images_dir.exists():
                image_files = list(images_dir.glob("*.png"))[:3]
                for i, img_path in enumerate(image_files):
                    image_data = self._process_image(img_path)

                    if image_data:
                        frame_data["children"].append({
                            "type": "IMAGE",
                            "name": img_path.name,
                            "x": 20,
                            "y": 200 + (i * 120),
                            "width": 100,
                            "height": 100,
                            "imageData": image_data
                        })

            frames.append(frame_data)

        return {
            "name": file_name,
            "version": "1.0",
            "lastModified": datetime.now().isoformat(),
            "document": {
                "type": "DOCUMENT",
                "children": [{
                    "type": "CANVAS",
                    "name": "Page 1",
                    "children": frames
                }]
            }
        }

    def _hex_to_figma_color(self, hex_color):
        """
        Konvertiert HEX zu Figma RGB (0-1 Bereich).

        Args:
            hex_color: HEX-String (z.B. #FF5733)

        Returns:
            dict: {"r": 1.0, "g": 0.34, "b": 0.2}
        """
        try:
            hex_clean = hex_color.lstrip('#')
            r = int(hex_clean[0:2], 16) / 255.0
            g = int(hex_clean[2:4], 16) / 255.0
            b = int(hex_clean[4:6], 16) / 255.0
            return {"r": r, "g": g, "b": b}
        except:
            return {"r": 0.5, "g": 0.5, "b": 0.5}  # Fallback: Grau

    def _process_image(self, img_path):
        """
        Verarbeitet Bild für Figma-Export.

        Kleine Dateien: Base64
        Große Dateien: Lokaler Dateipfad (da Bilder bereits in Projektordnern liegen)

        Args:
            img_path: Path zum Bild

        Returns:
            str: Base64-String oder lokaler Dateipfad
        """
        file_size = img_path.stat().st_size

        if file_size < self.MAX_BASE64_SIZE:
            # Base64-Encoding
            with open(img_path, "rb") as f:
                encoded = base64.b64encode(f.read()).decode('utf-8')
                return f"data:image/png;base64,{encoded}"
        else:
            # Zu groß für Base64 → Lokaler Pfad verwenden
            return str(img_path.resolve())

    def _get_import_instructions(self):
        """Gibt Importanweisungen zurück"""
        return """
📋 Figma Import Anleitung:

Da die Figma REST API keine direkte File-Creation unterstützt,
nutze eine der folgenden Methoden:

OPTION 1: Figma Plugin (Empfohlen)
1. Installiere "JSON to Figma" Plugin
2. Öffne Figma → Plugins → JSON to Figma
3. Lade die generierte .json Datei hoch
4. Plugin erstellt automatisch alle Frames
5. Große Bilder werden als Dateipfade referenziert - lade sie manuell aus den lokalen /images Ordnern hoch

OPTION 2: Manueller Import
1. Öffne die .json Datei
2. Kopiere Farben aus "colors" Array
3. Erstelle Styles in Figma manuell
4. Importiere Bilder aus den lokalen Projektordnern (siehe imageData Pfade im JSON)

OPTION 3: Figma Community Template
1. Dupliziere das "Brand Scouter Template" (falls verfügbar)
2. Nutze "Import Variables" Feature für Farben
3. Ersetze Placeholder-Bilder mit Dateien aus den lokalen /images Ordnern

Weitere Infos: https://help.figma.com/hc/en-us/articles/360040328273
        """


def export_to_figma(project_folder, access_token, file_name="Brand Scouter"):
    """
    Convenience-Funktion für Figma-Export.

    Args:
        project_folder: Pfad zum Projekt
        access_token: Figma Access Token
        file_name: Name des Files

    Returns:
        dict: Export-Informationen
    """
    if not access_token:
        raise ValueError("Figma Access Token fehlt!")

    exporter = FigmaExporter(access_token)
    return exporter.create_file(project_folder, file_name)


if __name__ == "__main__":
    print("ℹ️ Figma Export benötigt Personal Access Token.")
    print("1. Gehe zu https://www.figma.com/developers/api#access-tokens")
    print("2. Erstelle 'Personal Access Token'")
    print("3. Kopiere Token und übergebe als Parameter")
    print()
    print("⚠️ WICHTIG: Figma API erlaubt kein direktes File-Creation.")
    print("Dieser Exporter erstellt eine JSON-Datei für manuellen Import.")
    print()
    print("Nutzung: export_to_figma(project_folder, access_token)")
