"""
Miro Board Export Module für Brand Scouter
Enhancement #1010 - Arbeitspaket 3

Erstellt automatisch Miro Boards mit allen Competitor-Daten
in strukturiertem Layout (Spalten = Competitors, Zeilen = Asset-Kategorien).

Autor: Claude Sonnet 4.5
Datum: 2026-02-09
"""

import json
import requests
from pathlib import Path
from datetime import datetime


class MiroExporter:
    """Miro Board Export für Brand Scouter"""

    # Miro API Base URL
    API_BASE = "https://api.miro.com/v2"

    def __init__(self, api_token):
        """
        Initialisiert Miro Exporter.

        Args:
            api_token: Miro OAuth Access Token oder Personal Access Token
        """
        if not api_token:
            raise ValueError("Miro API Token erforderlich!")

        self.api_token = api_token
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def create_board(self, project_folder, board_name="Brand Scouter Board"):
        """
        Erstellt Miro Board aus Projektdaten.

        Args:
            project_folder: Pfad zum Projekt-Ordner
            board_name: Name des Boards

        Returns:
            str: URL zum erstellten Board
        """
        project_path = Path(project_folder)
        data_path = project_path / "data"

        if not data_path.exists():
            raise ValueError(f"Projekt-Daten nicht gefunden: {data_path}")

        # 1. Erstelle Board
        board_id = self._create_empty_board(board_name)

        # 2. Sammle Competitor-Daten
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

        # 3. Populate Board
        self._populate_board(board_id, competitors)

        # 4. Return shareable link
        board_url = f"https://miro.com/app/board/{board_id}"
        return board_url

    def _create_empty_board(self, board_name):
        """Erstellt leeres Miro Board"""
        response = requests.post(
            f"{self.API_BASE}/boards",
            headers=self.headers,
            json={
                "name": board_name,
                "policy": {
                    "permissionsPolicy": {
                        "collaborationToolsStartAccess": "all_editors",
                        "copyAccess": "anyone",
                        "sharingAccess": "team_members_with_editing_rights"
                    }
                }
            }
        )

        if response.status_code != 201:
            raise Exception(f"Board-Erstellung fehlgeschlagen: {response.text}")

        board_data = response.json()
        return board_data["id"]

    def _populate_board(self, board_id, competitors):
        """Befüllt Board mit Competitor-Daten"""
        # Layout-Parameter
        COLUMN_WIDTH = 400  # Pixel
        ROW_HEIGHT = 300
        START_X = 0
        START_Y = 0

        for col_idx, competitor in enumerate(competitors):
            x_offset = START_X + (col_idx * COLUMN_WIDTH)

            # Row 1: Competitor Name (Sticky Note)
            self._create_sticky_note(
                board_id,
                competitor["name"],
                x=x_offset,
                y=START_Y,
                color="light_yellow"
            )

            # Row 2: URL (Text)
            url = competitor["data"].get("url", "")
            if url:
                self._create_text(
                    board_id,
                    url,
                    x=x_offset,
                    y=START_Y + 100
                )

            # Row 3: Farbpalette (Shape)
            colors = competitor["data"].get("colors", [])
            if colors:
                self._create_color_swatches(
                    board_id,
                    colors[:6],
                    x=x_offset,
                    y=START_Y + 200
                )

            # Row 4: Bilder
            images_dir = competitor["folder"] / "images"
            if images_dir.exists():
                image_files = list(images_dir.glob("*.png"))[:3]
                self._create_image_cards(
                    board_id,
                    image_files,
                    x=x_offset,
                    y=START_Y + 400
                )

    def _create_sticky_note(self, board_id, text, x, y, color="light_yellow"):
        """Erstellt Sticky Note auf Board"""
        response = requests.post(
            f"{self.API_BASE}/boards/{board_id}/sticky_notes",
            headers=self.headers,
            json={
                "data": {
                    "content": text,
                    "shape": "square"
                },
                "style": {
                    "fillColor": color
                },
                "position": {
                    "x": x,
                    "y": y
                },
                "geometry": {
                    "width": 300,
                    "height": 80
                }
            }
        )

        if response.status_code not in [200, 201]:
            print(f"Sticky Note Fehler: {response.text}")

        return response.json() if response.ok else None

    def _create_text(self, board_id, text, x, y):
        """Erstellt Text-Element"""
        response = requests.post(
            f"{self.API_BASE}/boards/{board_id}/texts",
            headers=self.headers,
            json={
                "data": {
                    "content": text
                },
                "style": {
                    "fontSize": "14",
                    "textAlign": "left"
                },
                "position": {
                    "x": x,
                    "y": y
                },
                "geometry": {
                    "width": 300
                }
            }
        )

        return response.json() if response.ok else None

    def _create_color_swatches(self, board_id, colors, x, y):
        """Erstellt Farb-Swatches als Shapes"""
        swatch_size = 50
        spacing = 10

        for i, hex_color in enumerate(colors):
            # Konvertiere Miro-Farbformat (benötigt RGB-Hex ohne #)
            miro_color = hex_color.lstrip('#')

            # Erstelle Rechteck für Farbe
            response = requests.post(
                f"{self.API_BASE}/boards/{board_id}/shapes",
                headers=self.headers,
                json={
                    "data": {
                        "shape": "rectangle",
                        "content": hex_color.upper()
                    },
                    "style": {
                        "fillColor": f"#{miro_color}",
                        "borderColor": "#000000",
                        "borderWidth": "2",
                        "fontSize": "10"
                    },
                    "position": {
                        "x": x + (i * (swatch_size + spacing)),
                        "y": y
                    },
                    "geometry": {
                        "width": swatch_size,
                        "height": swatch_size
                    }
                }
            )

            if not response.ok:
                print(f"Color Swatch Fehler: {response.text}")

    def _create_image_cards(self, board_id, image_files, x, y):
        """
        Erstellt Image-Cards auf Board.

        WICHTIG: Miro API erlaubt keinen direkten lokalen File-Upload.
        Bilder müssen via URL zugänglich sein.

        Workaround: Erstelle Placeholder-Cards mit Dateinamen.
        """
        for i, img_path in enumerate(image_files[:3]):
            # Placeholder: Text-Card mit Dateinamen
            self._create_text(
                board_id,
                f"🖼️ {img_path.name}",
                x=x,
                y=y + (i * 60)
            )

    def get_board_share_link(self, board_id):
        """Erstellt Share-Link für Board"""
        return f"https://miro.com/app/board/{board_id}?share_link_id=temporary"


def export_to_miro(project_folder, api_token, board_name="Brand Scouter"):
    """
    Convenience-Funktion für Miro-Export.

    Args:
        project_folder: Pfad zum Projekt
        api_token: Miro API Token
        board_name: Name des Boards

    Returns:
        str: URL zum Board
    """
    if not api_token:
        raise ValueError("Miro API Token fehlt! Bitte in Sidebar eingeben.")

    exporter = MiroExporter(api_token)
    return exporter.create_board(project_folder, board_name)


if __name__ == "__main__":
    print("ℹ️ Miro Export benötigt API Token.")
    print("1. Gehe zu https://miro.com/app/settings/user-profile/apps")
    print("2. Erstelle 'Personal Access Token'")
    print("3. Kopiere Token und übergebe als Parameter")
    print()
    print("Nutzung: export_to_miro(project_folder, api_token)")
