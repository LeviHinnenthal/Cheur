"""
Test Script for Loading State Animations
Phase 1.2: Pulse, Radar, Progress Indicators
"""

import streamlit as st
import time
from components.loading_states import pulse_loader, radar_scanner, progress_indicator
from design_config import get_theme_css

# Page config
st.set_page_config(
    page_title="Loading States Test",
    page_icon="⏳",
    layout="centered"
)

# Apply dark theme
st.markdown(get_theme_css(dark_mode=True), unsafe_allow_html=True)

# Header
st.title("⏳ Loading States Test")
st.markdown("**Phase 1.2**: Custom animated loaders for Brand Scouter")

st.divider()

# === TEST 1: PULSE LOADER ===
st.subheader("1️⃣ Pulse Loader (Quick Operations)")
st.markdown("""
**Use Case**: Quick operations under 5 seconds
- API validation
- Simple checks
- Fast file operations
""")

col1, col2 = st.columns(2)
with col1:
    duration1 = st.slider("Duration (seconds)", 1, 10, 3, key="pulse_duration")
with col2:
    show_submessage1 = st.checkbox("Show submessage", value=False, key="pulse_sub")

if st.button("▶ Test Pulse Loader", use_container_width=True):
    submessage = "Processing request..." if show_submessage1 else None
    with pulse_loader("Validating API key...", submessage=submessage):
        time.sleep(duration1)
    st.success(f"✅ Pulse loader completed ({duration1}s)")

st.divider()

# === TEST 2: RADAR SCANNER ===
st.subheader("2️⃣ Radar Scanner (Website Scraping)")
st.markdown("""
**Use Case**: Web scraping operations (5-30 seconds)
- Playwright navigation
- DOM parsing
- Image downloads
- Multi-competitor scanning
""")

col1, col2, col3 = st.columns(3)
with col1:
    total_items = st.number_input("Total items", 1, 10, 5, key="radar_total")
with col2:
    delay_per_item = st.slider("Delay per item (s)", 0.5, 3.0, 1.5, key="radar_delay")
with col3:
    show_counter = st.checkbox("Show counter", value=True, key="radar_counter")

if st.button("▶ Test Radar Scanner", use_container_width=True):
    for i in range(int(total_items)):
        current = i + 1 if show_counter else None
        total = int(total_items) if show_counter else None

        with radar_scanner(
            message=f"Scouting competitor website",
            submessage=f"Extracting design assets from site {current}...",
            current=current,
            total=total
        ):
            time.sleep(delay_per_item)

    st.success(f"✅ Radar scanner completed ({int(total_items)} items)")

st.divider()

# === TEST 3: PROGRESS INDICATOR ===
st.subheader("3️⃣ Progress Indicator (AI Analysis)")
st.markdown("""
**Use Case**: Long AI operations (10-60 seconds)
- Claude API calls
- Briefing generation
- Market analysis
- Strategic insights
""")

col1, col2, col3 = st.columns(3)
with col1:
    total_duration = st.slider("Total duration (s)", 5, 30, 15, key="progress_duration")
with col2:
    steps = st.number_input("Update steps", 10, 100, 50, key="progress_steps")
with col3:
    show_percentage = st.checkbox("Show percentage", value=True, key="progress_pct")

if st.button("▶ Test Progress Indicator", use_container_width=True):
    with progress_indicator(
        message="Analyzing brand strategy",
        submessage="Claude is processing competitive insights...",
        show_percentage=show_percentage,
        estimated_duration=total_duration
    ) as progress:
        step_delay = total_duration / steps
        for i in range(int(steps) + 1):
            progress_value = int((i / steps) * 100)
            progress.update(
                progress=progress_value,
                message="Analyzing brand strategy",
                submessage=f"Step {i}/{int(steps)}: Processing insights..."
            )
            time.sleep(step_delay)

    st.success(f"✅ Progress indicator completed ({total_duration}s)")

st.divider()

# === TEST 4: COMBINED WORKFLOW ===
st.subheader("4️⃣ Combined Workflow Simulation")
st.markdown("""
**Simulates a complete Brand Scouter analysis:**
1. Quick API validation (Pulse)
2. Scrape 3 competitors (Radar)
3. Generate AI briefing (Progress)
""")

if st.button("▶ Run Complete Workflow", type="primary", use_container_width=True):
    # Step 1: API Validation
    st.info("**Step 1/3**: API Validation")
    with pulse_loader("Validating Anthropic API key..."):
        time.sleep(2)
    st.success("✅ API validated")

    time.sleep(0.5)

    # Step 2: Scraping
    st.info("**Step 2/3**: Competitor Scanning")
    competitors = ["Stripe", "Shopify", "Square"]
    for i, comp in enumerate(competitors):
        with radar_scanner(
            message=f"Scouting {comp}",
            submessage="Extracting colors, fonts, and images...",
            current=i+1,
            total=len(competitors)
        ):
            time.sleep(2)
    st.success(f"✅ Scanned {len(competitors)} competitors")

    time.sleep(0.5)

    # Step 3: AI Analysis
    st.info("**Step 3/3**: AI Analysis")
    with progress_indicator(
        message="Generating strategic briefing",
        submessage="Claude is analyzing competitive positioning...",
        show_percentage=True,
        estimated_duration=8
    ) as progress:
        for i in range(101):
            progress.update(
                progress=i,
                submessage=f"Analyzing brand character and visual strategy..."
            )
            time.sleep(0.08)

    st.success("✅ Analysis complete!")
    st.balloons()

st.divider()

# === COMPARISON TABLE ===
st.subheader("📊 Loader Comparison")

comparison_data = {
    "Loader": ["Pulse", "Radar", "Progress"],
    "Use Case": ["Quick ops", "Web scraping", "AI analysis"],
    "Duration": ["<5s", "5-30s", "10-60s"],
    "Animation": ["Concentric rings", "Rotating sweep", "Circular progress"],
    "Progress": ["❌", "✅ (counter)", "✅ (percentage)"],
    "Messages": ["Static", "Dynamic", "Dynamic + %"]
}

st.table(comparison_data)

st.divider()

# === TIPS ===
st.subheader("💡 Usage Tips")

st.markdown("""
**Pulse Loader:**
```python
with pulse_loader("Validating..."):
    # Quick operation
    validate_api_key()
```

**Radar Scanner:**
```python
for i, competitor in enumerate(competitors):
    with radar_scanner("Scouting", current=i+1, total=len(competitors)):
        scrape_website(competitor)
```

**Progress Indicator:**
```python
with progress_indicator("Analyzing...", estimated_duration=20) as progress:
    for i in range(100):
        progress.update(i)
        do_work()
```
""")

st.divider()

# === CONFIGURATION ===
with st.expander("⚙️ Configuration & Customization"):
    st.markdown("""
    **Animation Speeds:**
    - Pulse: 1.5s per ring cycle
    - Radar: 3.0s per full sweep
    - Progress: Updates smooth with 0.5s transition

    **Customization:**
    Edit `assets/animations/loading_states.css` to adjust:
    - Colors (change `#1f6feb` and `#FF6B35`)
    - Animation speeds (change duration in `@keyframes`)
    - Sizes (change width/height values)

    **Message Rotation:**
    Edit `LOADING_MESSAGES` in `components/loading_states.py`:
    ```python
    LOADING_MESSAGES = {
        "scraping": ["Message 1", "Message 2", ...],
        "ai_analysis": ["Message 1", "Message 2", ...],
    }
    ```
    """)

# Footer
st.divider()
st.caption("Phase 1.2 Implementation - Brand Scouter Loading States")
st.caption("All animations use CSS for optimal 60fps performance")
