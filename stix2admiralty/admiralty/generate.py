"""Build the Admiralty System extension-definition + schema JSON in-process.

These extensions aren't part of the official stix2extensions package, so unlike
generate_all.py they are not driven by AUTOMODEL_REGISTRY -- this module just
builds the two models defined in this directory directly, using the
stix2extensions automodel framework. No network access is required.
"""

import json
from pathlib import Path

from .information_credibility import (
    MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension,
)
from .source_reliability import (
    MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension,
)

MODELS = [
    MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension,
    MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension,
]


def build_extension_definitions() -> list[dict]:
    """Return the Admiralty extension-definition STIX objects as plain dicts."""
    return [json.loads(model.extension_definition.serialize()) for model in MODELS]


def write_schemas_and_extension_definitions(repo_root: Path) -> None:
    """Write the JSON Schema + extension-definition property files.

    Mirrors the manually_generated/ layout used by the upstream
    stix2extensions repo (schemas/properties/ and
    extension-definitions/properties/), for schema hosting/reference.
    """
    schema_dir = repo_root / "manually_generated" / "schemas" / "properties"
    ext_dir = repo_root / "manually_generated" / "extension-definitions" / "properties"
    schema_dir.mkdir(parents=True, exist_ok=True)
    ext_dir.mkdir(parents=True, exist_ok=True)

    for model in MODELS:
        title = model.initial_type  # e.g. marking-definition-admiralty-information-credibility

        schema = dict(model.schema)
        schema["$id"] = model.extension_definition["schema"]
        schema_path = schema_dir / f"{title}.json"
        schema_path.write_text(json.dumps(schema, indent=4) + "\n")
        print(f"Wrote {schema_path}")

        ext_path = ext_dir / f"{title.replace('-', '_')}.json"
        ext_path.write_text(model.extension_definition.serialize(indent=4) + "\n")
        print(f"Wrote {ext_path}")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    write_schemas_and_extension_definitions(repo_root)


if __name__ == "__main__":
    main()
