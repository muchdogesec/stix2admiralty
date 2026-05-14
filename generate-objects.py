#!/usr/bin/env python3

import copy
import hashlib
import json
import urllib.error
import urllib.request
import uuid
from pathlib import Path


NAMESPACE = uuid.UUID("9779a2db-f98c-5f4b-8d08-8ee04e02dbb5")
CREATED = "2020-01-01T00:00:00.000Z"
SPEC_VERSION = "2.1"

CREATED_BY_REF = "identity--9779a2db-f98c-5f4b-8d08-8ee04e02dbb5"

INFO_EXTENSION_DEFINITION_ID = (
    "extension-definition--88c675ee-098f-4502-8108-5167d24a5e11"
)

SOURCE_EXTENSION_DEFINITION_ID = (
    "extension-definition--cdb5a8fd-b8df-4a7a-ae21-a07fed723797"
)

REPO_ROOT = Path(__file__).resolve().parent

OBJECTS_MARKING_DEFINITION_DIR = (
    REPO_ROOT
    / "manually_generated"
    / "objects"
    / "marking-definition"
)

OBJECTS_BUNDLE_DIR = (
    REPO_ROOT
    / "manually_generated"
    / "objects"
    / "bundle"
)

INFO_EXTENSION_DEFINITION_URL = (
    "https://raw.githubusercontent.com/muchdogesec/stix2extensions/main/"
    "manually_generated/extension-definitions/properties/"
    "marking_definition_admiralty_information_credibility.json"
)

SOURCE_EXTENSION_DEFINITION_URL = (
    "https://raw.githubusercontent.com/muchdogesec/stix2extensions/main/"
    "manually_generated/extension-definitions/properties/"
    "marking_definition_admiralty_source_reliability.json"
)

DOGESEC_IDENTITY_URL = (
    "https://raw.githubusercontent.com/muchdogesec/stix4doge/main/"
    "objects/identity/dogesec.json"
)

STIX2EXTENSIONS_MARKING_DEFINITION_URL = (
    "https://raw.githubusercontent.com/muchdogesec/stix4doge/"
    "a74e8bb804de6e009b280c77908ff1526a07f952/"
    "objects/marking-definition/stix2extensions.json"
)

BUNDLE_FILE = OBJECTS_BUNDLE_DIR / "admiralty_marking_definitions_bundle.json"


INFORMATION_CREDIBILITY = {
    "1": "Confirmed by other sources",
    "2": "Probably true",
    "3": "Possibly true",
    "4": "Doubtful",
    "5": "Improbable",
    "6": "Truth cannot be judged",
}


SOURCE_RELIABILITY = {
    "A": "Completely reliable",
    "B": "Usually reliable",
    "C": "Fairly reliable",
    "D": "Not usually reliable",
    "E": "Unreliable",
    "F": "Reliability cannot be judged",
}


def deterministic_stix_id(stix_type: str, value: str) -> str:
    """
    Creates deterministic STIX IDs using UUIDv5.

    Example:
      marking-definition--...
      bundle--...
    """
    return f"{stix_type}--{uuid.uuid5(NAMESPACE, value)}"


def canonical_json(data: object) -> str:
    """
    Stable JSON representation used for deterministic bundle ID generation.
    """
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.write("\n")


