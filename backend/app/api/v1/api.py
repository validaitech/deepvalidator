from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.v1.endpoints import projects, testing
from app.core.database import get_db
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.core.logging import get_logger

api_router = APIRouter()

api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(testing.router, prefix="/testing", tags=["testing"]) 

logger = get_logger(__name__)

# ---- Reusable examples for docs ------------------------------------------------
PROJECT_EXAMPLE = {
    "id": 1,
    "name": "demo",
    "description": "demo project",
    "project_type": "starting",
    "settings": {},
    "created_at": "2025-09-08T20:00:11.448Z",
    "updated_at": None,
}

VALIDATION_422_EXAMPLE = {
    "detail": [
        {"loc": ["body", "name"], "msg": "field required", "type": "value_error.missing"}
    ]
}

NOT_FOUND_404_EXAMPLE = {"detail": "Project not found"}
SERVER_500_EXAMPLE = {"detail": "Failed to create project"}

# -----------------------------------------------------------------------------

@api_router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Project",
    responses={
        201: {
            "description": "Successful Response",
            "content": {"application/json": {"example": PROJECT_EXAMPLE}},
        },
        422: {
            "description": "Validation Error",
            "content": {"application/json": {"example": VALIDATION_422_EXAMPLE}},
        },
        500: {
            "description": "Server Error",
            "content": {"application/json": {"example": SERVER_500_EXAMPLE}},
        },
    },
)
async def create_project(
    project: ProjectCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new project"""
    try:
        db_project = Project(
            name=project.name,
            description=project.description,
            project_type=project.project_type,
            settings=project.settings or {},
        )
        db.add(db_project)
        await db.commit()
        await db.refresh(db_project)

        logger.info(f"Created new project: {project.name}")
        return db_project

    except Exception as e:
        logger.error(f"Failed to create project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project",
        )


@api_router.get(
    "/",
    response_model=List[ProjectResponse],
    summary="List Projects",
    responses={
        200: {
            "description": "Successful Response",
            "content": {
                "application/json": {
                    "example": [
                        PROJECT_EXAMPLE,
                        {**PROJECT_EXAMPLE, "id": 2, "name": "another"},
                    ]
                }
            },
        },
        500: {
            "description": "Server Error",
            "content": {"application/json": {"example": {"detail": "Failed to retrieve projects"}}},
        },
    },
)
async def list_projects(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """Get all projects"""
    try:
        result = await db.execute(
            select(Project).offset(skip).limit(limit).order_by(Project.created_at.desc())
        )
        projects = result.scalars().all()
        return projects

    except Exception as e:
        logger.error(f"Failed to list projects: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve projects",
        )


@api_router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get Project",
    responses={
        200: {"content": {"application/json": {"example": PROJECT_EXAMPLE}}},
        404: {"content": {"application/json": {"example": NOT_FOUND_404_EXAMPLE}}},
        500: {"content": {"application/json": {"example": {"detail": "Failed to retrieve project"}}}},
    },
)
async def get_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get project by ID"""
    try:
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
            )

        return project

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve project",
        )


@api_router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update Project",
    responses={
        200: {"content": {"application/json": {"example": {**PROJECT_EXAMPLE, "name": "updated-name"}}}},
        404: {"content": {"application/json": {"example": NOT_FOUND_404_EXAMPLE}}},
        422: {"content": {"application/json": {"example": VALIDATION_422_EXAMPLE}}},
        500: {"content": {"application/json": {"example": {"detail": "Failed to update project"}}}},
    },
)
async def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update project"""
    try:
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
            )

        # Update fields
        if project_update.name is not None:
            project.name = project_update.name
        if project_update.description is not None:
            project.description = project_update.description
        if project_update.settings is not None:
            project.settings = project_update.settings

        await db.commit()
        await db.refresh(project)

        logger.info(f"Updated project: {project.name}")
        return project

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update project",
        )


@api_router.delete(
    "/{project_id}",
    summary="Delete Project",
    responses={
        200: {
            "content": {"application/json": {"example": {"message": "Project deleted successfully"}}}
        },
        404: {"content": {"application/json": {"example": NOT_FOUND_404_EXAMPLE}}},
        500: {"content": {"application/json": {"example": {"detail": "Failed to delete project"}}}},
    },
)
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete project"""
    try:
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
            )

        await db.delete(project)
        await db.commit()

        logger.info(f"Deleted project: {project.name}")
        return {"message": "Project deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete project",
        )
