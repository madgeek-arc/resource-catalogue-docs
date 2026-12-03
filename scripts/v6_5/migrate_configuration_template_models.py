"""
Migrate Configuration Template models (and instances) to the "empty skeleton" model structure.

Background
----------
Configuration Template models used to carry the instance's system fields (id, resourceId,
configurationTemplateId, nodePID, catalogueId, description) as model fields, plus a composite field called
'payload' whose sub-fields were the fields defined by the user in the form builder.

The form builder now starts from an EMPTY model (m-b-conftemp) and the user's fields are plain top-level fields of
the model. The backend stores them under the instance's 'payload', so the stored instance format does not change:

    { "id": ..., "resourceId": ..., "configurationTemplateId": ..., "nodePID": ..., "payload": { <user fields> } }

What this script does
---------------------
1. MODELS (model/*.json with resourceType 'configuration_template_instance'):
   - finds the top-level 'payload' composite field and replaces the section's fields with the payload's sub-fields
     (their parent/parentId is reset to null). Field names are kept, so the stored instance data stays valid.
   - drops the system-field entries (id, resourceId, configurationTemplateId, nodePID, catalogueId, description).
   - models without a 'payload' field (already migrated / empty skeletons) are left untouched, so the script can be
     re-run safely.
   - top-level fields that sit next to 'payload' and are not system fields (left by an interim builder version) are
     user fields too and are kept next to the hoisted ones.
   - a model is NOT changed, and is reported, when it has more than one 'payload' field, a multivalued 'payload', or
     when the resulting names clash with each other or with a reserved name
     (id, resourceId, configurationTemplateId, nodePID, catalogueId, payload).

2. INSTANCES (configuration_template_instance/*.json), published copies included:
   - user fields that sit next to 'payload' (or an instance without 'payload') are moved into 'payload'.
   - null items are removed from the arrays of 'payload' (e.g. "sets": [null] becomes "sets": []).
   - a top-level 'description' that is null is dropped (a stored instance with it would be wrapped twice if it was
     sent back to the API). A non-null one is left in place and reported.
   - an instance is NOT changed, and is reported, when a moved key already exists in 'payload' with another value.

Version history folders (model/<id>-version/, ...) are never touched.

The dump folder is modified in place (keep the original zip as a backup). The script is safe to re-run.

Usage:
    python3 migrate_configuration_template_models.py <dump_folder>             # migrate
    python3 migrate_configuration_template_models.py <dump_folder> --dry-run   # only report
    python3 migrate_configuration_template_models.py <dump_folder> -v          # list every migrated resource
"""

import argparse
import json
import os
import sys
from pathlib import Path

CONFIGURATION_TEMPLATE_INSTANCE = "configuration_template_instance"
PAYLOAD = "payload"
SYSTEM_FIELDS = ["id", "resourceId", "configurationTemplateId", "nodePID", "catalogueId"]
# fields of the legacy model that are dropped ('description' was an unused field next to the system fields)
LEGACY_SYSTEM_FIELDS = set(SYSTEM_FIELDS) | {"description"}
RESERVED_NAMES = set(SYSTEM_FIELDS) | {PAYLOAD}


def load(path: Path):
    wrapper = json.loads(path.read_text(encoding="utf-8"))
    return wrapper, json.loads(wrapper["payload"])


def save(path: Path, wrapper: dict, payload: dict) -> None:
    wrapper["payload"] = json.dumps(payload, ensure_ascii=False)
    path.write_text(json.dumps(wrapper, ensure_ascii=False, indent=2), encoding="utf-8")


def list_files(folder: Path):
    if not folder.is_dir():
        print(f"[WARN] No '{folder.name}' folder found under {folder.parent}", file=sys.stderr)
        return []
    return [f for f in sorted(folder.glob("*.json")) if f.name != "schema.json"]


# ----------------------------------------------------------------------------------------------------------------------
# models
# ----------------------------------------------------------------------------------------------------------------------

