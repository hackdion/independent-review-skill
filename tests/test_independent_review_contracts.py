from pathlib import Path
import re

import pytest
import yaml


def _load_output_schema():
    return yaml.safe_load(
        Path("skills/independent-review/contracts/review-output.schema.yaml").read_text(encoding="utf-8")
    )


def _load_severity_schema():
    return yaml.safe_load(
        Path("skills/independent-review/contracts/review-severity.schema.yaml").read_text(encoding="utf-8")
    )


def test_review_output_schema_requires_core_sections():
    schema = _load_output_schema()
    assert schema["type"] == "object"
    assert schema["additionalProperties"] is False
    assert "properties" in schema
    assert set(schema["required"]) == {
        "verdict",
        "findings",
        "recommendations",
        "residual_risks",
    }
    assert set(schema["properties"]) == {
        "verdict",
        "findings",
        "recommendations",
        "residual_risks",
    }
    assert schema["properties"]["verdict"]["type"] == "string"
    assert schema["properties"]["findings"]["type"] == "array"
    assert schema["properties"]["recommendations"]["type"] == "array"
    assert schema["properties"]["residual_risks"]["type"] == "array"


def test_review_contracts_define_supported_verdicts_and_severities():
    output_schema = _load_output_schema()
    severity_schema = _load_severity_schema()

    assert output_schema["properties"]["verdict"]["enum"] == [
        "proceed",
        "revise_then_proceed",
        "do_not_proceed",
    ]
    assert output_schema["properties"]["findings"]["items"]["type"] == "object"
    assert "severity" in output_schema["properties"]["findings"]["items"]["required"]
    assert output_schema["properties"]["findings"]["items"]["properties"]["severity"]["enum"] == [
        "P0",
        "P1",
        "P2",
        "P3",
    ]
    assert severity_schema["severity_levels"] == ["P0", "P1", "P2", "P3"]
    assert list(severity_schema["descriptions"]) == severity_schema["severity_levels"]


def test_review_output_schema_locks_finding_structure_and_non_empty_lists():
    finding_schema = _load_output_schema()["properties"]["findings"]
    finding_item = finding_schema["items"]

    assert finding_schema["minItems"] == 1
    assert finding_item["type"] == "object"
    assert finding_item["additionalProperties"] is False
    assert finding_item["required"] == [
        "severity",
        "title",
        "summary",
        "location",
        "risk",
    ]
    assert set(finding_item["properties"]) == {
        "severity",
        "title",
        "summary",
        "location",
        "risk",
    }
    assert finding_item["properties"]["title"]["type"] == "string"
    assert finding_item["properties"]["title"]["minLength"] == 1
    assert finding_item["properties"]["summary"]["type"] == "string"
    assert finding_item["properties"]["summary"]["minLength"] == 1
    assert finding_item["properties"]["location"]["type"] == "string"
    assert finding_item["properties"]["location"]["minLength"] == 1
    assert finding_item["properties"]["risk"]["type"] == "string"
    assert finding_item["properties"]["risk"]["minLength"] == 1

    output_schema = _load_output_schema()["properties"]
    assert output_schema["recommendations"]["type"] == "array"
    assert output_schema["recommendations"]["minItems"] == 1
    assert output_schema["recommendations"]["items"]["type"] == "string"
    assert output_schema["recommendations"]["items"]["minLength"] == 1
    assert output_schema["residual_risks"]["type"] == "array"
    assert output_schema["residual_risks"]["items"]["type"] == "string"
    assert output_schema["residual_risks"]["items"]["minLength"] == 1


def test_spec_review_template_mentions_independence_and_required_outputs():
    text = Path("skills/independent-review/templates/spec-review.md").read_text(encoding="utf-8")
    assert "独立视角" in text
    assert "verdict" in text
    assert "findings" in text


def test_skill_doc_references_severity_contract_and_stage_templates():
    text = Path("skills/independent-review/SKILL.md").read_text(encoding="utf-8")
    assert "review-output.schema.yaml" in text
    assert "review-severity.schema.yaml" in text
    assert "templates/spec-review.md" in text
    assert "templates/technical-design-review.md" in text
    assert "templates/plan-review.md" in text


