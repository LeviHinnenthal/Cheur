# Brand Scouter - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Python 3.9+ installed
- Node.js 16+ installed
- Git (optional)

## Installation

### 1. Install Backend Dependencies

```bash
# Navigate to project directory
cd "C:\Users\roldenettel\Desktop\Python Projekte\Cheur"

# Activate virtual environment (if not already)
venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium

cd ..
```

### 2. Install Frontend Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install Node modules
npm install

cd ..
```

## Running the Application

### Option 1: One-Click Start (Windows)

Double-click `start-dev.bat` in the project root directory.

This will automatically:
1. Start the backend server (port 8000)
2. Start the frontend server (port 5173)
3. Open separate terminal windows for each

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
..\venv\Scripts\activate
python main.py
```

Wait for: `Uvicorn running on http://0.0.0.0:8000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Wait for: `Local: http://localhost:5173/`

## Using the Application

1. Open your browser to http://localhost:5173

2. Fill in the form in the left sidebar:
   - **Project Name**: e.g., "My Fashion Brand"
   - **Reference URL**: Your website or a competitor's site
   - **Briefing**: Describe your brand, target market, and goals
   - **Model**: Select Claude model (keep default for best results)
   - **API Key**: Leave empty to use default

3. Click **"Start Scan"**

4. Watch real-time progress updates in the main area

5. When complete, you'll automatically navigate to the results page

6. View competitor analysis in tabs:
   - Colors extracted from their websites
   - Fonts used in their branding
   - Visual assets (images)
   - AI-generated strategic briefing

## Example Briefing

Here's a sample briefing to get started:

```
Project: Luxury Skincare Brand Launch

Target Market:
- Women and men aged 25-45
- Urban professionals
- Conscious consumers who value sustainability
- Willing to pay premium for quality

Brand Values:
- Clean, science-backed formulations
- Sustainable packaging
- Minimal but elegant design
- Transparency in ingredients

Reference URL: https://theordinary.com

Goal: Analyze 5 competitors in the clean beauty space to understand:
- Color palette trends (earthy vs. clinical)
- Typography choices (modern vs. classic)
- Visual identity patterns
- Differentiation opportunities
```

## Troubleshooting

### Backend won't start

**Error:** "Port 8000 already in use"
```bash
# Find and kill process on Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Error:** "Module not found"
```bash
cd backend
pip install -r requirements.txt
```

### Frontend won't start

**Error:** "Port 5173 already in use"
```bash
# Kill Node process
taskkill /IM node.exe /F
```

**Error:** "Cannot find module"
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### WebSocket connection failed

1. Ensure backend is running (check http://localhost:8000/health)
2. Check browser console for detailed error
3. Try refreshing the page

### No competitors found

1. Verify the reference URL is accessible
2. Check backend terminal for error messages
3. Some websites block scraping - try a different URL
4. Ensure you have internet connection

## Next Steps

- Read `MIGRATION_README.md` for detailed architecture
- Check `IMPLEMENTATION_SUMMARY.md` for technical details
- Visit http://localhost:8000/docs for API documentation

## Support

If you encounter issues:
1. Check the terminal output for error messages
2. Review the troubleshooting section above
3. Check browser console (F12) for frontend errors
4. Verify all dependencies are installed correctly

## Stopping the Application

### If using start-dev.bat:
Close the terminal windows for backend and frontend

### If running manually:
Press `Ctrl+C` in each terminal window

---

**Enjoy analyzing competitor brands with AI! 🎨**