def sections_of(model: dict):
    """All sections of the model, sub-sections included."""
    stack = list(model.get("sections") or [])
    while stack:
        section = stack.pop(0)
        yield section
        stack = list(section.get("subSections") or []) + stack


def field_name(field: dict):
    return field.get("name") or field.get("id")


def migrate_model(model: dict):
    """
    Migrates the model in place.
    Returns (status, detail): status is 'migrated', 'unchanged' or 'skipped'.
    """
    top_level = []  # (section, field)
    for section in sections_of(model):
        for field in section.get("fields") or []:
            top_level.append((section, field))

    payload_fields = [(s, f) for s, f in top_level if field_name(f) == PAYLOAD]
    if not payload_fields:
        return "unchanged", "no 'payload' field (already migrated or empty)"
    if len(payload_fields) > 1:
        return "skipped", "more than one 'payload' field"

    container, payload_field = payload_fields[0]
    if (payload_field.get("typeInfo") or {}).get("multiplicity"):
        return "skipped", "'payload' is multivalued"

    # user fields that sit next to 'payload' (interim builder versions) belong to the same flat set
    extras = [f for s, f in top_level if f is not payload_field and field_name(f) not in LEGACY_SYSTEM_FIELDS]
    hoisted = (payload_field.get("subFields") or []) + extras
    names = [field_name(f) for f in hoisted]
    blank = [f.get("id") for f in hoisted if not field_name(f)]
    if blank:
        return "skipped", f"payload sub-fields without a name: {blank}"
    reserved = sorted({n for n in names if n in RESERVED_NAMES})
    if reserved:
        return "skipped", f"payload sub-fields use reserved names: {reserved}"
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        return "skipped", f"payload sub-fields with the same name: {duplicates}"

    for field in hoisted:
        field["parentId"] = None
        field["parent"] = None
    container["fields"] = hoisted
    # fields sitting in the other sections were hoisted (user fields) or dropped (system fields) as well
    for section in sections_of(model):
        if section is not container and section.get("fields"):
            section["fields"] = []

    detail = f"{len(hoisted)} field(s) hoisted: {names}" if hoisted else "payload was empty -> empty model"
    if extras:
        detail += f" (incl. {len(extras)} top-level field(s) that were next to 'payload')"
    return "migrated", detail


def run_models(dump_path: Path, apply: bool):
    results = []
    for path in list_files(dump_path / "model"):
        try:
            wrapper, model = load(path)
        except (json.JSONDecodeError, KeyError, UnicodeDecodeError) as exc:
            print(f"[WARN] Skipping model/{path.name}: {exc}", file=sys.stderr)
            continue
        if model.get("resourceType") != CONFIGURATION_TEMPLATE_INSTANCE:
            continue
        status, detail = migrate_model(model)
        if status == "migrated" and apply:
            save(path, wrapper, model)
        results.append((status, model.get("id"), path.name, detail))
    return results


# ----------------------------------------------------------------------------------------------------------------------
# instances
# ----------------------------------------------------------------------------------------------------------------------

def strip_null_items(value):
    """Removes null items from every list of the value (nested ones included). Returns (value, removed_count)."""
    if isinstance(value, list):
        removed = 0
        items = []
        for item in value:
            if item is None:
                removed += 1
                continue
            cleaned, count = strip_null_items(item)
            removed += count
            items.append(cleaned)
        return items, removed
    if isinstance(value, dict):
        removed = 0
        result = {}
        for key, item in value.items():
            result[key], count = strip_null_items(item)
            removed += count
        return result, removed
    return value, 0


