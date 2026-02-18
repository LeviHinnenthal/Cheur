"""In-memory session management for MVP"""
from typing import Dict
import pickle

class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, dict] = {}

    def create_session(self, project_id: str, config: dict):
        """Create new project session"""
        self.sessions[project_id] = {"config": config}

    def get_session(self, project_id: str) -> dict:
        """Get project configuration"""
        if project_id not in self.sessions:
            raise ValueError(f"Project {project_id} not found")
        return self.sessions[project_id]["config"]

    def save_scouter(self, project_id: str, scouter):
        """Persist BrandScouter instance (in-memory for MVP)"""
        if project_id not in self.sessions:
            raise ValueError(f"Project {project_id} not found")
        self.sessions[project_id]["scouter"] = pickle.dumps(scouter)

    def get_scouter(self, project_id: str):
        """Retrieve BrandScouter instance"""
        if project_id not in self.sessions:
            return None
        state = self.sessions.get(project_id, {}).get("scouter")
        return pickle.loads(state) if state else None

    def session_exists(self, project_id: str) -> bool:
        """Check if session exists"""
        return project_id in self.sessions

# Global instance
session_manager = SessionManager()
