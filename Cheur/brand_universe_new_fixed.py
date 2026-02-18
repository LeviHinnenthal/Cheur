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
        html_content = """<!DOCTYPE html>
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
const brands = {BRANDS_JSON_PLACEHOLDER};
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
        return html_content.format(BRANDS_JSON_PLACEHOLDER=brands_json)
