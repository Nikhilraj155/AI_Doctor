from beanie import PydanticObjectId

from app.models.report import Report
from app.services.ocr import extract_text
from app.services.ai_parser import (
    extract_medical_data,
    generate_simple_explanation,
    generate_detailed_explanation,
)
from app.services.organ_mapper import map_tests_to_organs


async def analyze_report(report_id: str):
    """Main pipeline to analyze a medical report."""
    # Get report from database
    report = await Report.get(PydanticObjectId(report_id))
    if not report:
        return

    try:
        # Update status to processing
        report.status = "processing"
        await report.save()

        # Step 1: Extract text if not already present
        if not report.raw_text:
            if report.file_path:
                report.raw_text = await extract_text(report.file_path, report.file_type)
                await report.save()
            else:
                raise ValueError("No file path or raw text available")

        # Step 2: Parse medical data using AI
        parsed_data = await extract_medical_data(report.raw_text)
        report.parsed_data = parsed_data
        await report.save()

        # Step 3: Map findings to organs
        organ_findings = map_tests_to_organs(parsed_data)
        report.organ_findings = organ_findings
        await report.save()

        # Step 4: Generate explanations
        report.ai_explanation_simple = await generate_simple_explanation(parsed_data)
        report.ai_explanation_detailed = await generate_detailed_explanation(parsed_data)

        # Mark as analyzed
        report.status = "analyzed"
        await report.save()

    except Exception as e:
        # Mark as error
        report.status = "error"
        report.error_message = str(e)
        await report.save()
        raise
