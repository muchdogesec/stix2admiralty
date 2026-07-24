from typing import OrderedDict

from ._common import build_admiralty_extension

# Admiralty System information credibility code -> human-readable meaning
INFORMATION_CREDIBILITY_CODES = OrderedDict(
    [
        ("1", "Confirmed by other sources"),
        ("2", "Probably true"),
        ("3", "Possibly true"),
        ("4", "Doubtful"),
        ("5", "Improbable"),
        ("6", "Truth cannot be judged"),
    ]
)

MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension = build_admiralty_extension(
    class_name="MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension",
    extension_id="marking-definition-admiralty-information-credibility",
    code_property="admiralty_information_credibility",
    description_property="admiralty_information_credibility_description",
    codes=INFORMATION_CREDIBILITY_CODES,
    code_description="Admiralty information credibility code.",
    description_description="Human-readable meaning of the Admiralty information credibility code.",
    extension_name="Marking Definition Admiralty Information Credibility",
    extension_description="This extension adds new properties to Marking Definition objects to capture Admiralty information credibility.",
)
