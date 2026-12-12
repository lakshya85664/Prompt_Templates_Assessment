
"""Semantic versioned prompt storage and loading."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


SEMVER_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"
)

REQUIRED_FIELDS = {
    "name",
    "version",
    "description",
    "system_prompt",
    "user_template",
    "allowed_outputs",
    "created_by",
    "status",
}


class PromptVersionError(ValueError):
    """Raised for invalid or unavailable prompt versions."""


def validate_semantic_version(version: str) -> str:
    """Validate a strict MAJOR.MINOR.PATCH version string."""

    if not isinstance(version, str) or not SEMVER_PATTERN.fullmatch(version):
        raise PromptVersionError(
            f"Invalid semantic version: {version!r}. "
            "Expected MAJOR.MINOR.PATCH, for example 1.0.0."
        )

    return version


def validate_prompt_definition(
    definition: dict[str, Any],
    expected_version: str | None = None,
) -> dict[str, Any]:
    """Validate the structure and values of a prompt definition."""

    if not isinstance(definition, dict):
        raise PromptVersionError("Prompt definition must be a JSON object.")

    missing = REQUIRED_FIELDS - set(definition)

    if missing:
        raise PromptVersionError(
            f"Prompt definition is missing fields: {sorted(missing)}"
        )

    version = validate_semantic_version(definition["version"])

    if expected_version is not None and version != expected_version:
        raise PromptVersionError(
            f"Version mismatch: expected {expected_version}, found {version}."
        )

    for field in ("name", "description", "system_prompt",
                  "user_template", "created_by", "status"):
        if not isinstance(definition[field], str) or not definition[field].strip():
            raise PromptVersionError(
                f"Field '{field}' must be a non-empty string."
            )

    allowed_outputs = definition["allowed_outputs"]

    if (
        not isinstance(allowed_outputs, list)
        or not allowed_outputs
        or not all(
            isinstance(item, str) and item.strip()
            for item in allowed_outputs
        )
    ):
        raise PromptVersionError(
            "allowed_outputs must be a non-empty list of strings."
        )

    return definition


class PromptVersionStore:
    """Load and save immutable prompt definitions by semantic version."""

    def __init__(self, root: str | Path):
        self.root = Path(root)

    def _version_path(self, name: str, version: str) -> Path:
        validate_semantic_version(version)

        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise PromptVersionError("Invalid prompt name.")

        return self.root / name / f"v{version}.json"

    def save(
        self,
        definition: dict[str, Any],
        *,
        overwrite: bool = False,
    ) -> Path:
        """Save a prompt definition; existing versions are immutable by default."""

        validate_prompt_definition(definition)

        path = self._version_path(
            definition["name"],
            definition["version"],
        )

        if path.exists() and not overwrite:
            raise PromptVersionError(
                f"Prompt version already exists: {path.name}"
            )

        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(
            json.dumps(definition, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        return path

    def load(self, name: str, version: str) -> dict[str, Any]:
        """Load and validate one exact prompt version."""

        path = self._version_path(name, version)

        if not path.is_file():
            raise PromptVersionError(
                f"Prompt version not found: {name} {version}"
            )

        try:
            definition = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise PromptVersionError(
                f"Invalid JSON in prompt version file: {path.name}"
            ) from exc

        return validate_prompt_definition(
            definition,
            expected_version=version,
        )

    def list_versions(self, name: str) -> list[str]:
        """List available semantic versions for a prompt."""

        directory = self.root / name

        if not directory.is_dir():
            return []

        versions = []

        for path in directory.glob("v*.json"):
            version = path.stem[1:]

            if SEMVER_PATTERN.fullmatch(version):
                versions.append(version)

        return sorted(
            versions,
            key=lambda value: tuple(int(part) for part in value.split(".")),
        )
