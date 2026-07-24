"""Canonical Admiralty marking-definition object generation."""

from .admiralty import (
    MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension,
    MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension,
)
from .ids import (
    information_credibility_marking_id,
    source_reliability_marking_id,
)

CREATED = "2020-01-01T00:00:00.000Z"
SPEC_VERSION = "2.1"
CREATED_BY_REF = "identity--9779a2db-f98c-5f4b-8d08-8ee04e02dbb5"

INFO_EXTENSION_DEFINITION_ID = (
    MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension.extension_definition[
        "id"
    ]
)
SOURCE_EXTENSION_DEFINITION_ID = (
    MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension.extension_definition[
        "id"
    ]
)

OBJECT_MARKING_REFS = [
    "marking-definition--94868c89-83c2-464b-929b-a1a8aa3c8487",
    "marking-definition--60c0f466-511a-5419-9f7e-4814e696da40",
]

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


def make_information_credibility_marking(code: str, description: str) -> dict:
    name = f"Admiralty Information Credibility: {code} - {description}"

    return {
        "type": "marking-definition",
        "spec_version": SPEC_VERSION,
        "id": information_credibility_marking_id(code),
        "created": CREATED,
        "created_by_ref": CREATED_BY_REF,
        "name": name,
        "extensions": {
            INFO_EXTENSION_DEFINITION_ID: {
                "extension_type": "property-extension",
                "admiralty_information_credibility": code,
                "admiralty_information_credibility_description": description,
            }
        },
        "object_marking_refs": list(OBJECT_MARKING_REFS),
    }


def make_source_reliability_marking(code: str, description: str) -> dict:
    name = f"Admiralty Source Reliability: {code} - {description}"

    return {
        "type": "marking-definition",
        "spec_version": SPEC_VERSION,
        "id": source_reliability_marking_id(code),
        "created": CREATED,
        "created_by_ref": CREATED_BY_REF,
        "name": name,
        "extensions": {
            SOURCE_EXTENSION_DEFINITION_ID: {
                "extension_type": "property-extension",
                "admiralty_source_reliability": code,
                "admiralty_source_reliability_description": description,
            }
        },
        "object_marking_refs": list(OBJECT_MARKING_REFS),
    }


def make_marking_definitions() -> list[dict]:
    objects = [
        (make_information_credibility_marking(code, description), "information-credibility")
        for code, description in INFORMATION_CREDIBILITY.items()
    ]
    objects.extend(
        (make_source_reliability_marking(code, description), "source-reliability")
        for code, description in SOURCE_RELIABILITY.items()
    )
    return sorted(objects, key=lambda obj: obj[0]["id"])
