from typing import List, Dict
from app.models.report import ParsedData, OrganFinding, TestResult


# Severity to color mapping
SEVERITY_COLORS = {
    "normal": "#39ff14",    # Neon green
    "mild": "#ffff00",      # Yellow
    "critical": "#ff073a",  # Neon red
}

# Organ display names and positions for 3D model
ORGAN_INFO = {
    "heart": {"display_name": "Heart", "position": [0, 0.3, 0]},
    "liver": {"display_name": "Liver", "position": [0.15, 0.1, 0]},
    "kidneys": {"display_name": "Kidneys", "position": [0, 0, 0.1]},
    "lungs": {"display_name": "Lungs", "position": [0, 0.35, 0]},
    "brain": {"display_name": "Brain", "position": [0, 0.8, 0]},
    "blood": {"display_name": "Blood/Circulatory", "position": [0, 0.2, 0]},
    "pancreas": {"display_name": "Pancreas", "position": [0.1, 0.05, 0]},
    "thyroid": {"display_name": "Thyroid", "position": [0, 0.6, 0]},
    "bone_marrow": {"display_name": "Bone Marrow", "position": [0, -0.2, 0]},
    "arteries": {"display_name": "Arteries", "position": [0, 0.25, 0]},
    "stomach": {"display_name": "Stomach", "position": [0, 0.05, 0]},
    "intestines": {"display_name": "Intestines", "position": [0, -0.1, 0]},
    "spleen": {"display_name": "Spleen", "position": [-0.15, 0.1, 0]},
    "bladder": {"display_name": "Bladder", "position": [0, -0.25, 0]},
}


def get_worst_severity(severities: List[str]) -> str:
    """Get the worst severity from a list."""
    if "critical" in severities:
        return "critical"
    elif "mild" in severities:
        return "mild"
    return "normal"


def map_tests_to_organs(parsed_data: ParsedData) -> List[OrganFinding]:
    """Map test results to organ findings with severity levels."""
    organ_findings_map: Dict[str, OrganFinding] = {}

    for test in parsed_data.tests:
        organ = test.affected_organ
        if not organ:
            continue

        # Normalize organ name
        organ = organ.lower().replace(" ", "_")

        if organ not in organ_findings_map:
            organ_findings_map[organ] = OrganFinding(
                organ=organ,
                severity="normal",
                findings=[],
                color=SEVERITY_COLORS["normal"],
            )

        finding = organ_findings_map[organ]

        # Add finding description
        finding_text = f"{test.name}: {test.value or test.value_string}"
        if test.unit:
            finding_text += f" {test.unit}"
        if test.normal_range:
            finding_text += f" (Normal: {test.normal_range})"
        finding_text += f" - {test.status.upper()}"

        finding.findings.append(finding_text)

        # Update severity if worse
        current_severity = finding.severity
        new_severity = test.status

        if get_worst_severity([current_severity, new_severity]) != current_severity:
            finding.severity = new_severity
            finding.color = SEVERITY_COLORS.get(new_severity, SEVERITY_COLORS["normal"])

    # Also add organs from affected_organs list that might not have specific tests
    for organ in parsed_data.affected_organs:
        organ = organ.lower().replace(" ", "_")
        if organ not in organ_findings_map:
            organ_findings_map[organ] = OrganFinding(
                organ=organ,
                severity="mild",  # Default to mild if mentioned but no test
                findings=["Mentioned in report analysis"],
                color=SEVERITY_COLORS["mild"],
            )

    return list(organ_findings_map.values())


def get_organ_display_name(organ: str) -> str:
    """Get display name for an organ."""
    organ = organ.lower().replace(" ", "_")
    return ORGAN_INFO.get(organ, {}).get("display_name", organ.replace("_", " ").title())


def get_organ_position(organ: str) -> List[float]:
    """Get 3D position for an organ."""
    organ = organ.lower().replace(" ", "_")
    return ORGAN_INFO.get(organ, {}).get("position", [0, 0, 0])
