"""API routes for project management and analysis"""
from fastapi import APIRouter, BackgroundTasks, HTTPException
from starlette.concurrency import run_in_threadpool
import uuid
import asyncio
from pathlib import Path

from api.models import (
    ProjectCreateRequest,
    ProjectCreateResponse,
    AnalyzeResponse,
    ProjectResultsResponse,
    CompetitorResult
)
from services.session_manager import session_manager
from services.progress_tracker import get_tracker
from core.brand_scouter import BrandScouter

router = APIRouter(prefix="/api/projects")

@router.post("/create", response_model=ProjectCreateResponse)
async def create_project(request: ProjectCreateRequest):
    """Initialize project and return project_id"""
    project_id = str(uuid.uuid4())

    # Debug: Log received data
    print(f"[DEBUG] Creating project:")
    print(f"  - Name: {request.project_name}")
    print(f"  - URL: {request.ref_url}")
    print(f"  - Briefing (first 100 chars): {request.briefing[:100]}...")
    print(f"  - Model: {request.model}")

    # Store config in session
    session_manager.create_session(project_id, {
        "project_name": request.project_name,
        "briefing": request.briefing,
        "ref_url": request.ref_url,
        "model": request.model,
        "api_key": request.api_key
    })

    return ProjectCreateResponse(project_id=project_id, status="initialized")

@router.post("/{project_id}/analyze", response_model=AnalyzeResponse)
async def start_analysis(project_id: str, background_tasks: BackgroundTasks):
    """Start async analysis with WebSocket progress updates"""
    if not session_manager.session_exists(project_id):
        raise HTTPException(status_code=404, detail="Project not found")

    task_id = str(uuid.uuid4())

    # Run in background (non-blocking)
    background_tasks.add_task(run_analysis_task, project_id, task_id)

    return AnalyzeResponse(task_id=task_id, ws_url=f"/ws/{task_id}")

async def run_analysis_task(project_id: str, task_id: str):
    """Execute BrandScouter pipeline with progress tracking"""
    try:
        config = session_manager.get_session(project_id)
        tracker = get_tracker(task_id)

        # Get the event loop before entering thread pool
        loop = asyncio.get_event_loop()

        # Progress callback that broadcasts to WebSocket
        def progress_callback(msg: dict):
            """Sync callback that schedules async broadcast"""
            # Schedule coroutine in the main event loop from thread
            try:
                asyncio.run_coroutine_threadsafe(tracker.broadcast(msg), loop)
            except Exception as e:
                print(f"Error broadcasting message: {e}")

        # Create scouter with progress callback
        scouter = BrandScouter(
            project_name=config["project_name"],
            client_briefing=config["briefing"],
            ref_url=config["ref_url"],
            api_key=config.get("api_key"),
            model=config["model"],
            on_progress=progress_callback
        )

        # Run sync BrandScouter in thread pool (Playwright is sync)
        await run_in_threadpool(scouter.initialize_project)
        await run_in_threadpool(scouter.analyze_market_environment)

        # Process each competitor
        for comp in scouter.competitors:
            await run_in_threadpool(scouter.extract_design_assets, comp)
            await run_in_threadpool(scouter.create_strategic_briefing, comp["name"])

        await run_in_threadpool(scouter.create_audit_report)

        # Remove callback before pickling (local functions can't be pickled)
        scouter.on_progress = None

        # Save results to session
        session_manager.save_scouter(project_id, scouter)
        await tracker.broadcast({"level": "SUCCESS", "message": "✓ Fertig!", "timestamp": ""})

    except Exception as e:
        await tracker.broadcast({
            "level": "ERROR",
            "message": f"Error during analysis: {str(e)}",
            "timestamp": ""
        })
        raise

@router.get("/{project_id}/results", response_model=ProjectResultsResponse)
async def get_results(project_id: str):
    """Return all competitor data and visualizations"""
    scouter = session_manager.get_scouter(project_id)
    if not scouter:
        raise HTTPException(status_code=404, detail="Project not found or analysis not complete")

    results = scouter.get_results()

    # Read briefing markdown files
    for comp in results["competitors"]:
        briefing_path = Path(comp["briefing_path"])
        if briefing_path.exists():
            comp["briefing"] = briefing_path.read_text(encoding="utf-8")
        else:
            comp["briefing"] = "Briefing not yet generated."

    return ProjectResultsResponse(**results)
