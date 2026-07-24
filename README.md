# stix2admiralty

This repository contains a small Python generator that builds STIX 2.1
`marking-definition` objects for the Admiralty source reliability and
information credibility scales, then packages them into a STIX bundle.

The importable package is [`stix2admiralty/`](stix2admiralty/), and the
entrypoint script is [`generate-objects.py`](generate-objects.py).

## What the script does

The script generates:

- 2 `extension-definition` objects (Admiralty information credibility and
  source reliability), built in-process from
  [`stix2admiralty/admiralty/`](stix2admiralty/admiralty/) -- no network access
  required
- 6 `marking-definition` objects for Admiralty information credibility (`1`-`6`)
- 6 `marking-definition` objects for Admiralty source reliability (`A`-`F`)
- 1 STIX `bundle` containing:
  - the DOGESEC identity object
  - the shared `stix2extensions` marking-definition object
  - the two extension-definition objects
  - all generated marking-definition objects

The generated objects are deterministic:

- object IDs are created with UUIDv5
- the `created` timestamp is fixed
- bundle contents are sorted before hashing
- the bundle ID only changes when the bundled object content changes

This makes the output stable across repeated runs, which is useful for version
control and downstream automation.

## Requirements

- Python 3.9 or newer
- The packages in [`requirements.txt`](requirements.txt) (`stix2extensions` and
  its dependencies), used to build the extension-definition objects in-process
- Network access to `stix4doge.dogesec.com` so the script can download the
  DOGESEC identity object and the shared `stix2extensions` marking-definition
  object bundled alongside the generated objects

Set up a virtual environment and install dependencies:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## External inputs

The script pulls these upstream STIX objects directly over the network:

- DOGESEC identity:
  [dogesec.json](https://raw.githubusercontent.com/muchdogesec/stix4doge/main/objects/identity/dogesec.json)
- `stix2extensions` marking-definition:
  [stix2extensions.json](https://raw.githubusercontent.com/muchdogesec/stix4doge/a74e8bb804de6e009b280c77908ff1526a07f952/objects/marking-definition/stix2extensions.json)

The two Admiralty extension-definition objects are **not** downloaded -- they
are built locally by [`stix2admiralty/admiralty/`](stix2admiralty/admiralty/)
using the `stix2extensions` automodel framework.

## Repository layout used for outputs

The script resolves output paths relative to the repository root and writes to
this structure:

```text
manually_generated/
  objects/
    extension-definition/
    marking-definition/
    bundle/
  schemas/
    properties/
  extension-definitions/
    properties/
```

`schemas/properties/` and `extension-definitions/properties/` hold the raw
JSON Schema and extension-definition files produced directly from the
`stix2admiralty/admiralty/` models (mirroring the layout used by the upstream
`stix2extensions` repo); `objects/extension-definition/` holds the same
extension-definition objects bundled alongside the marking-definitions.

If these directories do not exist, the script will create them.

## How to run it

From the repository root, using the project virtual environment:

```bash
PYTHONPATH=. .venv/bin/python3 generate-objects.py
```

The script builds the two extension-definition objects locally, downloads the
DOGESEC identity and `stix2extensions` marking-definition objects, and then
writes:

- the JSON Schema + extension-definition property files to
  `manually_generated/schemas/properties/` and
  `manually_generated/extension-definitions/properties/`
- the two `extension-definition` JSON files to
  `manually_generated/objects/extension-definition/`
- individual `marking-definition` JSON files to
  `manually_generated/objects/marking-definition/`
- a bundle file to
  `manually_generated/objects/bundle/bundle--<uuid>.json`

Example output:

```text
Wrote /path/to/repo/manually_generated/schemas/properties/marking-definition-admiralty-information-credibility.json
Wrote /path/to/repo/manually_generated/extension-definitions/properties/marking_definition_admiralty_information_credibility.json
Wrote /path/to/repo/manually_generated/schemas/properties/marking-definition-admiralty-source-reliability.json
Wrote /path/to/repo/manually_generated/extension-definitions/properties/marking_definition_admiralty_source_reliability.json
Wrote 12 marking-definition objects
Wrote bundle: /path/to/repo/manually_generated/objects/bundle/bundle--<uuid>.json
Bundle ID: bundle--...
```

## How it works

### 1. Static metadata

The script defines fixed values for:

- a UUID namespace used to generate deterministic STIX IDs
- a fixed `created` timestamp: `2020-01-01T00:00:00.000Z`
- STIX `spec_version`: `2.1`
- the `created_by_ref`
- the two extension-definition IDs used in generated objects, read from the
  locally built extension-definition objects (see below) rather than hardcoded
- the raw URLs for the two upstream input objects (identity and
  `stix2extensions` marking-definition) that are still fetched over the network

### 2. Admiralty code maps

Two in-memory dictionaries define the generated content:

- `INFORMATION_CREDIBILITY`
  - `1` = Confirmed by other sources
  - `2` = Probably true
  - `3` = Possibly true
  - `4` = Doubtful
  - `5` = Improbable
  - `6` = Truth cannot be judged
- `SOURCE_RELIABILITY`
  - `A` = Completely reliable
  - `B` = Usually reliable
  - `C` = Fairly reliable
  - `D` = Not usually reliable
  - `E` = Unreliable
  - `F` = Reliability cannot be judged

### 3. Deterministic STIX object generation

For each Admiralty code, the script builds a `marking-definition` object with:

- a deterministic STIX ID
- a human-readable `name` including the code and description
- an `extensions` block containing the Admiralty-specific code and description
- two fixed `object_marking_refs`

Information credibility and source reliability objects use different
extension-definition IDs and different extension property names.

### 4. File naming

Each generated marking definition is written to a separate JSON file named
after the STIX object ID:

- `marking-definition--<uuid>.json`

This keeps filenames stable and directly traceable to the object they contain.

### 5. Bundle creation

The script then creates a STIX bundle containing:

- the downloaded DOGESEC identity object
- the downloaded `stix2extensions` marking-definition object
- the two locally built extension-definition objects
- all generated marking-definition objects

Before assigning a bundle ID, it:

1. sorts all bundled objects by ID
2. serializes them into canonical JSON
3. hashes that JSON with SHA-256
4. uses the hash as input to a deterministic UUIDv5 bundle ID

This means the bundle ID is content-derived and reproducible.

## Outputs

After a successful run, you should have:

```text
manually_generated/objects/extension-definition/
  extension-definition--<uuid>.json
  extension-definition--<uuid>.json

manually_generated/objects/marking-definition/
  marking-definition--<uuid>.json
  marking-definition--<uuid>.json
  ...

manually_generated/objects/bundle/
  bundle--<uuid>.json
```

## Package layout

- [`stix2admiralty/objects.py`](stix2admiralty/objects.py) -- builds the
  Admiralty `marking-definition` objects
- [`stix2admiralty/ids.py`](stix2admiralty/ids.py) -- deterministic STIX ID
  helpers
- [`stix2admiralty/admiralty/`](stix2admiralty/admiralty/) -- builds the two
  Admiralty `extension-definition` objects locally via the `stix2extensions`
  automodel framework (no network access)


## Development / tests

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
PYTHONPATH=. .venv/bin/pytest
```

## Support

[Minimal support provided via the DOGESEC community](https://community.dogesec.com).

## License

[Apache 2.0](/LICENSE).

## Useful supporting links

* [Representing Admiralty Codes in STIX Without Giving Up Interoperability](https://www.dogesec.com/blog/representing_admiralty_codes_in_stix/)