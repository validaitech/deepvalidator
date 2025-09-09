from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ProjectBase(BaseModel):
    name: str = Field(..., examples=["demo"])
    description: Optional[str] = Field(None, examples=["demo project"])
    project_type: str = Field(..., examples=["starting"])
    settings: Dict[str, Any] = Field(default_factory=dict, examples=[{}])

class ProjectCreate(ProjectBase):
    # request body
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "demo",
                "description": "demo project",
                "project_type": "starting",
                "settings": {}
            }
        }
    )

class ProjectUpdate(BaseModel):
    # All fields optional for PATCH/PUT
    name: Optional[str] = None
    description: Optional[str] = None
    project_type: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "updated project",
                "description": "updated description",
                "project_type": "production",
                "settings": {"param": "value"}
            }
        }
    )

class ProjectRead(ProjectBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "demo",
                "description": "demo project",
                "project_type": "starting",
                "settings": {},
                "id": 1,
                "created_at": "2025-09-08T20:00:11.448Z",
                "updated_at": None
            }
        }
    )

# For responses, reuse ProjectRead
ProjectResponse = ProjectRead
