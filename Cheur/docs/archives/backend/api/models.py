"""Pydantic models for API request/response validation"""
from pydantic import BaseModel, HttpUrl
from typing import Optional, List

class ProjectCreateRequest(BaseModel):
    project_name: str
    briefing: str
    ref_url: str
    model: str = "claude-sonnet-4-5-20250929"
    api_key: Optional[str] = None

class ProjectCreateResponse(BaseModel):
    project_id: str
    status: str

class AnalyzeRequest(BaseModel):
    pass

class AnalyzeResponse(BaseModel):
    task_id: str
    ws_url: str

class CompetitorResult(BaseModel):
    name: str
    url: str
    colors: List[str]
    fonts: List[str]
    images: List[str]
    briefing_path: str
    briefing: Optional[str] = None

class ProjectResultsResponse(BaseModel):
    industry: dict
    competitors: List[CompetitorResult]
    base_path: str
    audit_path: str

class ProgressMessage(BaseModel):
    level: str
    message: str
    timestamp: str
