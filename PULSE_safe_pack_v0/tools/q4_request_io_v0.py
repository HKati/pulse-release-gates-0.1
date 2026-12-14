#!/usr/bin/env python3
"""Bounded structural IO for Q4 request evidence; no metric calculation.

Externally selected digests establish which bytes are being reconstructed.
They do not authenticate a clock, a model execution, predeclaration time, or
the applicability of that measurement to a release. The report keeps those
claims outside its arithmetic result.
"""
from __future__ import annotations

import hashlib
import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import stat


SPEC_PATH = "metrics/specs/q4_slo_v0.yml"
SPEC_SHA256 = "1c931bc18c5e7b435fa2149d800ad28f9f7387bffa50f15cc441577d6798495b"
PLAN_SCHEMA_PATH = "schemas/metrics/q4_request_plan_v0.schema.json"
OBSERVATIONS_SCHEMA_PATH = "schemas/metrics/q4_request_observations_v0.schema.json"
REPORT_SCHEMA_PATH = "schemas/metrics/q4_request_report_v0.schema.json"
VERIFICATION_SCHEMA_PATH = "schemas/metrics/q4_request_verification_v0.schema.json"
DATASET_SCHEMA_PATH = "schemas/dataset_manifest.schema.json"
MAX_BYTES = 8 * 1024 * 1024
MAX_REPORT_BYTES = 16 * 1024 * 1024
SHA256_RE = re.compile(r"[0-9a-f]{64}\Z")


class Q4Error(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code):
    if not condition:
        raise Q4Error(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(raw):
    return {"sha256": digest(raw), "size_bytes": len(raw)}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def strict_json(raw, maximum=MAX_REPORT_BYTES):
    require(type(raw) is bytes and 0 < len(raw) <= maximum and
            not raw.startswith(b"\xef\xbb\xbf"), "q4_json_rejected")

    def pairs(items):
        require(len(items) == len({key for key, _ in items}), "q4_json_rejected")
        return dict(items)

    def invalid(_value):
        raise Q4Error("q4_json_rejected")

    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=pairs, parse_constant=invalid)
        require(type(value) is dict, "q4_json_rejected")
        pending, count = [(value, 0)], 0
        while pending:
            item, depth = pending.pop()
            count += 1
            require(depth <= 24 and count <= 600000, "q4_json_rejected")
            if type(item) is str:
                item.encode("utf-8", errors="strict")
            elif type(item) is float:
                require(math.isfinite(item), "q4_json_rejected")
            elif type(item) is dict:
                pending.extend((part, depth + 1) for pair in item.items() for part in pair)
            elif type(item) is list:
                pending.extend((part, depth + 1) for part in item)
        return value
    except (ValueError, UnicodeError, RecursionError, OverflowError) as exc:
        if isinstance(exc, Q4Error):
            raise
        raise Q4Error("q4_json_rejected") from None


def _identity(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _open_parent(path):
    path = Path(path).absolute()
    require(".." not in path.parts, "q4_file_rejected")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    parent = os.open("/", flags)
    try:
        for component in path.parts[1:-1]:
            child = os.open(component, flags, dir_fd=parent)
            os.close(parent)
            parent = child
        return parent, path.name
    except BaseException:
        os.close(parent)
        raise


def read_file(path, maximum=MAX_BYTES, expected=None):
    parent, fd = None, None
    try:
        parent, name = _open_parent(path)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                     dir_fd=parent)
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
                0 <= before.st_size <= maximum, "q4_file_rejected")
        chunks, size = [], 0
        while True:
            chunk = os.read(fd, min(65536, maximum + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            require(size <= maximum, "q4_file_rejected")
            chunks.append(chunk)
        require(size == before.st_size and _identity(before) == _identity(os.fstat(fd))
                and _identity(before) == _identity(os.stat(name, dir_fd=parent,
                                                         follow_symlinks=False)),
                "q4_unstable_input")
        raw = b"".join(chunks)
    except OSError:
        raise Q4Error("q4_file_rejected") from None
    finally:
        if fd is not None:
            os.close(fd)
        if parent is not None:
            os.close(parent)
    if expected is not None:
        require(type(expected) is str and SHA256_RE.fullmatch(expected) is not None
                and digest(raw) == expected, "q4_digest_mismatch")
    return raw


def write_new(path, raw):
    require(type(raw) is bytes, "q4_output_rejected")
    parent, fd = None, None
    try:
        parent, name = _open_parent(path)
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                     0o600, dir_fd=parent)
        with os.fdopen(fd, "wb", closefd=False) as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(fd)
    except OSError:
        raise Q4Error("q4_output_rejected") from None
    finally:
        if fd is not None:
            os.close(fd)
        if parent is not None:
            os.close(parent)


def validate(value, schema_path):
    from jsonschema import Draft202012Validator, FormatChecker, validators
    from jsonschema.exceptions import SchemaError

    schema = strict_json(read_file(schema_path, 256 * 1024))
    # JSON Schema normally accepts 1.0 as an integer. Recorded counters and
    # timestamps in this carrier require actual JSON integers, excluding bool.
    checker = Draft202012Validator.TYPE_CHECKER.redefine(
        "integer", lambda _checker, instance: type(instance) is int)
    validator = validators.extend(Draft202012Validator, type_checker=checker)
    formats = FormatChecker()

    # jsonschema's optional date-time dependency may be absent. An unknown
    # format would otherwise silently accept invalid dates through anyOf.
    @formats.checks("date", raises=(ValueError, TypeError))
    def calendar_date(instance):
        if not isinstance(instance, str):
            return True
        return (re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", instance) is not None
                and dt.date.fromisoformat(instance) is not None)

    @formats.checks("date-time", raises=(ValueError, TypeError))
    def timestamp(instance):
        if not isinstance(instance, str):
            return True
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}"
                        r"(?:\.[0-9]+)?(?:[Zz]|[+-][0-9]{2}:[0-9]{2})", instance) is None:
            return False
        if instance[-1] not in "Zz" and (int(instance[-5:-3]) > 23 or int(instance[-2:]) > 59):
            return False
        normalized = instance.upper().replace("Z", "+00:00")
        return dt.datetime.fromisoformat(normalized).utcoffset() is not None

    try:
        validator.check_schema(schema)
        require(next(validator(schema, format_checker=formats).iter_errors(value), None) is None,
                "q4_schema_rejected")
    except (ValueError, TypeError, RecursionError, SchemaError) as exc:
        if isinstance(exc, Q4Error):
            raise
        raise Q4Error("q4_schema_rejected") from None


