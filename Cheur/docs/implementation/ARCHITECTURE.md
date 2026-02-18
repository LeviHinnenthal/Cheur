# Brand Scouter v2.0 - System Architecture

## High-Level Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                         User's Browser                            │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                     React Application                       │  │
│  │  (http://localhost:5173)                                    │  │
│  │                                                             │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐  │  │
│  │  │  Sidebar    │  │  Progress    │  │  Results Page   │  │  │
│  │  │  Component  │  │  Status      │  │  (Tabs)         │  │  │
│  │  └─────────────┘  └──────────────┘  └─────────────────┘  │  │
│  │         │                │                   │             │  │
│  │         └────────────────┴───────────────────┘             │  │
│  │                          │                                  │  │
│  │               ┌──────────┴──────────┐                      │  │
│  │               │  ProjectContext     │                      │  │
│  │               │  (Global State)     │                      │  │
│  │               └──────────┬──────────┘                      │  │
│  └──────────────────────────┼─────────────────────────────────┘  │
└─────────────────────────────┼────────────────────────────────────┘
                              │
            ┌─────────────────┼─────────────────┐
            │                 │                 │
            │         HTTP    │  WebSocket      │
            │         POST    │  (Real-time)    │
            │         GET     │                 │
            │                 │                 │
┌───────────▼─────────────────▼─────────────────▼──────────────────┐
│                    FastAPI Backend                                │
│            (http://localhost:8000)                                │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                      main.py                                │  │
│  │  ┌──────────────┐           ┌─────────────────────────┐   │  │
│  │  │ CORS Config  │           │  Static File Serving    │   │  │
│  │  └──────────────┘           └─────────────────────────┘   │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  API Routes                               │   │
│  │  ┌──────────────────────────────────────────────────┐    │   │
│  │  │  POST /api/projects/create                       │    │   │
│  │  │    → Create project session                      │    │   │
│  │  ├──────────────────────────────────────────────────┤    │   │
│  │  │  POST /api/projects/{id}/analyze                 │    │   │
│  │  │    → Start background analysis task              │    │   │
│  │  ├──────────────────────────────────────────────────┤    │   │
│  │  │  GET /api/projects/{id}/results                  │    │   │
│  │  │    → Return competitor data                      │    │   │
│  │  ├──────────────────────────────────────────────────┤    │   │
│  │  │  WS /ws/{task_id}                                │    │   │
│  │  │    → Real-time progress broadcasting             │    │   │
│  │  └──────────────────────────────────────────────────┘    │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   Services Layer                          │   │
│  │  ┌────────────────────┐  ┌──────────────────────────┐   │   │
│  │  │ SessionManager     │  │  ProgressTracker         │   │   │
│  │  │ - Store config     │  │  - WebSocket connections │   │   │
│  │  │ - Persist scouter  │  │  - Broadcast messages    │   │   │
│  │  └────────────────────┘  └──────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   Core Logic Layer                        │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │              BrandScouter Class                     │  │   │
│  │  │  ┌──────────────────────────────────────────────┐  │  │   │
│  │  │  │  1. analyze_market_environment()             │  │  │   │
│  │  │  │     - AI identifies industry & competitors   │  │  │   │
│  │  │  ├──────────────────────────────────────────────┤  │  │   │
│  │  │  │  2. extract_design_assets()                  │  │  │   │
│  │  │  │     - Playwright scrapes websites            │  │  │   │
│  │  │  │     - Extracts colors, fonts, images         │  │  │   │
│  │  │  ├──────────────────────────────────────────────┤  │  │   │
│  │  │  │  3. create_strategic_briefing()              │  │  │   │
│  │  │  │     - AI generates brand analysis            │  │  │   │
│  │  │  ├──────────────────────────────────────────────┤  │  │   │
│  │  │  │  4. create_audit_report()                    │  │  │   │
│  │  │  │     - Generates markdown report              │  │  │   │
│  │  │  └──────────────────────────────────────────────┘  │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
└───────────────────────────┬───────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
   ┌──────────────┐  ┌───────────┐  ┌─────────────┐
   │  Playwright  │  │ Claude AI │  │ Scikit-learn│
   │  (Chromium)  │  │    API    │  │  (KMeans)   │
   └──────────────┘  └───────────┘  └─────────────┘
          │                 │               │
          ▼                 ▼               ▼
   ┌──────────────┐  ┌───────────┐  ┌─────────────┐
   │  Target      │  │ Anthropic │  │  Color      │
   │  Websites    │  │  Servers  │  │  Clustering │
   └──────────────┘  └───────────┘  └─────────────┘
```

## Data Flow Sequence

### 1. Project Creation Flow

```
User Input (Form)
    │
    ├─ Project Name: "Luxury Skincare"
    ├─ Briefing: "Analyze clean beauty brands..."
    ├─ Reference URL: https://theordinary.com
    └─ Model: claude-sonnet-4-5-20250929
    │
    ▼
[Frontend] actions.startScan()
    │
    ├─ POST /api/projects/create
    │    {
    │      project_name: "...",
    │      briefing: "...",
    │      ref_url: "...",
    │      model: "..."
    │    }
    │
    ▼
[Backend] create_project()
    │
    ├─ Generate project_id (UUID)
    ├─ Store in SessionManager
    └─ Return project_id
    │
    ▼
[Frontend] Receives project_id
    │
    └─ POST /api/projects/{project_id}/analyze
    │
    ▼
[Backend] start_analysis()
    │
    ├─ Generate task_id (UUID)
    ├─ Start background_task
    └─ Return task_id + ws_url
    │
    ▼
[Frontend] Connects to WebSocket
    │
    └─ WS /ws/{task_id}
```

### 2. Analysis Execution Flow

```
[Backend] run_analysis_task()
    │
    ├─ Create BrandScouter instance
    │    │
    │    └─ on_progress callback → ProgressTracker
    │
    ├─ Step 1: initialize_project()
    │    │
    │    ├─ Create folder structure
    │    │    projects/{ProjectName}_{timestamp}/
    │    │       └── data/
    │    │
    │    └─ Progress: "✓ Project initialized"
    │
    ├─ Step 2: analyze_market_environment()
    │    │
    │    ├─ Call Claude AI with briefing
    │    ├─ Extract industry info
    │    ├─ Identify 5 competitors
    │    │
    │    └─ Progress: "✓ Found 5 competitors"
    │
    ├─ Step 3: For each competitor
    │    │
    │    ├─ extract_design_assets()
    │    │    │
    │    │    ├─ Launch Playwright browser
    │    │    ├─ Navigate to competitor website
    │    │    ├─ Extract colors from CSS
    │    │    │    │
    │    │    │    ├─ Computed styles
    │    │    │    ├─ CSS variables
    │    │    │    └─ Filter near-black/white
    │    │    │
    │    │    ├─ Extract fonts from elements
    │    │    ├─ Download images (max 20)
    │    │    │
    │    │    └─ Progress: "✓ Extracted assets for {name}"
    │    │
    │    └─ create_strategic_briefing()
    │         │
    │         ├─ Call Claude AI with:
    │         │    - Competitor data
    │         │    - Colors & fonts
    │         │    - Your briefing
    │         │
    │         ├─ AI analyzes:
    │         │    - Brand character
    │         │    - Visual strategy
    │         │    - Differentiation opportunities
    │         │
    │         ├─ Save briefing.md
    │         │
    │         └─ Progress: "✓ Briefing for {name}"
    │
    ├─ Step 4: create_audit_report()
    │    │
    │    ├─ Generate system_audit.md
    │    ├─ Include metrics table
    │    │
    │    └─ Progress: "✓ Audit report created"
    │
    └─ Complete
         │
         ├─ Save to SessionManager
         └─ Progress: "✓ Fertig!"
```

### 3. Results Retrieval Flow

```
[Frontend] Detects completion
    │
    ├─ WebSocket receives: {level: "SUCCESS", message: "✓ Fertig!"}
    ├─ actions.setIsProcessing(false)
    │
    ▼
[Frontend] Auto-navigate to /results/{project_id}
    │
    └─ GET /api/projects/{project_id}/results
    │
    ▼
[Backend] get_results()
    │
    ├─ Retrieve from SessionManager
    ├─ Load scouter instance
    ├─ Call scouter.get_results()
    │    │
    │    └─ Return: {
    │          industry: {...},
    │          competitors: [
    │            {
    │              name: "...",
    │              colors: [...],
    │              fonts: [...],
    │              images: [...],
    │              briefing_path: "..."
    │            }
    │          ]
    │        }
    │
    ├─ Read briefing.md files
    ├─ Attach to competitor objects
    │
    └─ Return JSON response
    │
    ▼
[Frontend] ResultsPage renders
    │
    ├─ Create tabs for each competitor
    ├─ Display colors (grid of circles)
    ├─ Display fonts (badges)
    ├─ Display images (gallery)
    └─ Render briefing (markdown → HTML)
```

## Component Communication

### Frontend State Management

```
ProjectContext (Global State)
    │
    ├─ state: {
    │    projectId: string | null
    │    taskId: string | null
    │    briefing: string
    │    darkMode: boolean
    │    isProcessing: boolean
    │  }
    │
    └─ actions: {
         setBriefing(text)
         startScan(config)
         toggleDarkMode()
         setIsProcessing(bool)
       }
    │
    ├─ Used by:
    │    ├─ Sidebar (input form)
    │    ├─ ProgressStatus (display)
    │    ├─ HomePage (navigation)
    │    └─ ResultsPage (theme)
```

### Backend Session Management

```
SessionManager (In-Memory Dict)
    │
    ├─ sessions: {
    │    [project_id]: {
    │      config: {
    │        project_name: "..."
    │        briefing: "..."
    │        ref_url: "..."
    │        model: "..."
    │        api_key: "..."
    │      },
    │      scouter: <pickled BrandScouter instance>
    │    }
    │  }
    │
    └─ Methods:
         create_session(project_id, config)
         get_session(project_id) → config
         save_scouter(project_id, scouter)
         get_scouter(project_id) → scouter
```

### WebSocket Progress Broadcasting

```
ProgressTracker
    │
    ├─ trackers: {
    │    [task_id]: {
    │      connections: [WebSocket, ...],
    │      message_history: [
    │        {level: "INFO", message: "...", timestamp: "..."},
    │        ...
    │      ],
    │      is_complete: false
    │    }
    │  }
    │
    └─ Flow:
         1. Client connects to /ws/{task_id}
         2. Tracker sends message_history
         3. Background task calls broadcast(msg)
         4. Tracker sends to all connections
         5. Frontend updates UI with messages
```

## File System Structure

```
projects/
  └── LuxurySkincare_20240115_1430/
       ├── data/
       │    ├── TheOrdinary/
       │    │    ├── images/
       │    │    │    ├── asset_0.png
       │    │    │    ├── asset_1.png
       │    │    │    └── ...
       │    │    └── briefing.md
       │    │
       │    ├── Glossier/
       │    │    ├── images/
       │    │    └── briefing.md
       │    │
       │    └── ... (3 more competitors)
       │
       └── system_audit.md
```

## Technology Stack Details

### Frontend Stack

```
React Application
    │
    ├─ Build Tool: Vite
    │    └─ Fast HMR, ES modules
    │
    ├─ Routing: React Router v6
    │    └─ Client-side navigation
    │
    ├─ State: Context API
    │    └─ Global state without Redux
    │
    ├─ Data Fetching: TanStack Query
    │    └─ Caching, retry logic
    │
    ├─ HTTP Client: Axios
    │    └─ Promise-based requests
    │
    ├─ Styling: Tailwind CSS
    │    └─ Utility-first, dark mode
    │
    ├─ Components: Headless UI
    │    └─ Accessible tabs, dialogs
    │
    └─ Language: TypeScript
         └─ Type safety, intellisense
```

### Backend Stack

```
FastAPI Application
    │
    ├─ Server: Uvicorn
    │    └─ ASGI server with WebSocket
    │
    ├─ Validation: Pydantic
    │    └─ Request/response models
    │
    ├─ Web Scraping: Playwright
    │    ├─ Chromium browser
    │    ├─ JavaScript execution
    │    └─ Anti-detection features
    │
    ├─ AI: Anthropic Claude
    │    ├─ REST API calls
    │    ├─ Claude 4.5 Sonnet
    │    └─ JSON mode for structured data
    │
    ├─ Color Analysis: Scikit-learn
    │    ├─ KMeans clustering
    │    └─ HSV color space
    │
    └─ Language: Python 3.9+
         └─ Async/await support
```

## Security Considerations

### Current Implementation (MVP)

```
Security Layer
    │
    ├─ CORS
    │    └─ Allows: localhost:5173, localhost:3000
    │
    ├─ Input Validation
    │    └─ Pydantic models
    │
    ├─ API Keys
    │    └─ Passed in request (not secure)
    │
    └─ Sessions
         └─ In-memory (ephemeral)
```

### Production Requirements

```
Security Hardening
    │
    ├─ HTTPS/TLS
    │    └─ SSL certificates
    │
    ├─ Authentication
    │    ├─ JWT tokens
    │    └─ OAuth 2.0
    │
    ├─ Rate Limiting
    │    └─ Per user/IP
    │
    ├─ API Key Management
    │    └─ Environment variables
    │
    ├─ Input Sanitization
    │    └─ XSS prevention
    │
    └─ Database Encryption
         └─ At-rest encryption
```

## Performance Characteristics

### Response Times (Typical)

```
Operation                          Time
──────────────────────────────────────────
POST /api/projects/create         < 50ms
POST /api/projects/{id}/analyze   < 100ms (start only)
Full Analysis (5 competitors)     2-5 minutes
GET /api/projects/{id}/results    < 200ms
WebSocket message latency         < 50ms
```

### Resource Usage

```
Component          Memory    CPU      Disk
─────────────────────────────────────────────
Frontend           50MB      Low      2MB
Backend (idle)     100MB     Low      -
Backend (running)  500MB     Medium   50-100MB/project
Playwright         200MB     High     -
Total (active)     850MB     Medium   100MB
```

## Scalability Considerations

### Current Limitations

```
Bottleneck              Limit           Solution
────────────────────────────────────────────────────────
In-memory sessions      Server RAM      → Redis
Single server           1 instance      → Load balancer
Playwright instances    CPU cores       → Queue system
Concurrent analyses     ~5              → Worker pool
```

### Scaling Strategy

```
Stage 1 (MVP)
    Single server
    In-memory sessions
    Direct Playwright

Stage 2 (Production)
    Redis for sessions
    PostgreSQL for data
    Task queue (Celery)

Stage 3 (Scale)
    Load balancer
    Multiple workers
    Cloud storage (S3)
    CDN for images
```

---

This architecture provides a solid foundation for building a production-ready brand analysis platform while maintaining simplicity for MVP deployment.
