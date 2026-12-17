"""Regression tests for safe model-artifact metadata handling."""

import json

from services.prediction_service import (
    EVALUATION_FILENAME,
    METADATA_FILENAME,
    PIPELINE_FILENAME,
    get_model_status,
    read_evaluation_report,
    read_metadata,
)


def test_metadata_must_be_a_json_object(tmp_path):
    (tmp_path / METADATA_FILENAME).write_text('["not", "an", "object"]', encoding="utf-8")

    assert read_metadata(tmp_path) is None


def test_evaluation_report_must_be_a_json_object(tmp_path):
    (tmp_path / EVALUATION_FILENAME).write_text('"not an object"', encoding="utf-8")

    assert read_evaluation_report(tmp_path) is None


def test_model_is_unavailable_when_metadata_has_no_version(tmp_path):
    (tmp_path / PIPELINE_FILENAME).write_bytes(b"placeholder")
    (tmp_path / METADATA_FILENAME).write_text(json.dumps({"metrics": {}}), encoding="utf-8")

    status = get_model_status(tmp_path)

    assert status["available"] is False
    assert status["version"] is None
    assert "model_version" in status["reason"]


def test_model_status_accepts_well_formed_metadata(tmp_path):
    (tmp_path / PIPELINE_FILENAME).write_bytes(b"placeholder")
    (tmp_path / METADATA_FILENAME).write_text(
        json.dumps({"model_version": "test-version"}),
        encoding="utf-8",
    )

    status = get_model_status(tmp_path)

    assert status["available"] is True
    assert status["version"] == "test-version"