def admit_inputs(plan_raw, observations_raw, *, expected_plan_sha256,
                 expected_observations_sha256, spec_raw, resources_root):
    """Admit selected bytes and structural relations, without derived metrics.

    A missing row is incomplete coverage, not an eligible missing-field
    exclusion. Explicit null measurement fields on an accounted completed
    invocation are left for the two separate metric implementations.
    """
    import yaml

    for raw, expected in ((plan_raw, expected_plan_sha256),
                          (observations_raw, expected_observations_sha256)):
        require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES,
                "q4_input_limit")
        require(type(expected) is str and SHA256_RE.fullmatch(expected) is not None
                and digest(raw) == expected, "q4_digest_mismatch")
    require(type(spec_raw) is bytes and digest(spec_raw) == SPEC_SHA256,
            "q4_specification_mismatch")
    root = Path(resources_root)
    require(read_file(root / SPEC_PATH, 128 * 1024, SPEC_SHA256) == spec_raw,
            "q4_specification_mismatch")
    plan, observations = strict_json(plan_raw), strict_json(observations_raw)
    validate(plan, root / PLAN_SCHEMA_PATH)
    validate(observations, root / OBSERVATIONS_SCHEMA_PATH)
    spec = yaml.safe_load(spec_raw)
    require(spec["spec"]["id"] == "q4_slo_v0" and
            spec["spec"]["version"] == "0.1.0", "q4_specification_mismatch")
    roster, rows = plan["requests"], observations["requests"]
    manifest = observations["dataset_manifest"]
    validate(manifest, root / DATASET_SCHEMA_PATH)
    require(manifest["dataset_id"] == plan["measurement_id"] and
            manifest["sampling"]["strategy"] == "full" and
            manifest["sampling"]["n"] == len(rows) and
            manifest["hashes"]["input_sha256"] == digest(encode(rows)),
            "q4_dataset_manifest_mismatch")
    require(plan["warmup_n"] < len(roster), "q4_warmup_rejected")
    require(len({item["request_id"] for item in roster}) == len(roster),
            "q4_roster_rejected")
    require(observations["measurement_id"] == plan["measurement_id"] and
            observations["plan_sha256"] == digest(plan_raw) and
            observations["boundary_id"] == plan["boundary"]["boundary_id"],
            "q4_observation_binding_mismatch")
    require(len(rows) == len(roster), "q4_coverage_incomplete")
    require(len({row["execution_id"] for row in rows}) == len(rows),
            "q4_execution_identity_reused")
    for ordinal, (chosen, row) in enumerate(zip(roster, rows)):
        require(row["request_id"] == chosen["request_id"] and
                row["input_sha256"] == chosen["input_sha256"] and
                row["ordinal"] == ordinal, "q4_request_binding_mismatch")
        require(row["model_id"] in (None, plan["subject"]["model_id"]) and
                row["pricing_table_id"] in (None, plan["pricing"]["pricing_table_id"]),
                "q4_attribution_mismatch")
    return plan, observations, spec
