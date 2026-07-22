#!/usr/bin/env python3

import copy
import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path

from stix2admiralty import (
    deterministic_stix_id,
    make_marking_definitions,
)

REPO_ROOT = Path(__file__).resolve().parent

OBJECTS_MARKING_DEFINITION_DIR = (
    REPO_ROOT / "manually_generated" / "objects" / "marking-definition"
)

OBJECTS_EXTENSION_DEFINITION_DIR = (
    REPO_ROOT / "manually_generated" / "objects" / "extension-definition"
)

OBJECTS_BUNDLE_DIR = REPO_ROOT / "manually_generated" / "objects" / "bundle"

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
    "https://stix4doge.dogesec.com/stix4doge/" "objects/identity/dogesec.json"
)

STIX2EXTENSIONS_MARKING_DEFINITION_URL = (
    "https://stix4doge.dogesec.com/stix4doge/"
    "objects/marking-definition/stix2extensions.json"
)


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
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": ("python-urllib/3.11 stix2admiralty/0.1.0"),
                "Accept": "*/*",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Failed to load JSON from {url}") from exc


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

    information_extension_definition = read_json_from_url(INFO_EXTENSION_DEFINITION_URL)
    source_extension_definition = read_json_from_url(SOURCE_EXTENSION_DEFINITION_URL)
    dogesec_identity = read_json_from_url(DOGESEC_IDENTITY_URL)
    stix2extensions_marking_definition = read_json_from_url(
        STIX2EXTENSIONS_MARKING_DEFINITION_URL
    )

    marking_definitions = make_marking_definitions()

    for marking_definition, _type in marking_definitions:
        filename = OBJECTS_MARKING_DEFINITION_DIR / _type / (marking_definition['id'] + ".json")
        write_json(filename, marking_definition)

    for extension_definition in [
        information_extension_definition,
        source_extension_definition,
    ]:
        filename = OBJECTS_EXTENSION_DEFINITION_DIR / (
            extension_definition['id'] + ".json"
        )
        write_json(filename, extension_definition)

    bundle_objects = [
        dogesec_identity,
        stix2extensions_marking_definition,
        information_extension_definition,
        source_extension_definition,
        *(md[0] for md in marking_definitions),
    ]

    bundle = make_bundle(bundle_objects)
    bundle_file = OBJECTS_BUNDLE_DIR / f"{bundle['id']}.json"

    write_json(bundle_file, bundle)

    print(f"Wrote {len(marking_definitions)} marking-definition objects")
    print(f"Wrote bundle: {bundle_file}")
    print(f"Bundle ID: {bundle['id']}")


if __name__ == "__main__":
    main()