def test_validator_declares_current_skill_contract_files():
    from scripts.validate_independent_review import REQUIRED_FILES

    assert REQUIRED_FILES == [
        "skills/independent-review/SKILL.md",
        "skills/independent-review/contracts/review-output.schema.yaml",
        "skills/independent-review/contracts/review-severity.schema.yaml",
        "skills/independent-review/templates/spec-review.md",
        "skills/independent-review/templates/technical-design-review.md",
        "skills/independent-review/templates/plan-review.md",
    ]


def test_validator_accepts_valid_review_output_and_prints_success(capsys):
    from scripts.validate_independent_review import main, validate_review_output

    payload = {
        "verdict": "revise_then_proceed",
        "findings": [
            {
                "severity": "P1",
                "title": "缺少前置依赖说明",
                "summary": "当前 plan 没有说明评审输入包从哪里来。",
                "location": "§6 输入",
                "risk": "执行阶段可能直接卡在输入准备上。",
            }
        ],
        "recommendations": [
            "补充默认输入包来源和最小字段要求。"
        ],
        "residual_risks": [
            "不同阶段的模板关注点仍可能继续漂移。"
        ],
    }

    validate_review_output(payload)
    main()

    captured = capsys.readouterr()
    assert captured.out.strip() == "independent review contracts verified"


@pytest.mark.parametrize(
    "payload,expected_message",
    [
        (
            {
                "verdict": "proceed",
                "findings": [],
                "recommendations": ["继续观察"],
                "residual_risks": ["低风险"],
            },
            "findings must contain at least one item",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P4",
                        "title": "bad",
                        "summary": "bad",
                        "location": "bad",
                        "risk": "bad",
                    }
                ],
                "recommendations": ["继续观察"],
                "residual_risks": ["低风险"],
            },
            "findings[0].severity must be one of: P0, P1, P2, P3",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P2",
                        "title": " ",
                        "summary": "bad",
                        "location": "bad",
                        "risk": "bad",
                    }
                ],
                "recommendations": ["继续观察"],
                "residual_risks": ["低风险"],
            },
            "findings[0].title must be a non-empty string",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P2",
                        "title": "字段多余",
                        "summary": "bad",
                        "location": "bad",
                        "risk": "bad",
                        "extra": True,
                    }
                ],
                "recommendations": ["继续观察"],
                "residual_risks": ["低风险"],
            },
            "findings[0] has unsupported fields: extra",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P2",
                        "title": "缺字段",
                        "summary": "bad",
                        "location": "bad",
                    }
                ],
                "recommendations": ["继续观察"],
                "residual_risks": ["低风险"],
            },
            "findings[0] is missing required fields: risk",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P2",
                        "title": "ok",
                        "summary": "ok",
                        "location": "ok",
                        "risk": "ok",
                    }
                ],
                "recommendations": [],
                "residual_risks": ["低风险"],
            },
            "recommendations must contain at least one item",
        ),
        (
            {
                "verdict": "proceed",
                "findings": [
                    {
                        "severity": "P2",
                        "title": "ok",
                        "summary": "ok",
                        "location": "ok",
                        "risk": "ok",
                    }
                ],
                "recommendations": [" "],
                "residual_risks": ["低风险"],
            },
            "recommendations[0] must be a non-empty string",
        ),
        (
            {
                "verdict": "ship_it",
                "findings": [
                    {
                        "severity": "P2",
                        "title": "ok",
                        "summary": "ok",
                        "location": "ok",
                        "risk": "ok",
                    }
                ],
                "recommendations": ["补充约束"],
                "residual_risks": ["低风险"],
            },
            "verdict must be one of: proceed, revise_then_proceed, do_not_proceed",
        ),
    ],
)
def test_validator_rejects_invalid_review_output_with_stable_errors(payload, expected_message):
    from scripts.validate_independent_review import validate_review_output

    with pytest.raises(ValueError, match=re.escape(expected_message)):
        validate_review_output(payload)
