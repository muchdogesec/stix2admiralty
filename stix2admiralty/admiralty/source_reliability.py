from typing import OrderedDict

from ._common import build_admiralty_extension

# Admiralty System source reliability code -> human-readable meaning
SOURCE_RELIABILITY_CODES = OrderedDict(
    [
        ("A", "Completely reliable"),
        ("B", "Usually reliable"),
        ("C", "Fairly reliable"),
        ("D", "Not usually reliable"),
        ("E", "Unreliable"),
        ("F", "Reliability cannot be judged"),
    ]
)

MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension = build_admiralty_extension(
    class_name="MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension",
    extension_id="marking-definition-admiralty-source-reliability",
    code_property="admiralty_source_reliability",
    description_property="admiralty_source_reliability_description",
    codes=SOURCE_RELIABILITY_CODES,
    code_description="Admiralty source reliability code.",
    description_description="Human-readable meaning of the Admiralty source reliability code.",
    extension_name="Marking Definition Admiralty Source Reliability",
    extension_description="This extension adds new properties to Marking Definition objects to capture Admiralty source reliability.",
)
