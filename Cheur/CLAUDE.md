# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Brand Scouter** is an automated brand research tool that analyzes competitor brands in a market. It scrapes websites to extract design assets (colors, fonts, images), then uses Claude AI to generate strategic brand briefings. The tool is powered exclusively by Anthropic Claude for optimal quality and consistency.

## Running the Application

### Setup
```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt.txt

# Install Playwright browsers (required for web scraping)
playwright install chromium
```

### Launch the Streamlit UI
```bash
streamlit run brand_scouter.py
```

The application will open in your browser at `http://localhost:8501`.

### Windows-Specific Note
The application uses `asyncio.WindowsProactorEventLoopPolicy()` for Playwright compatibility on Windows (lines 16-17).

## Architecture

### Core Class: BrandScouter

The `BrandScouter` class is the main logic engine. It follows this workflow:

1. **Market Analysis** (`analyze_market_environment`) - Identifies industry and 5 competitors using Claude AI
2. **Asset Extraction** (`extract_design_assets`) - Scrapes competitor websites using Playwright to extract:
   - Colors (from CSS, computed styles, and CSS variables)
   - Fonts (from computed styles)
   - Images (downloads first 20 relevant images)
3. **Strategic Briefing** (`create_strategic_briefing`) - Claude generates brand analysis (character, visual strategy, differentiation)
4. **Visualization** (`generate_brand_universe_html`) - Creates HSV-based color map positioning brands by hue (angle) and saturation (radius)

### AI Provider Architecture

The `ask_ai` method uses direct REST API calls to Anthropic Claude (not SDK), with dynamic token limits based on model:
- Claude 4.5 models: 8192 tokens
- Claude 3.5 models: 8192 tokens
- Claude 3 models: 4096 tokens

The default model is `claude-sonnet-4-5-20250929` for optimal balance of quality and speed.

### Project Structure

Each run creates a timestamped project folder:
```
projects/
  ProjectName_YYYYMMDD_HHMM/
    data/
      Competitor_Name/
        assets/           # (reserved for future use)
        images/           # Downloaded images (asset_0.png, etc.)
        briefing.md       # AI-generated strategic analysis
    system_audit_gemini.md  # Run log with status table
```

### Web Scraping Strategy

The Playwright scraper (lines 290-416) uses several anti-detection techniques:
- Stealth mode with modified user agent
- `webdriver` property hidden
- Auto-scroll to trigger lazy-loaded content
- 3-retry logic for design data extraction
- Filters pixel trackers from images

Color extraction prioritizes:
1. Computed styles from semantic selectors (buttons, headers, brand classes)
2. CSS custom properties (variables starting with `--`)
3. Filters out near-black, near-white, and low-saturation colors

### Color Visualization Logic

The brand universe map (lines 477-617) uses HSV color space:
- **Hue (H)** → Angular position (0-360° mapped to radians)
- **Saturation (S)** → Distance from center (15-45% radius)
- **Value (V)** → Used to filter and score colors (excludes near-black/white)

Scoring function: `score = s * v` (prioritizes saturated, bright colors as "brand colors").

## Key Configuration

### API Keys
- **Claude**: Pre-configured internal Anthropic API key (users can optionally provide their own)
- Key stored in `design_config.py` for easy management

### Model Selection
The UI provides a dropdown menu with all available Claude models. Default model:
- **claude-sonnet-4-5-20250929** (best balance of quality and speed)

### Token Limits (Claude)
Dynamically set based on model prefix (lines 113-127):
- Claude 4.5 models: 8192 tokens
- Claude 3.5 models: 8192 tokens
- Claude 3 models: 4096 tokens

## Common Issues

### Playwright Navigation Failures
When scraping fails (DNS errors, timeouts), the code logs but continues. Check `system_audit.md` for navigation hints.

### JSON Parsing Errors
The code strips markdown code fences (````json`) before parsing AI responses. If parsing fails, the raw response is logged.

### Missing Dependencies
Check for import errors at startup (lines 19-44) - each library prints an install instruction if missing.

## Design System

The application uses a centralized design system defined in `design_config.py`:
- **Color palette**: Brand colors, theme colors (light/dark)
- **Typography**: Inter font family with JetBrains Mono for code
- **Custom logo**: SVG-based compass/target design representing brand exploration
- **Theming**: CSS generation for dark/light modes

## Data Flow

```
User Input (Briefing + URL)
  → analyze_market_environment (AI identifies competitors)
  → For each competitor:
      → extract_design_assets (Playwright scraping)
      → create_strategic_briefing (AI analysis)
  → create_audit_report (logs)
  → generate_brand_universe_html (visualization)
```

## Testing Approach

There are no formal tests. The `projects/` folder contains example outputs from past runs that can be used to verify behavior.

## 🏗 Coding Standards
1.  **Strict Types:** `noImplicitAny`, use `zod` schemas for boundaries.
2.  **Modern React:** Functional Components, Hooks, Server Components by default.
3.  **Clean Code:**
    - Variable names: verb-noun (e.g., `fetchUser`).
    - Files: `kebab-case`.
    - No magic numbers/strings. Use constants/enums.
4.  **Security:** Validate inputs (Client+Server). Escape outputs. No secrets in code.

## 🧪 Testing & Quality Strategy
- **Requirement:** Every logical change requires a test update.
- **Unit:** Test inputs/outputs and edge cases. Mock external services.
- **E2E:** Only for critical user flows (Login, Checkout).
- **Commands:**
    - `npm run test` (Fast feedback)
    - `npm run lint` (Static analysis)

## 🧠 Reasoning Protocol (CoT)
For complex tasks, output a thinking block BEFORE code:
1.  **Context:** Identify affected files.
2.  **Strategy:** Choose the pattern (e.g., "Observer Pattern" vs "Prop Drilling").
3.  **Safety:** Check for breaking changes or schema migrations.
4.  **Implementation:** Output the minimal necessary code.

## 🚫 Negative Constraints
- DO NOT remove existing comments unless obsolete.
- DO NOT change architecture patterns without explicit instruction.
- DO NOT summarize code that hasn't changed (use `// ... existing code`).