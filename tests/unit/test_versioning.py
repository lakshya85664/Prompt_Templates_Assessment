
"""Unit tests for semantic prompt versioning."""

import json

import pytest

from src.prompts.versioning import (
    PromptVersionError,
    PromptVersionStore,
    validate_prompt_definition,
    validate_semantic_version,
)


@pytest.fixture
def definition():
    return {
        "name": "sentiment",
        "version": "1.0.0",
        "description": "Initial prompt.",
        "system_prompt": "Classify sentiment.",
        "user_template": "{text}",
        "allowed_outputs": ["positive", "negative", "neutral"],
        "created_by": "test",
        "status": "stable",
    }


@pytest.fixture
def store(tmp_path):
    return PromptVersionStore(tmp_path)


@pytest.mark.parametrize(
    "version",
    ["1.0.0", "2.10.3", "0.1.0", "10.20.30"],
)
def test_valid_semantic_versions(version):
    assert validate_semantic_version(version) == version


@pytest.mark.parametrize(
    "version",
    [
        "1",
        "1.0",
        "v1.0.0",
        "1.0.0-beta",
        "01.0.0",
        "1.00.0",
        "",
        None,
    ],
)
def test_invalid_semantic_versions_are_rejected(version):
    with pytest.raises(PromptVersionError):
        validate_semantic_version(version)


def test_valid_prompt_definition_is_accepted(definition):
    result = validate_prompt_definition(definition)

    assert result["version"] == "1.0.0"


def test_missing_required_field_is_rejected(definition):
    definition.pop("system_prompt")

    with pytest.raises(PromptVersionError, match="missing fields"):
        validate_prompt_definition(definition)


def test_version_mismatch_is_rejected(definition):
    with pytest.raises(PromptVersionError, match="Version mismatch"):
        validate_prompt_definition(
            definition,
            expected_version="2.0.0",
        )


def test_empty_allowed_outputs_are_rejected(definition):
    definition["allowed_outputs"] = []

    with pytest.raises(PromptVersionError, match="allowed_outputs"):
        validate_prompt_definition(definition)


def test_save_and_load_prompt(store, definition):
    saved_path = store.save(definition)
    loaded = store.load("sentiment", "1.0.0")

    assert saved_path.is_file()
    assert loaded == definition


def test_existing_version_cannot_be_overwritten_by_default(
    store,
    definition,
):
    store.save(definition)

    with pytest.raises(PromptVersionError, match="already exists"):
        store.save(definition)


def test_missing_version_is_rejected(store):
    with pytest.raises(PromptVersionError, match="not found"):
        store.load("sentiment", "9.9.9")


def test_versions_are_listed_in_semantic_order(store, definition):
    store.save(definition)

    second = dict(definition)
    second["version"] = "1.10.0"
    store.save(second)

    third = dict(definition)
    third["version"] = "2.0.0"
    store.save(third)

    assert store.list_versions("sentiment") == [
        "1.0.0",
        "1.10.0",
        "2.0.0",
    ]


def test_invalid_prompt_name_is_rejected(store):
    with pytest.raises(PromptVersionError, match="Invalid prompt name"):
        store.load("../sentiment", "1.0.0")


def test_invalid_json_is_rejected(store, tmp_path):
    prompt_dir = tmp_path / "sentiment"
    prompt_dir.mkdir()
    (prompt_dir / "v1.0.0.json").write_text(
        "{invalid json",
        encoding="utf-8",
    )

    with pytest.raises(PromptVersionError, match="Invalid JSON"):
        store.load("sentiment", "1.0.0")


def test_prompt_definition_is_saved_as_json(store, definition):
    path = store.save(definition)

    loaded_json = json.loads(path.read_text(encoding="utf-8"))

    assert loaded_json["name"] == "sentiment"
    assert loaded_json["version"] == "1.0.0"
