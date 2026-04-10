from pathlib import Path

import yaml


REQUIRED_FILES = [
    "skills/independent-review/SKILL.md",
    "skills/independent-review/contracts/review-output.schema.yaml",
    "skills/independent-review/contracts/review-severity.schema.yaml",
    "skills/independent-review/templates/spec-review.md",
    "skills/independent-review/templates/technical-design-review.md",
    "skills/independent-review/templates/plan-review.md",
]

REPO_ROOT = Path(__file__).resolve().parent.parent
ALLOWED_VERDICTS = ["proceed", "revise_then_proceed", "do_not_proceed"]
ALLOWED_SEVERITIES = ["P0", "P1", "P2", "P3"]
REQUIRED_FINDING_FIELDS = ["severity", "title", "summary", "location", "risk"]


def missing_files() -> list[str]:
    return [path for path in REQUIRED_FILES if not (REPO_ROOT / path).is_file()]


def _read_yaml(relative_path: str) -> dict:
    path = REPO_ROOT / relative_path
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{relative_path} must load as a mapping")
    return data


def _require_non_empty_string(value, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")


def _require_string_list(values, label: str, *, min_items: int = 0) -> None:
    if not isinstance(values, list):
        raise ValueError(f"{label} must be an array")
    if len(values) < min_items:
        raise ValueError(f"{label} must contain at least one item")
    for index, item in enumerate(values):
        _require_non_empty_string(item, f"{label}[{index}]")


def validate_review_output(payload: dict) -> None:
    if not isinstance(payload, dict):
        raise ValueError("review output must be an object")

    verdict = payload.get("verdict")
    if verdict not in ALLOWED_VERDICTS:
        raise ValueError("verdict must be one of: proceed, revise_then_proceed, do_not_proceed")

    findings = payload.get("findings")
    if not isinstance(findings, list):
        raise ValueError("findings must be an array")
    if not findings:
        raise ValueError("findings must contain at least one item")

    for index, finding in enumerate(findings):
        label = f"findings[{index}]"
        if not isinstance(finding, dict):
            raise ValueError(f"{label} must be an object")

        missing = [field for field in REQUIRED_FINDING_FIELDS if field not in finding]
        if missing:
            raise ValueError(f"{label} is missing required fields: {', '.join(missing)}")

        unsupported = sorted(set(finding) - set(REQUIRED_FINDING_FIELDS))
        if unsupported:
            raise ValueError(f"{label} has unsupported fields: {', '.join(unsupported)}")

        severity = finding["severity"]
        if severity not in ALLOWED_SEVERITIES:
            raise ValueError(f"{label}.severity must be one of: {', '.join(ALLOWED_SEVERITIES)}")

        _require_non_empty_string(finding["title"], f"{label}.title")
        _require_non_empty_string(finding["summary"], f"{label}.summary")
        _require_non_empty_string(finding["location"], f"{label}.location")
        _require_non_empty_string(finding["risk"], f"{label}.risk")

    _require_string_list(payload.get("recommendations"), "recommendations", min_items=1)
    _require_string_list(payload.get("residual_risks"), "residual_risks")


def validate_contract_files() -> None:
    missing = missing_files()
    if missing:
        raise ValueError("Missing required files:\n" + "\n".join(missing))

    output_schema = _read_yaml("skills/independent-review/contracts/review-output.schema.yaml")
    severity_schema = _read_yaml("skills/independent-review/contracts/review-severity.schema.yaml")

    findings = output_schema["properties"]["findings"]
    finding_item = findings["items"]
    recommendations = output_schema["properties"]["recommendations"]
    residual_risks = output_schema["properties"]["residual_risks"]

    if output_schema["properties"]["verdict"]["enum"] != ALLOWED_VERDICTS:
        raise ValueError("review-output.schema.yaml verdict enum drifted from validator")
    if severity_schema["severity_levels"] != ALLOWED_SEVERITIES:
        raise ValueError("review-severity.schema.yaml severity levels drifted from validator")
    if findings.get("minItems") != 1:
        raise ValueError("review-output.schema.yaml must require at least one finding")
    if finding_item.get("required") != REQUIRED_FINDING_FIELDS:
        raise ValueError("review-output.schema.yaml finding required fields drifted from validator")
    if finding_item.get("additionalProperties") is not False:
        raise ValueError("review-output.schema.yaml findings must disallow extra fields")
    if recommendations.get("minItems") != 1:
        raise ValueError("review-output.schema.yaml must require at least one recommendation")
    if recommendations["items"]["type"] != "string":
        raise ValueError("review-output.schema.yaml recommendations items must be strings")
    if residual_risks["items"]["type"] != "string":
        raise ValueError("review-output.schema.yaml residual risk items must be strings")


def main() -> None:
    validate_contract_files()
    print("independent review contracts verified")


if __name__ == "__main__":
    main()
