# Brand Scouter v2.0 - React + FastAPI Edition

**Automated brand research tool powered by Claude AI** - Now with modern web architecture!

## What's New in v2.0

- **Modern React UI** with real-time progress updates
- **FastAPI Backend** with REST API and WebSocket support
- **Dark Mode** support
- **Responsive Design** with Tailwind CSS
- **Better Performance** with asynchronous processing
- **Maintainable Codebase** with clear separation of concerns

## Quick Links

- **[Quick Start Guide](QUICKSTART.md)** - Get running in 5 minutes
- **[Migration Guide](MIGRATION_README.md)** - Detailed architecture docs
- **[Implementation Summary](IMPLEMENTATION_SUMMARY.md)** - Technical details
- **[Original Streamlit Version](brand_scouter.py)** - Still available!

## What Does It Do?

Brand Scouter analyzes competitor brands in your market by:

1. **Identifying 5 Competitors** - AI finds relevant brands in your industry
2. **Scraping Websites** - Extracts colors, fonts, and images
3. **Generating Insights** - AI creates strategic brand briefings
4. **Visualizing Results** - Interactive tabs for easy exploration

## Installation

### Prerequisites

- Python 3.9+
- Node.js 16+
- 2GB free RAM
- Internet connection

### Setup Steps

1. **Install Backend Dependencies**
```bash
cd backend
pip install -r requirements.txt
playwright install chromium
```

2. **Install Frontend Dependencies**
```bash
cd frontend
npm install
```

3. **Verify Setup**
```bash
# Windows
verify-setup.bat

# Or manually
python test-setup.py
```

## Running the Application

### One-Click Start (Windows)
```batch
start-dev.bat
```

### Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Then open http://localhost:5173

## Usage Example

1. Fill in the form:
   - Project Name: "Luxury Skincare Brand"
   - Reference URL: https://theordinary.com
   - Briefing: "Analyze clean beauty brands targeting millennials..."

2. Click "Start Scan"

3. Watch real-time progress:
   - Market analysis
   - Competitor identification
   - Website scraping
   - AI briefing generation

4. View results in tabs:
   - **Colors** - Brand color palettes
   - **Fonts** - Typography choices
   - **Images** - Visual assets
   - **Briefing** - Strategic analysis

## Architecture

```
┌─────────────┐      HTTP/WS      ┌──────────────┐
│   React     │ ←─────────────→   │   FastAPI    │
│  Frontend   │   (Port 5173)     │   Backend    │
│             │                    │  (Port 8000) │
└─────────────┘                    └──────────────┘
      │                                   │
      │                                   ├─→ BrandScouter
      │                                   ├─→ Playwright
      │                                   └─→ Claude AI
      │
   Browser
```

### Key Technologies

**Frontend:**
- React 18 + TypeScript
- Vite (build tool)
- Tailwind CSS
- React Router
- TanStack Query
- WebSockets

**Backend:**
- FastAPI
- Uvicorn (ASGI server)
- Playwright (web scraping)
- Claude AI (Anthropic API)
- Scikit-learn (color analysis)

## API Documentation

Once running, visit http://localhost:8000/docs for interactive API docs.

### Main Endpoints

- `POST /api/projects/create` - Create new project
- `POST /api/projects/{id}/analyze` - Start analysis
- `GET /api/projects/{id}/results` - Get results
- `WS /ws/{task_id}` - Real-time progress updates

## Project Structure

```
Brand Scouter/
├── backend/
│   ├── main.py                  # FastAPI app
│   ├── api/
│   │   ├── routes/              # API endpoints
│   │   └── models.py            # Request/response models
│   ├── core/
│   │   ├── brand_scouter.py     # Core logic
│   │   └── design_config.py     # Configuration
│   └── services/
│       ├── session_manager.py   # Session storage
│       └── progress_tracker.py  # WebSocket broadcasting
│
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── context/             # State management
│   │   └── hooks/               # Custom hooks
│   └── package.json
│
├── projects/                     # Generated analyses
├── start-dev.bat                 # Launch script
├── verify-setup.bat              # Verification script
└── README_v2.md                  # This file
```

## Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Module Not Found**
```bash
# Reinstall dependencies
cd backend
pip install -r requirements.txt
```

**WebSocket Not Connecting**
1. Ensure backend is running
2. Check http://localhost:8000/health
3. Clear browser cache

**No Competitors Found**
- Verify URL is accessible
- Try a different reference URL
- Check internet connection

### Getting Help

1. Check terminal/console for errors
2. Review troubleshooting section in [QUICKSTART.md](QUICKSTART.md)
3. Verify setup with `verify-setup.bat`

## Features

### Current Features (v2.0)
- ✅ Real-time progress updates via WebSocket
- ✅ Modern React UI with responsive design
- ✅ Dark mode support
- ✅ Competitor color palette extraction
- ✅ Font analysis
- ✅ Image scraping (20 per competitor)
- ✅ AI-generated strategic briefings
- ✅ Interactive results tabs
- ✅ REST API with auto-docs

### Planned Features
- [ ] Brand universe visualization (React version)
- [ ] User authentication
- [ ] Project history and comparison
- [ ] Export to PDF
- [ ] Share via link
- [ ] Database persistence
- [ ] Docker deployment

## Comparison: v1 (Streamlit) vs v2 (React)

| Feature | v1 (Streamlit) | v2 (React + FastAPI) |
|---------|----------------|----------------------|
| UI Framework | Streamlit | React + Tailwind |
| Real-time Updates | Blocking | WebSocket |
| API | None | REST + WebSocket |
| Dark Mode | Yes | Yes |
| Mobile Support | Limited | Responsive |
| Customization | Limited | Highly customizable |
| Performance | Good | Excellent |
| Architecture | Monolithic | Microservices-ready |

## Development

### Running in Dev Mode

Both servers support hot-reload:

**Backend (FastAPI):**
```bash
cd backend
uvicorn main:app --reload
```

**Frontend (React):**
```bash
cd frontend
npm run dev
```

### Building for Production

**Frontend:**
```bash
cd frontend
npm run build
```

Output in `frontend/dist/`

**Backend:**
Use a production ASGI server like gunicorn:
```bash
pip install gunicorn
gunicorn -k uvicorn.workers.UvicornWorker backend.main:app
```

## Performance

### Resource Usage (Typical Scan)
- **Memory:** 500MB - 1GB
- **CPU:** 2-4 cores recommended
- **Time:** 2-5 minutes for 5 competitors
- **Network:** ~10-50MB download

### Optimization Tips
1. Use Claude Haiku for faster responses
2. Reduce image count in scraper
3. Run on SSD for faster I/O
4. Close other applications during scan

## Security Notes

### Current Implementation (Dev/MVP)
- CORS enabled for localhost only
- No rate limiting
- In-memory session storage
- File system for data

### Production Requirements
- [ ] HTTPS/TLS encryption
- [ ] Secure API key storage
- [ ] Rate limiting
- [ ] Input validation
- [ ] Authentication system
- [ ] Database encryption

## License

Same as original Brand Scouter project.

## Credits

- **AI Model:** Anthropic Claude 4.5 Sonnet
- **Web Scraping:** Playwright
- **Color Analysis:** Scikit-learn
- **UI Framework:** React + Tailwind CSS
- **Backend:** FastAPI

## Version History

### v2.0.0 (2024-01-XX)
- Complete rewrite with React + FastAPI
- Added WebSocket support
- Modern UI with Tailwind CSS
- REST API with auto-documentation
- Real-time progress tracking

### v1.0.0 (2024-01-XX)
- Initial Streamlit version
- Core brand analysis features
- Color/font/image extraction
- AI briefing generation

---

**Built with ❤️ using Claude AI**

For detailed technical documentation, see:
- [MIGRATION_README.md](MIGRATION_README.md) - Architecture guide
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Technical details
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
