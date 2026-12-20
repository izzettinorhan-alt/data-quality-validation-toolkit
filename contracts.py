"""Teaching model: explicit evidence identity, flat schema, compatibility."""
from collections import Counter
from dataclasses import dataclass
from typing import Mapping

@dataclass(frozen=True)
class Evidence:
    rule: str
    version: str
    snapshot: str
    status: str

def gate(snapshot, required, reports):
    """All expected rule/version pairs must have exactly one report."""
    if not required:
        return "HOLD", ["no-required-rules"]
    reports = list(reports)
    issues = []
    counts = Counter((e.rule,e.version) for e in reports if e.snapshot == snapshot)
    for rule, version in sorted(required.items()):
        matches = [e for e in reports if e.snapshot == snapshot
                   and e.rule == rule and e.version == version]
        if counts[rule,version] != 1:
            issues.append(f"{rule}:evidence-count={len(matches)}")
        elif matches[0].status != "PASS":
            issues.append(f"{rule}:status={matches[0].status}")
    return ("HOLD" if issues else "RELEASE"), issues

TYPE_MAP = {"string":str, "integer":int, "boolean":bool}

@dataclass(frozen=True)
class Field:
    kind: str
    required: bool = True
    nullable: bool = False
    def __post_init__(self):
        if self.kind not in TYPE_MAP:
            raise ValueError("unsupported field type")

@dataclass(frozen=True)
class Schema:
    fields: Mapping[str,Field]
    closed: bool = True

def validate(schema, record):
    if not isinstance(record, Mapping):
        return ["record:type"]
    errors = []
    for name,field in sorted(schema.fields.items()):
        if name not in record:
            if field.required:
                errors.append(f"{name}:absent")
        elif record[name] is None:
            if not field.nullable:
                errors.append(f"{name}:null")
        elif type(record[name]) is not TYPE_MAP[field.kind]:
            errors.append(f"{name}:type")
    if schema.closed:
        for name in sorted(set(record)-set(schema.fields)):
            errors.append(f"{name}:unknown")
    return errors

def compatible(writer, reader):
    """Conservative shape check: every writer-valid record reader-valid.
    Flat fields only. Open writers rejected as unproven.
    """
    issues=[]
    if not writer.closed:
        return ["open-writer:unproven"]
    for name, rf in sorted(reader.fields.items()):
        wf=writer.fields.get(name)
        if wf is None:
            if rf.required:
                issues.append(f"{name}:reader-requires")
            continue
        if rf.required and not wf.required:
            issues.append(f"{name}:writer-may-omit")
        if wf.nullable and not rf.nullable:
            issues.append(f"{name}:writer-may-null")
        if wf.kind != rf.kind:
            issues.append(f"{name}:type-change")
    if reader.closed:
        for name in sorted(set(writer.fields)-set(reader.fields)):
            issues.append(f"{name}:reader-rejects-extra")
    return issues
