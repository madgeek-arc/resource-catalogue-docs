#!/usr/bin/env python3
"""Generates the LinkML schemas of this folder from the resource-catalogue sources.

Structure and `required` come from the generated JSON schemas
(resource-catalogue-model/src/main/resources/schemas/json/<Class>-schema.json).
Descriptions, URL/e-mail/date patterns, select/radio values and vocabulary hints come from the
dynamic form models (resource-catalogue-service/src/main/resources/models/m-b-*.json), matched by field path.

Usage: generate_schemas.py <resource-catalogue repo> <output dir (v6_4_0)>
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

# (json schema class, form model, output file)
RESOURCES = [
    ("Adapter", "m-b-adapter", "adapter"),
    ("Catalogue", "m-b-catalogue", "catalogue"),
    ("Datasource", "m-b-datasource", "datasource"),
    ("DeployableApplication", "m-b-deployable", "deployable_application"),
    ("InteroperabilityRecord", "m-b-guidelines", "interoperability_record"),
    ("Organisation", "m-b-organisation", "organisation"),
    ("ResourceInteroperabilityRecord", "m-b-rir", "resource_interoperability_record"),
    ("Service", "m-b-service", "service"),
    ("TrainingResource", "m-b-training", "training_resource"),
    ("Vocabulary", None, "vocabulary"),
]

URL_PATTERN = r"^https?://\S+$"
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
DATE_PATTERN = r"^\d{4}-\d{2}-\d{2}(T.*)?$"
JSON_TO_LINKML = {"string": "string", "integer": "integer", "number": "float", "boolean": "boolean"}


class Str(str):
    """Marks a string to be dumped as a YAML block scalar."""


yaml.add_representer(
    Str, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style="|" if "\n" in v else None),
    Dumper=yaml.SafeDumper)


def pascal(name):
    return name[:1].upper() + name[1:]


def form_fields(model):
    """Flattens a form model into {dotted.path: field}."""
    out = {}

    def fields(fs, prefix=""):
        for f in fs:
            out[prefix + f["id"]] = f
            fields(f.get("subFields") or [], prefix + f["id"] + ".")

    def sections(ss):
        for s in ss:
            fields(s.get("fields") or [])
            sections(s.get("subSections") or [])

    sections(model.get("sections") or [])
    return out


def resolve(node, defs):
    while "$ref" in node:
        node = defs[node["$ref"].split("/")[-1]]
    return node


class Builder:
    def __init__(self, root_name, schema, form):
        self.root_name = root_name
        self.schema = schema
        self.defs = schema.get("$defs", {})
        self.form = form
        self.classes = {}
        self.enums = {}

    def build(self):
        self.object_class(self.root_name, self.schema, "", True)
        return self.classes, self.enums

    def object_class(self, cls_name, node, path, root=False):
        required = set(node.get("required", []))
        attrs = {}
        for prop, raw in node.get("properties", {}).items():
            attrs[prop] = self.attribute(cls_name, prop, raw, path + prop, prop in required)
        cls = {"description": f"{cls_name} object.", "attributes": attrs}
        if root:
            cls["tree_root"] = True
        self.classes[cls_name] = cls

    def attribute(self, cls_name, prop, raw, path, required):
        node = resolve(raw, self.defs)
        multivalued = node.get("type") == "array"
        if multivalued:
            node = resolve(node["items"], self.defs)
        form = self.form.get(path)
        attr = {}
        desc = ((form or {}).get("form") or {}).get("description", {}) or {}
        if desc.get("text"):
            attr["description"] = Str(re.sub(r"\s+", " ", desc["text"]).strip())
        t = node.get("type")
        if t == "object" and "properties" in node:
            child = cls_name + pascal(prop)
            self.object_class(child, node, path + ".", False)
            attr["range"] = child
        elif t == "object" or (isinstance(t, str) and t.startswith("Map")):
            attr["range"] = "Any"
        else:
            attr["range"] = JSON_TO_LINKML.get(t, "string")
            self.constrain(attr, cls_name, prop, node, form)
        if multivalued:
            attr["multivalued"] = True
        if required:
            attr["required"] = True
        return attr

    def constrain(self, attr, cls_name, prop, node, form):
        if "enum" in node:
            self.set_enum(attr, cls_name, prop, node["enum"])
        if not form:
            return
        ti = form["typeInfo"]
        props = ti.get("properties") or {}
        ftype = ti["type"]
        if attr["range"] != "string":
            return
        if ftype == "url":
            attr["pattern"] = URL_PATTERN
        elif ftype == "email":
            attr["pattern"] = EMAIL_PATTERN
        elif ftype == "date":
            attr["pattern"] = DATE_PATTERN
        elif ftype == "select":
            self.set_enum(attr, cls_name, prop, [v["id"] for v in ti.get("values") or []])
        elif ftype == "vocabulary":
            self.vocabulary(attr, props)
        # min/maxLength are only UI hints in the form models, so they are not enforced here.

    def vocabulary(self, attr, props):
        url = props.get("url", "")
        if "/vocabulary/types/" in url:
            vtype = unquote(url.split("/vocabulary/types/")[1].split("?")[0])
            note = f"Controlled vocabulary: {vtype}."
            attr.setdefault("annotations", {})["vocabulary"] = vtype
        else:
            note = f"Identifier of an existing resource (see {url.split('?')[0]})."
        attr["description"] = Str((attr.get("description", "") + "\n" + note).strip())

    def set_enum(self, attr, cls_name, prop, values):
        if not values:
            return
        name = f"{cls_name}{pascal(prop)}Enum"
        self.enums[name] = {"permissible_values": {v: {} for v in values}}
        attr["range"] = name


def main(repo, out):
    repo, out = Path(repo), Path(out)
    json_dir = repo / "resource-catalogue-model/src/main/resources/schemas/json"
    model_dir = repo / "resource-catalogue-service/src/main/resources/models"
    (out / "schemas/core").mkdir(parents=True, exist_ok=True)
    for cls, model, fname in RESOURCES:
        schema = json.loads((json_dir / f"{cls}-schema.json").read_text())
        form = form_fields(json.loads((model_dir / f"{model}.json").read_text())) if model else {}
        classes, enums = Builder(cls, schema, form).build()
        doc = {
            "id": f"https://github.com/madgeek-arc/resource-catalogue-docs/linkml/v6_4_0/{fname}",
            "name": f"{cls}Schema",
            "description": f"Schema representing the {cls} object (resource-catalogue v6).",
            "prefixes": {"linkml": "https://w3id.org/linkml/"},
            "default_prefix": "rc",
            "imports": ["linkml:types"],
            "classes": classes,
        }
        doc["prefixes"]["rc"] = f"https://github.com/madgeek-arc/resource-catalogue-docs/linkml/v6_4_0/{fname}/"
        if enums:
            doc["enums"] = enums
        (out / "schemas/core" / f"{fname}.yaml").write_text(
            yaml.dump(doc, Dumper=yaml.SafeDumper, sort_keys=False, width=100, allow_unicode=True))
        print("wrote", fname)


if __name__ == "__main__":
    main(*sys.argv[1:3])