def read_json_from_url(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Failed to load JSON from {url}") from exc


def make_information_credibility_marking(code: str, description: str) -> dict:
    name = f"Admiralty Information Credibility {code}"

    return {
        "type": "marking-definition",
        "spec_version": SPEC_VERSION,
        "id": deterministic_stix_id(
            "marking-definition",
            f"marking-definition:admiralty:information-credibility:{code}:v1",
        ),
        "created": CREATED,
        "created_by_ref": CREATED_BY_REF,
        "definition_type": "statement",
        "definition": {
            "statement": f"{name}: {description}."
        },
        "name": name,
        "extensions": {
            INFO_EXTENSION_DEFINITION_ID: {
                "extension_type": "property-extension",
                "admiralty_information_credibility": code,
                "admiralty_information_credibility_description": description,
            }
        },
        "object_marking_refs": [
            "marking-definition--94868c89-83c2-464b-929b-a1a8aa3c8487",
            "marking-definition--60c0f466-511a-5419-9f7e-4814e696da40",
        ],
    }


def make_source_reliability_marking(code: str, description: str) -> dict:
    name = f"Admiralty Source Reliability {code}"

    return {
        "type": "marking-definition",
        "spec_version": SPEC_VERSION,
        "id": deterministic_stix_id(
            "marking-definition",
            f"marking-definition:admiralty:source-reliability:{code}:v1",
        ),
        "created": CREATED,
        "created_by_ref": CREATED_BY_REF,
        "definition_type": "statement",
        "definition": {
            "statement": f"{name}: {description}."
        },
        "name": name,
        "extensions": {
            SOURCE_EXTENSION_DEFINITION_ID: {
                "extension_type": "property-extension",
                "admiralty_source_reliability": code,
                "admiralty_source_reliability_description": description,
            }
        },
        "object_marking_refs": [
            "marking-definition--94868c89-83c2-464b-929b-a1a8aa3c8487",
            "marking-definition--60c0f466-511a-5419-9f7e-4814e696da40",
        ],
    }


def make_marking_definitions() -> list[dict]:
    objects = []

    for code, description in INFORMATION_CREDIBILITY.items():
        objects.append(make_information_credibility_marking(code, description))

    for code, description in SOURCE_RELIABILITY.items():
        objects.append(make_source_reliability_marking(code, description))

    return sorted(objects, key=lambda obj: obj["id"])


def make_bundle(objects: list[dict]) -> dict:
    """
    Bundle ID changes only if bundled object content changes.

    The bundle ID is calculated from the canonical JSON of all objects before
    the bundle object itself is created.
    """
    objects_for_hash = copy.deepcopy(objects)
    objects_for_hash = sorted(objects_for_hash, key=lambda obj: obj["id"])

    digest = hashlib.sha256(
        canonical_json(objects_for_hash).encode("utf-8")
    ).hexdigest()

    bundle_id = deterministic_stix_id(
        "bundle",
        f"bundle:admiralty-marking-definitions:{digest}",
    )

    return {
        "type": "bundle",
        "id": bundle_id,
        "objects": objects_for_hash,
    }


def main() -> None:
    OBJECTS_MARKING_DEFINITION_DIR.mkdir(parents=True, exist_ok=True)
    OBJECTS_BUNDLE_DIR.mkdir(parents=True, exist_ok=True)

    information_extension_definition = read_json_from_url(
        INFO_EXTENSION_DEFINITION_URL
    )
    source_extension_definition = read_json_from_url(
        SOURCE_EXTENSION_DEFINITION_URL
    )
    dogesec_identity = read_json_from_url(DOGESEC_IDENTITY_URL)
    stix2extensions_marking_definition = read_json_from_url(
        STIX2EXTENSIONS_MARKING_DEFINITION_URL
    )

    marking_definitions = make_marking_definitions()

    for marking_definition in marking_definitions:
        filename = f"{marking_definition['id']}.json"
        write_json(OBJECTS_MARKING_DEFINITION_DIR / filename, marking_definition)

    bundle_objects = [
        dogesec_identity,
        stix2extensions_marking_definition,
        information_extension_definition,
        source_extension_definition,
        *marking_definitions,
    ]

    bundle = make_bundle(bundle_objects)

    write_json(BUNDLE_FILE, bundle)

    print(f"Wrote {len(marking_definitions)} marking-definition objects")
    print(f"Wrote bundle: {BUNDLE_FILE}")
    print(f"Bundle ID: {bundle['id']}")


if __name__ == "__main__":
    main()
