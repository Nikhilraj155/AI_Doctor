import os
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, BackgroundTasks
from beanie import PydanticObjectId

from app.models.report import Report
from app.schemas.report import (
    ReportResponse,
    ReportListItem,
    VisualizationData,
    TextInput,
)
from app.core.config import settings
from app.core.security import get_current_user_id
from app.services.file_handler import save_uploaded_file, get_file_extension
from app.services.report_analyzer import analyze_report

router = APIRouter(prefix="/reports")


@router.post("/upload", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def upload_report(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
):
    """Upload a medical report file (PDF or image)."""
    # Validate file extension
    extension = get_file_extension(file.filename)
    if extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {settings.ALLOWED_EXTENSIONS}",
        )

    # Validate file size
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB",
        )

    # Save file
    file_path = await save_uploaded_file(contents, file.filename, user_id)

    # Create report document
    report = Report(
        user_id=PydanticObjectId(user_id),
        filename=file.filename,
        file_type=extension,
        file_path=file_path,
        status="uploaded",
    )
    await report.insert()

    # Start background analysis
    background_tasks.add_task(analyze_report, str(report.id))

    return ReportResponse(
        id=str(report.id),
        filename=report.filename,
        file_type=report.file_type,
        status=report.status,
        parsed_data=report.parsed_data.model_dump() if report.parsed_data else None,
        organ_findings=[of.model_dump() for of in report.organ_findings],
        ai_explanation_simple=report.ai_explanation_simple,
        ai_explanation_detailed=report.ai_explanation_detailed,
        error_message=report.error_message,
        created_at=report.created_at,
    )


@router.post("/upload-text", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def upload_text_report(
    background_tasks: BackgroundTasks,
    text_input: TextInput,
    user_id: str = Depends(get_current_user_id),
):
    """Submit medical report as text."""
    if not text_input.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Text cannot be empty",
        )

    # Create report document
    report = Report(
        user_id=PydanticObjectId(user_id),
        filename="text_input.txt",
        file_type="text",
        raw_text=text_input.text,
        status="uploaded",
    )
    await report.insert()

    # Start background analysis
    background_tasks.add_task(analyze_report, str(report.id))

    return ReportResponse(
        id=str(report.id),
        filename=report.filename,
        file_type=report.file_type,
        status=report.status,
        parsed_data=report.parsed_data.model_dump() if report.parsed_data else None,
        organ_findings=[of.model_dump() for of in report.organ_findings],
        ai_explanation_simple=report.ai_explanation_simple,
        ai_explanation_detailed=report.ai_explanation_detailed,
        error_message=report.error_message,
        created_at=report.created_at,
    )


@router.get("", response_model=List[ReportListItem])
async def list_reports(user_id: str = Depends(get_current_user_id)):
    """Get all reports for the current user."""
    reports = await Report.find(
        Report.user_id == PydanticObjectId(user_id)
    ).sort(-Report.created_at).to_list()

    return [
        ReportListItem(
            id=str(report.id),
            filename=report.filename,
            file_type=report.file_type,
            status=report.status,
            created_at=report.created_at,
        )
        for report in reports
    ]


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Get a specific report by ID."""
    report = await Report.get(PydanticObjectId(report_id))

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    # Verify ownership
    if str(report.user_id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this report",
        )

    return ReportResponse(
        id=str(report.id),
        filename=report.filename,
        file_type=report.file_type,
        status=report.status,
        parsed_data=report.parsed_data.model_dump() if report.parsed_data else None,
        organ_findings=[of.model_dump() for of in report.organ_findings],
        ai_explanation_simple=report.ai_explanation_simple,
        ai_explanation_detailed=report.ai_explanation_detailed,
        error_message=report.error_message,
        created_at=report.created_at,
    )


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report(
    report_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Delete a report."""
    report = await Report.get(PydanticObjectId(report_id))

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    # Verify ownership
    if str(report.user_id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this report",
        )

    # Delete file if exists
    if report.file_path and os.path.exists(report.file_path):
        os.remove(report.file_path)

    await report.delete()


@router.post("/{report_id}/analyze", response_model=ReportResponse)
async def reanalyze_report(
    report_id: str,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user_id),
):
    """Trigger re-analysis of a report."""
    report = await Report.get(PydanticObjectId(report_id))

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    # Verify ownership
    if str(report.user_id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this report",
        )

    # Reset status and trigger analysis
    report.status = "processing"
    report.error_message = None
    await report.save()

    background_tasks.add_task(analyze_report, str(report.id))

    return ReportResponse(
        id=str(report.id),
        filename=report.filename,
        file_type=report.file_type,
        status=report.status,
        parsed_data=report.parsed_data.model_dump() if report.parsed_data else None,
        organ_findings=[of.model_dump() for of in report.organ_findings],
        ai_explanation_simple=report.ai_explanation_simple,
        ai_explanation_detailed=report.ai_explanation_detailed,
        error_message=report.error_message,
        created_at=report.created_at,
    )


@router.get("/{report_id}/visualization", response_model=VisualizationData)
async def get_visualization_data(
    report_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Get visualization data for 3D rendering."""
    report = await Report.get(PydanticObjectId(report_id))

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    # Verify ownership
    if str(report.user_id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this report",
        )

    if report.status != "analyzed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Report has not been analyzed yet",
        )

    affected_organs = []
    if report.parsed_data:
        affected_organs = report.parsed_data.affected_organs

    return VisualizationData(
        organ_findings=[of.model_dump() for of in report.organ_findings],
        affected_organs=affected_organs,
    )