def migrate_instance(instance: dict):
    """
    Migrates the instance in place.
    Returns (status, detail): status is 'migrated', 'unchanged' or 'skipped'.
    """
    payload = instance.get(PAYLOAD)
    if PAYLOAD in instance and not isinstance(payload, dict):
        return "skipped", "'payload' is not an object"

    changes = []
    moved = {}
    for key in list(instance.keys()):
        if key in SYSTEM_FIELDS or key == PAYLOAD:
            continue
        if key == "description":
            if instance[key] is None:
                changes.append("dropped null 'description'")
            else:
                print(f"    [NOTE] non-null top-level 'description' left in place: {instance[key]!r}")
            continue
        moved[key] = instance[key]

    target = dict(payload) if isinstance(payload, dict) else {}
    conflicts = [k for k, v in moved.items() if k in target and target[k] != v]
    if conflicts:
        return "skipped", f"top-level keys also in 'payload' with another value: {conflicts}"
    target.update({k: v for k, v in moved.items() if k not in target})
    if moved:
        changes.append(f"moved into payload: {sorted(moved)}")
    # a multivalued field saved with an empty entry is stored as [null]
    target, removed = strip_null_items(target)
    if removed:
        changes.append(f"removed {removed} null item(s) from arrays in payload")
    if PAYLOAD not in instance:
        changes.append("added missing 'payload'")
    if not changes:
        return "unchanged", ""

    # rebuild in a stable order: system fields, payload, anything left in place
    rebuilt = {k: instance[k] for k in SYSTEM_FIELDS if k in instance}
    rebuilt[PAYLOAD] = target
    for key, value in instance.items():
        if key in rebuilt or key in moved or (key == "description" and value is None):
            continue
        rebuilt[key] = value
    instance.clear()
    instance.update(rebuilt)
    return "migrated", "; ".join(changes)


def run_instances(dump_path: Path, apply: bool):
    results = []
    for path in list_files(dump_path / CONFIGURATION_TEMPLATE_INSTANCE):
        try:
            wrapper, payload = load(path)
        except (json.JSONDecodeError, KeyError, UnicodeDecodeError) as exc:
            print(f"[WARN] Skipping {CONFIGURATION_TEMPLATE_INSTANCE}/{path.name}: {exc}", file=sys.stderr)
            continue
        instance = payload.get("configurationTemplateInstance")
        if not isinstance(instance, dict):
            continue
        status, detail = migrate_instance(instance)
        if status == "migrated" and apply:
            save(path, wrapper, payload)
        results.append((status, instance.get("id"), path.name, detail))
    return results


# ----------------------------------------------------------------------------------------------------------------------
# report
# ----------------------------------------------------------------------------------------------------------------------

def report(title: str, results: list, applied: bool, verbose: bool) -> int:
    migrated = [r for r in results if r[0] == "migrated"]
    skipped = [r for r in results if r[0] == "skipped"]
    unchanged = len(results) - len(migrated) - len(skipped)
    verb = "migrated" if applied else "to migrate"
    print(f"{title}: {len(migrated)} {verb}, {unchanged} already up to date, {len(skipped)} need attention")
    if verbose:
        for _, resource_id, filename, detail in migrated:
            print(f"    {resource_id}  [{filename}]  {detail}")
    for _, resource_id, filename, detail in skipped:
        print(f"    SKIPPED {resource_id}  [{filename}]  {detail}")
    return len(skipped)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Migrate Configuration Template models and instances to the empty-skeleton model structure. "
                    "Runs in place on the dump folder: keep the original zip as a backup."
    )
    parser.add_argument("dump_path", help="Path to the (extracted) dump folder")
    parser.add_argument("--dry-run", action="store_true", help="Only report what would change")
    parser.add_argument("-v", "--verbose", action="store_true", help="List every migrated resource")
    args = parser.parse_args()

    dump_path = Path(args.dump_path)
    if not os.path.isdir(dump_path):
        print(f"Error: '{dump_path}' is not a directory", file=sys.stderr)
        sys.exit(1)

    apply = not args.dry_run
    if not apply:
        print("[DRY RUN] no file is modified.")

    skipped = report("Models   ", run_models(dump_path, apply), apply, args.verbose)
    skipped += report("Instances", run_instances(dump_path, apply), apply, args.verbose)

    if skipped:
        print(f"\n{skipped} resource(s) need manual attention (see above). Fix them and re-run: "
              f"the script is safe to run again.")
        sys.exit(2)
    print("\nDone.")


if __name__ == "__main__":
    main()
