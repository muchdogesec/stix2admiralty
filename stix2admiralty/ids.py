import uuid
from typing import Union


NAMESPACE = uuid.UUID("9779a2db-f98c-5f4b-8d08-8ee04e02dbb5")


def deterministic_stix_id(stix_type: str, value: str) -> str:
    """Create a deterministic STIX ID using the Admiralty UUIDv5 namespace."""
    return f"{stix_type}--{uuid.uuid5(NAMESPACE, value)}"


def information_credibility_marking_id(code: Union[str, int]) -> str:
    return deterministic_stix_id(
        "marking-definition",
        f"marking-definition:admiralty:information-credibility:{code}:v1",
    )


def source_reliability_marking_id(code: str) -> str:
    return deterministic_stix_id(
        "marking-definition",
        f"marking-definition:admiralty:source-reliability:{code.upper()}:v1",
    )
