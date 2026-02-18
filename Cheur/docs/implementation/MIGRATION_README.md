# Brand Scouter - React + FastAPI Migration

This document describes the new React + FastAPI architecture and how to run the application.

## Architecture Overview

The application has been split into two parts:

### Backend (FastAPI)
- **Location:** `backend/`
- **Technology:** FastAPI + Python 3.9+
- **Purpose:** REST API + WebSocket server for brand analysis
- **Port:** 8000

### Frontend (React)
- **Location:** `frontend/`
- **Technology:** React + TypeScript + Vite
- **Purpose:** Modern web UI with real-time progress updates
- **Port:** 5173

## Setup Instructions

### Backend Setup

1. Create and activate virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

4. Start the backend server:
```bash
python main.py
# Or use uvicorn directly:
uvicorn main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Frontend Setup

1. Install Node.js dependencies:
```bash
cd frontend
npm install
```

2. Start the development server:
```bash
npm run dev
```

The frontend will be available at: http://localhost:5173

## Usage

1. Start both backend and frontend servers (in separate terminals)
2. Open http://localhost:5173 in your browser
3. Fill in the form:
   - **Project Name:** Any descriptive name
   - **Reference URL:** Your company website or reference site
   - **Briefing:** Describe your brand, market, and goals
   - **Claude Model:** Select AI model (default: Claude Sonnet 4.5)
   - **API Key:** Optional (leave empty to use default key)
4. Click "Start Scan"
5. Watch real-time progress updates
6. View competitor analysis results in tabs

## Key Features

### Real-Time Progress Updates
- WebSocket connection shows live progress
- See each step of the analysis as it happens
- No page refresh needed

### Competitor Analysis Tabs
- Each competitor gets a dedicated tab
- View colors, fonts, images, and strategic briefings
- Easy navigation between competitors

### Dark Mode
- Toggle between light and dark themes
- Persists during session

### Modern UI
- Built with Tailwind CSS
- Responsive design
- Accessible components with Headless UI

## API Endpoints

### POST /api/projects/create
Create a new project
```json
{
  "project_name": "My Brand",
  "briefing": "...",
  "ref_url": "https://example.com",
  "model": "claude-sonnet-4-5-20250929",
  "api_key": null
}
```

### POST /api/projects/{project_id}/analyze
Start analysis (returns task_id for WebSocket)

### GET /api/projects/{project_id}/results
Get analysis results

### WS /ws/{task_id}
WebSocket endpoint for real-time progress updates

## Project Structure

```
backend/
├── main.py                  # FastAPI app entry point
├── api/
│   ├── routes/
│   │   ├── projects.py      # Project endpoints
│   │   └── websocket.py     # WebSocket endpoint
│   └── models.py            # Pydantic models
├── core/
│   ├── brand_scouter.py     # Core logic (from original)
│   └── design_config.py     # Design config (from original)
└── services/
    ├── session_manager.py   # Session storage
    └── progress_tracker.py  # Progress broadcasting

frontend/
├── src/
│   ├── components/
│   │   ├── Sidebar.tsx          # Input form
│   │   ├── ProgressStatus.tsx   # Progress display
│   │   └── CompetitorTab.tsx    # Results display
│   ├── pages/
│   │   ├── HomePage.tsx         # Main page
│   │   └── ResultsPage.tsx      # Results page
│   ├── context/
│   │   └── ProjectContext.tsx   # Global state
│   ├── hooks/
│   │   └── useWebSocket.ts      # WebSocket hook
│   └── App.tsx                  # App root
```

## Changes from Original

### What Changed
- UI layer completely rewritten in React
- Added REST API with FastAPI
- Added WebSocket for real-time updates
- Separated concerns (UI vs. logic)

### What Stayed the Same
- Core BrandScouter logic (~90% unchanged)
- Web scraping with Playwright
- Claude AI integration
- Project folder structure
- Design asset extraction algorithms

### Key Modifications to BrandScouter
- Added `on_progress` callback parameter to `__init__`
- Modified `log()` method to broadcast progress
- Added `get_results()` method for API responses

## Troubleshooting

### Backend Issues

**Error: "Port 8000 already in use"**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

**Error: "Module not found"**
```bash
# Make sure you're in the backend directory
cd backend
pip install -r requirements.txt
```

### Frontend Issues

**Error: "Cannot connect to backend"**
- Ensure backend is running on port 8000
- Check CORS settings in `backend/main.py`

**Error: "WebSocket connection failed"**
- Backend must be running
- Check browser console for detailed error

### General Issues

**Playwright browser not installed**
```bash
playwright install chromium
```

**API key errors**
- Verify API key in `backend/core/design_config.py`
- Or provide your own key in the UI

## Future Enhancements

- [ ] Redis for session storage (replace in-memory dict)
- [ ] Database for persistent storage
- [ ] User authentication
- [ ] Docker deployment
- [ ] Brand universe visualization in React
- [ ] Image comparison view
- [ ] Export results as PDF
- [ ] Collaborative features

## Development

### Running Tests
```bash
# Backend (TODO)
cd backend
pytest

# Frontend (TODO)
cd frontend
npm test
```

### Building for Production
```bash
# Frontend
cd frontend
npm run build

# Backend
# Use gunicorn or similar ASGI server
gunicorn -k uvicorn.workers.UvicornWorker main:app
```

## License

Same as original Brand Scouter project.
