import json
from typing import Optional, Dict, Any
import httpx

from app.core.config import settings
from app.models.report import ParsedData, PatientInfo, TestResult


MEDICAL_EXTRACTION_PROMPT = """You are a medical report analyzer. Extract structured data from the following medical report text.

Return a JSON object with this exact structure:
{{
  "patient_info": {{
    "name": "patient name or null",
    "age": "age as number or null",
    "gender": "male/female/other or null",
    "date": "report date or null"
  }},
  "tests": [
    {{
      "name": "test name",
      "value": "numeric value or null",
      "value_string": "non-numeric value or null",
      "unit": "unit of measurement or null",
      "normal_range": "normal range string or null",
      "status": "normal/mild/critical",
      "affected_organ": "organ name (heart, liver, kidneys, lungs, blood, brain, pancreas, thyroid, bone_marrow, arteries) or null"
    }}
  ],
  "summary": "brief summary of findings",
  "affected_organs": ["list", "of", "affected", "organs"]
}}

Rules for status:
- "normal": Value within normal range
- "mild": Value slightly outside normal range (< 20% deviation)
- "critical": Value significantly outside normal range (> 20% deviation)

Common test to organ mappings:
- Hemoglobin, RBC, WBC, Platelets -> blood, bone_marrow
- ALT, AST, ALP, Bilirubin, GGT -> liver
- Creatinine, BUN, eGFR, Uric Acid -> kidneys
- Cholesterol, LDL, HDL, Triglycerides -> heart, arteries
- TSH, T3, T4 -> thyroid
- Blood Glucose, HbA1c, Insulin -> pancreas
- Troponin, CK-MB, BNP -> heart

Medical Report Text:
{report_text}

Return ONLY valid JSON, no additional text."""


SIMPLE_EXPLANATION_PROMPT = """You are a friendly medical educator. Explain the following medical report findings in simple, easy-to-understand language for a patient with no medical background.

Report Data:
{report_data}

Guidelines:
- Use simple everyday language
- Avoid medical jargon
- Explain what each finding means for daily life
- Be reassuring but honest
- Include general lifestyle tips if applicable
- Keep it concise (2-3 paragraphs)

IMPORTANT: End with: "Note: This is for educational purposes only. Please consult your healthcare provider for medical advice."
"""


DETAILED_EXPLANATION_PROMPT = """You are a medical professional assistant. Provide a detailed clinical interpretation of the following medical report for healthcare providers.

Report Data:
{report_data}

Guidelines:
- Use appropriate clinical terminology
- Discuss reference ranges and deviations
- Mention possible clinical significance
- Suggest potential differential diagnoses if applicable
- Recommend follow-up tests if warranted
- Be comprehensive but organized

IMPORTANT: End with: "Note: This analysis is AI-generated and should be verified by a qualified healthcare professional."
"""


async def call_openrouter(prompt: str, max_tokens: int = 2000) -> str:
    """Make a request to OpenRouter API."""
    if not settings.OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY is not configured")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.OPENROUTER_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "MedHolo",
            },
            json={
                "model": settings.AI_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.3,
            },
            timeout=60.0,
        )

        if response.status_code != 200:
            raise Exception(f"OpenRouter API error: {response.text}")

        data = response.json()
        return data["choices"][0]["message"]["content"]


async def extract_medical_data(report_text: str) -> ParsedData:
    """Extract structured medical data from report text using AI."""
    prompt = MEDICAL_EXTRACTION_PROMPT.format(report_text=report_text)

    try:
        response = await call_openrouter(prompt)

        # Clean up response - remove markdown code blocks if present
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()

        data = json.loads(response)

        # Parse patient info
        patient_info = PatientInfo(
            name=data.get("patient_info", {}).get("name"),
            age=data.get("patient_info", {}).get("age"),
            gender=data.get("patient_info", {}).get("gender"),
            date=data.get("patient_info", {}).get("date"),
        )

        # Parse test results
        tests = []
        for test_data in data.get("tests", []):
            test = TestResult(
                name=test_data.get("name", "Unknown"),
                value=test_data.get("value"),
                value_string=test_data.get("value_string"),
                unit=test_data.get("unit"),
                normal_range=test_data.get("normal_range"),
                status=test_data.get("status", "normal"),
                affected_organ=test_data.get("affected_organ"),
            )
            tests.append(test)

        return ParsedData(
            patient_info=patient_info,
            tests=tests,
            summary=data.get("summary"),
            affected_organs=data.get("affected_organs", []),
        )
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract medical data: {str(e)}")


async def generate_simple_explanation(parsed_data: ParsedData) -> str:
    """Generate a patient-friendly explanation of the report."""
    report_data = json.dumps(parsed_data.model_dump(), indent=2)
    prompt = SIMPLE_EXPLANATION_PROMPT.format(report_data=report_data)

    try:
        return await call_openrouter(prompt, max_tokens=1000)
    except Exception as e:
        return f"Unable to generate explanation: {str(e)}"


async def generate_detailed_explanation(parsed_data: ParsedData) -> str:
    """Generate a clinical explanation for healthcare providers."""
    report_data = json.dumps(parsed_data.model_dump(), indent=2)
    prompt = DETAILED_EXPLANATION_PROMPT.format(report_data=report_data)

    try:
        return await call_openrouter(prompt, max_tokens=1500)
    except Exception as e:
        return f"Unable to generate detailed explanation: {str(e)}"
