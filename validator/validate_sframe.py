#!/usr/bin/env python3
"""
validator/validate_sframe.py

Reference validator for the .sframe schema (v0.1-draft), written in Python
with no R dependency, to demonstrate the schema is usable outside the R
ecosystem it originates from. Requires: jsonschema (pip install jsonschema).

Usage:
    python validate_sframe.py <path-to-sframe.json>

It also takes the JSON files of a surveyframe 0.6 study bundle (bundle.json,
ai_log.json and review or pilot records). For a bundle.json it recomputes the
chain and hashes each listed file beside it. It does not check a signature.

Exit code 0 on schema-valid input, 1 otherwise. Chain-integrity checks (layer
ordering, hash linkage) are reported separately from schema validity, since
an object can be schema-valid with an incomplete chain (fewer than five
layers present) without being invalid.
"""

import sys
import hashlib
import json
import pathlib

try:
    import jsonschema
except ImportError:
    sys.exit("This validator requires the 'jsonschema' package: pip install jsonschema")

SCHEMA_DIR = pathlib.Path(__file__).parent.parent / "schema"
SCHEMA_PATH = SCHEMA_DIR / "sframe.schema.json"
INSTRUMENT_SCHEMA_PATH = SCHEMA_DIR / "sframe-instrument.schema.json"

# Two conformance profiles, checked in order. "instrument" is what
# surveyframe's write_sframe() emits today; "full" is the complete five-layer
# provenance chain, which no implementation writes yet. A file is valid if it
# conforms to either. Reporting a flat pass/fail against the full profile
# alone rejected every real file the reference implementation writes.
PROFILES = [("instrument", INSTRUMENT_SCHEMA_PATH), ("full", SCHEMA_PATH)]

# The JSON files surveyframe 0.6 writes beside or around a .sframe file, each
# told by the first field it names itself in.
RECORDS = {
    ("bundle", "surveyframe study bundle"): "sframe-bundle.schema.json",
    ("record", "surveyframe review record"): "sframe-review.schema.json",
    ("record", "surveyframe pilot record"): "sframe-pilot.schema.json",
    ("ledger", "surveyframe AI-disclosure ledger"): "sframe-ai-log.schema.json",
}
LAYER_ORDER = ["instrument", "version", "response", "analysis_reporting", "verification_manifest"]


def load_schema(path=SCHEMA_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_profile(instance):
    """Pick the profile to validate against from the object's own shape,
    so the error messages name real problems instead of profile mismatch."""
    if "layers" in instance or "sframe_schema_version" in instance:
        return "full"
    return "instrument"


def validate_schema(instance, schema):
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: [str(p) for p in e.path])
    return errors


def check_chain(instance):
    """Report per-layer chain status. Not a schema check: a partial chain
    (fewer than five layers present) is schema-valid but incomplete."""
    layers = instance.get("layers", {})
    status = {}
    previous_hash = None
    for name in LAYER_ORDER:
        layer = layers.get(name)
        if layer is None:
            status[name] = "absent"
            continue
        if previous_hash is not None and layer.get("previous_hash") != previous_hash:
            status[name] = "chain-broken"
        else:
            status[name] = "linked"
        previous_hash = layer.get("hash")
    return status


def detect_record(instance):
    """The name and schema of a surveyframe 0.6 file, or None for a .sframe."""
    for (field, name), schema in RECORDS.items():
        if isinstance(instance, dict) and instance.get(field) == name:
            return name, SCHEMA_DIR / schema
    return None


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def check_bundle(instance, folder):
    """Problems in a schema-valid bundle: component order, chain and files."""
    problems = []
    components = instance["components"]
    places = [instance["order"].index(c["component"]) for c in components]
    if places != sorted(places):
        problems.append("the components are out of order")
    step = sha256_hex(instance["genesis"].encode("utf-8"))
    for c in components:
        step = sha256_hex((step + c["sha256"]).encode("ascii"))
        if c["chain"] != step:
            problems.append(f"{c['file']}: its chain value does not match")
        path = folder / c["file"]
        if not path.is_file():
            problems.append(f"{c['file']}: the file is missing")
        elif sha256_hex(path.read_bytes()) != c["sha256"]:
            problems.append(f"{c['file']}: the file has changed since the bundle was made")
    if instance["root"] != step:
        problems.append("root does not match the chain")
    return problems


def report_record(instance, target, name, path):
    errors = validate_schema(instance, load_schema(path))
    if errors:
        print(f"SCHEMA INVALID ({name}): {target}")
        for e in errors:
            print(f"  - {'.'.join(str(p) for p in e.path)}: {e.message}")
        return 1
    print(f"SCHEMA VALID ({name}): {target}")
    if name != "surveyframe study bundle":
        return 0
    problems = check_bundle(instance, target.parent)
    for p in problems:
        print(f"  - {p}")
    print("BUNDLE INTEGRITY: " + ("FAILED" if problems else "every listed file and the chain match"))
    print("Signature: " + ("present, not checked here" if "signature" in instance else "none"))
    return 1 if problems else 0


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)

    target = pathlib.Path(sys.argv[1])
    with open(target, "r", encoding="utf-8") as f:
        instance = json.load(f)

    record = detect_record(instance)
    if record:
        sys.exit(report_record(instance, target, *record))

    profile = detect_profile(instance)
    path = dict(PROFILES)[profile]
    errors = validate_schema(instance, load_schema(path))

    if errors:
        print(f"SCHEMA INVALID ({profile} profile): {target}")
        for e in errors:
            print(f"  - {'.'.join(str(p) for p in e.path)}: {e.message}")
        sys.exit(1)

    print(f"SCHEMA VALID ({profile} profile): {target}")
    if profile == "instrument":
        fmt = instance.get("sframe_format", "unset")
        n_items = len(instance.get("items", []))
        n_scales = len(instance.get("scales", []))
        n_plan = len(instance.get("analysis_plan", []))
        print(f"Format version: {fmt}")
        print(f"  - items: {n_items}, scales: {n_scales}, declared analyses: {n_plan}")
        print("Lifecycle stage: 1/5 (instrument declared; response, "
              "analysis/reporting and manifest layers not present)")
        sys.exit(0)

    chain = check_chain(instance)
    n_present = sum(1 for v in chain.values() if v != "absent")
    print(f"Lifecycle stage: {n_present}/5")
    for name, state in chain.items():
        print(f"  - {name}: {state}")

    if any(state == "chain-broken" for state in chain.values()):
        print("CHAIN INTEGRITY: FAILED (a present layer's previous_hash does not match)")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
