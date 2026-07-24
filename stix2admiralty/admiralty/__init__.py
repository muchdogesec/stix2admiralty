"""Locally generated Admiralty System extension-definition objects.

These extension-definitions are not part of the official ``stix2extensions``
package (there is no plan to standardise them), so they are built here
in-process using the ``stix2extensions`` automodel framework instead of being
downloaded over the network at generation time.
"""

from .information_credibility import (
    MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension,
)
from .source_reliability import (
    MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension,
)

__all__ = [
    "MarkingDefinitionAdmiraltyInformationCredibilityPropertyExtension",
    "MarkingDefinitionAdmiraltySourceReliabilityPropertyExtension",
]
