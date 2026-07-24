"""Shared factory for the Admiralty System marking-definition property extensions.

These extensions are not part of the official stix2extensions package (there is no
plan to standardise them), so they live here at the repo root instead of under
stix2extensions/definitions/, and are generated into manually_generated/ by
generate.py in this directory rather than by the package-wide generate_all.py.
"""

from datetime import UTC, datetime
from typing import OrderedDict

from pydantic import ConfigDict
from stix2.properties import EnumProperty

from stix2extensions.automodel import (
    AutomodelExtensionBase,
    automodel,
    extend_property,
)
from stix2extensions.automodel.property_extension import (
    CustomPropertyExtension,
    ExtensionTypes,
)

SCHEMA_BASE = "https://downloads.ctibutler.com/admiralty-codes/schemas/"

BASE_SCHEMA_REF = "https://raw.githubusercontent.com/oasis-open/cti-stix2-json-schemas/master/schemas/sdos/marking-definition.json"


def build_admiralty_extension(
    *,
    class_name: str,
    extension_id: str,
    code_property: str,
    description_property: str,
    codes: "OrderedDict[str, str]",
    code_description: str,
    description_description: str,
    extension_name: str,
    extension_description: str,
):
    """Build a Marking Definition property-extension correlating a code to a
    fixed human-readable description of that code (e.g. Admiralty System
    reliability/credibility ratings).
    """
    code_example, description_example = next(iter(codes.items()))
    _extension_name = extension_name
    _extension_description = extension_description

    def _add_conditionals(schema, model):
        # description_property is derived from code_property; encode that
        # correlation as JSON Schema if/then pairs since a plain enum can't
        # express a cross-field constraint.
        schema["allOf"] = [
            {
                "if": {
                    "properties": {code_property: {"const": code}},
                    "required": [code_property],
                },
                "then": {
                    "properties": {description_property: {"const": description}},
                },
            }
            for code, description in codes.items()
        ]

    @automodel
    @CustomPropertyExtension(
        extension_id=extension_id,
        properties=OrderedDict(
            [
                (
                    code_property,
                    extend_property(
                        EnumProperty(allowed=list(codes), required=True),
                        description=code_description,
                        examples=[code_example],
                    ),
                ),
                (
                    description_property,
                    extend_property(
                        EnumProperty(allowed=list(codes.values())),
                        description=description_description,
                        examples=[description_example],
                    ),
                ),
            ]
        ),
        extension_type=ExtensionTypes.PROPERTY_EXTENSION,
    )
    class _Extension(AutomodelExtensionBase):
        # additionalProperties: false + the if/then correlation above, both
        # applied to the generated JSON Schema via pydantic's model_config.
        model_config = ConfigDict(
            extra="forbid",
            json_schema_extra=_add_conditionals,
        )
        base_schema_ref = BASE_SCHEMA_REF
        schema_base = SCHEMA_BASE
        extension_name = _extension_name
        extension_description = _extension_description
        extension_created = datetime(2020, 1, 1, tzinfo=UTC)
        extension_modified = datetime(2020, 1, 1, tzinfo=UTC)
        extension_version = "1.0"

    _Extension.__name__ = class_name
    _Extension.__qualname__ = class_name
    return _Extension
