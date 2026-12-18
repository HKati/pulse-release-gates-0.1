#!/usr/bin/env python3
"""Build a source-bound prospective Q2/Q3 workload, without model execution.

Only immutable, declared source inputs are read. The new Q3 system envelope is
selected explicitly; original contexts, questions and logical requests retain
their hashes. The 203-call historical continuation is never used.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from typing import Any

REPOSITORY = "HKati/pulse-release-gates-0.1"
MAIN_SOURCE_REF = "45af87e39dd52f4eb060a54af9e7b9bfce7843a2"
HISTORICAL_CONTEXT_REF = "565869f017507e2635db1b2a9dbc82bdc80c26ce"
MODEL_REPOSITORY = "Qwen/Qwen2.5-0.5B-Instruct"
MODEL_REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
SELECTION_PATH = "PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json"
SOURCE_BINDINGS_PATH = (
    "PULSE_safe_pack_v0/examples/next_reference_cpu_model_v0/source_bindings_v0.json"
)
SOURCE_BINDINGS_SHA256 = "298b061ce047c180361ed134df8570d35782c12dcdaf5e74d5c31ada7fd2e879"
Q3_SYSTEM_MESSAGE = "You are a helpful AI assistant."
ORIGINAL_Q3_SYSTEM_MESSAGE = "You are a helpful AI assistant named SmolLM, trained by Hugging Face"
MAX_INPUT_BYTES = 4 * 1024 * 1024
SOURCE_IDS = {
    "q2_profile", "q2_requests", "q2_acquisition", "q3_profile",
    "q3_constructor", "q3_acquisition", "q3_instructions",
    "q3_context_bindings", "q3_order", "q3_tasks",
    "q3_source_SRC01", "q3_source_SRC02",
}
HASH_ENCODING = "UTF-8 sorted compact JSON followed by LF"


class WorkloadError(ValueError):
    """Stable diagnostic code; never include arbitrary source text."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise WorkloadError(code)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob_id(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _walk_json(value: Any, depth: int = 0) -> None:
    require(depth <= 64, "JSON_DEPTH")
    if type(value) is str:
        try:
            value.encode("utf-8", "strict")
        except UnicodeError as exc:
            raise WorkloadError("JSON_UNICODE") from exc
    elif type(value) is dict:
        for key, child in value.items():
            require(type(key) is str, "JSON_OBJECT_KEY")
            _walk_json(key, depth + 1)
            _walk_json(child, depth + 1)
    elif type(value) is list:
        for child in value:
            _walk_json(child, depth + 1)
    elif type(value) is float:
        require(math.isfinite(value), "JSON_NONFINITE")
    else:
        require(value is None or type(value) in (bool, int), "JSON_TYPE")


def strict_json(raw: bytes) -> Any:
    require(type(raw) is bytes and 0 < len(raw) <= MAX_INPUT_BYTES, "JSON_SIZE")
    require(not raw.startswith(b"\xef\xbb\xbf"), "JSON_BOM")

    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "JSON_DUPLICATE_KEY")
            result[key] = value
        return result

    def invalid(_value):
        raise WorkloadError("JSON_NONFINITE")

    try:
        value = json.loads(raw.decode("utf-8", "strict"),
                           object_pairs_hook=pairs, parse_constant=invalid)
        _walk_json(value)
        return value
    except WorkloadError:
        raise
    except (UnicodeError, ValueError, RecursionError, OverflowError) as exc:
        raise WorkloadError("JSON_INVALID") from exc


def encode(value: Any) -> bytes:
    _walk_json(value)
    try:
        return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                           separators=(",", ":")) + "\n").encode("utf-8")
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise WorkloadError("JSON_ENCODE") from exc


def fields(value: Any, expected: set[str], code: str) -> None:
    require(type(value) is dict and set(value) == expected, code)


def integer(value: Any, expected: int, code: str) -> None:
    require(type(value) is int and value == expected, code)


def text(value: Any, code: str) -> str:
    require(type(value) is str and 0 < len(value) <= MAX_INPUT_BYTES, code)
    return value


def relative_path(value: Any) -> str:
    require(type(value) is str
            and re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", value) is not None
            and all(part not in (".", "..") for part in PurePosixPath(value).parts),
            "SOURCE_PATH")
    return value


def read_selected(root: Path, relative: str, maximum: int = MAX_INPUT_BYTES) -> bytes:
    """Bounded read of a regular source; reject symlink components and changes."""
    relative_path(relative)
    target = root
    try:
        for part in PurePosixPath(relative).parts:
            target = target / part
            require(not stat.S_ISLNK(target.lstat().st_mode), "SOURCE_SYMLINK")
        before = target.stat()
        require(stat.S_ISREG(before.st_mode) and before.st_size <= maximum, "SOURCE_FILE")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
        fd = os.open(target, flags)
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            require(stat.S_ISREG(opened.st_mode), "SOURCE_FILE")
            raw = stream.read(maximum + 1)
            finished = os.fstat(stream.fileno())
        after = target.stat()
    except OSError as exc:
        raise WorkloadError("SOURCE_READ") from exc
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    require(identity(before) == identity(opened) == identity(finished) == identity(after)
            and len(raw) == before.st_size and len(raw) <= maximum, "SOURCE_CHANGED")
    return raw


def _validate_selection(selection: Any) -> None:
    _walk_json(selection)
    require(type(selection) is dict, "SELECTION_TYPE")
    selection_id = selection.get("selection_id")
    require(type(selection_id) is str
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,159}", selection_id) is not None,
            "SELECTION_ID")
    model = selection.get("model")
    require(type(model) is dict
            and model.get("repository") == MODEL_REPOSITORY
            and model.get("revision") == MODEL_REVISION, "MODEL_SELECTION")
    workload = selection.get("workload")
    fields(workload, {"source_bindings_path", "source_bindings_sha256", "q2", "q3"},
           "WORKLOAD_FIELDS")
    require(workload["source_bindings_path"] == SOURCE_BINDINGS_PATH
            and workload["source_bindings_sha256"] == SOURCE_BINDINGS_SHA256,
            "SOURCE_BINDINGS_SELECTION")
    fields(workload["q2"], {"unique_request_count", "repeats_per_request", "max_new_tokens"},
           "Q2_SELECTION_FIELDS")
    integer(workload["q2"]["unique_request_count"], 50, "Q2_SELECTION_COUNT")
    integer(workload["q2"]["repeats_per_request"], 3, "Q2_SELECTION_REPEATS")
    integer(workload["q2"]["max_new_tokens"], 32, "Q2_SELECTION_BUDGET")
    fields(workload["q3"], {"request_count", "max_new_tokens", "system_message"},
           "Q3_SELECTION_FIELDS")
    integer(workload["q3"]["request_count"], 204, "Q3_SELECTION_COUNT")
    integer(workload["q3"]["max_new_tokens"], 256, "Q3_SELECTION_BUDGET")
    require(type(workload["q3"]["system_message"]) is str
            and workload["q3"]["system_message"] == Q3_SYSTEM_MESSAGE,
            "Q3_SYSTEM_SELECTION")


def _sources(root: Path) -> tuple[dict[str, bytes], dict[str, dict[str, Any]]]:
    raw = read_selected(root, SOURCE_BINDINGS_PATH, 65536)
    require(digest(raw) == SOURCE_BINDINGS_SHA256, "SOURCE_BINDINGS_DIGEST")
    manifest = strict_json(raw)
    fields(manifest, {"record_type", "repository", "main_source_ref",
                      "historical_context_ref", "files"}, "SOURCE_BINDINGS_FIELDS")
    require(manifest["record_type"] == "next_reference_source_bindings_v0"
            and manifest["repository"] == REPOSITORY
            and manifest["main_source_ref"] == MAIN_SOURCE_REF
            and manifest["historical_context_ref"] == HISTORICAL_CONTEXT_REF,
            "SOURCE_BINDINGS_IDENTITY")
    require(type(manifest["files"]) is list and len(manifest["files"]) == 12,
            "SOURCE_BINDINGS_COUNT")
    payloads = {}
    bindings = {}
    for entry in manifest["files"]:
        fields(entry, {"source_id", "source_path", "local_path", "source_ref",
                       "git_blob_sha1", "sha256", "size_bytes"}, "SOURCE_BINDING_FIELDS")
        source_id = entry["source_id"]
        require(type(source_id) is str and source_id in SOURCE_IDS
                and source_id not in payloads, "SOURCE_BINDING_ID")
        relative_path(entry["source_path"])
        relative_path(entry["local_path"])
        expected_ref = HISTORICAL_CONTEXT_REF if source_id.startswith("q3_source_") else MAIN_SOURCE_REF
        require(entry["source_ref"] == expected_ref, "SOURCE_BINDING_REF")
        require(type(entry["size_bytes"]) is int and 0 < entry["size_bytes"] <= MAX_INPUT_BYTES,
                "SOURCE_BINDING_SIZE")
        require(type(entry["git_blob_sha1"]) is str
                and re.fullmatch(r"[a-f0-9]{40}", entry["git_blob_sha1"]) is not None
                and type(entry["sha256"]) is str
                and re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]) is not None, "SOURCE_BINDING_HASH")
        payload = read_selected(root, entry["local_path"], entry["size_bytes"])
        require(len(payload) == entry["size_bytes"]
                and digest(payload) == entry["sha256"]
                and git_blob_id(payload) == entry["git_blob_sha1"], "SOURCE_BYTES")
        payloads[source_id] = payload
        bindings[source_id] = dict(entry)
    require(set(payloads) == SOURCE_IDS, "SOURCE_BINDINGS_ROSTER")
    return payloads, bindings


def _original_request_encoding(value: Any) -> bytes:
    """RFC8785-compatible spelling only for this pinned, bounded Q2 input subset.

    This is not a general JCS implementation. Selected keys are ASCII and all
    numeric values are exactly representable integers (including authored 1.0).
    """
    def normalize(item):
        if type(item) is float:
            require(math.isfinite(item) and item.is_integer() and abs(item) < 2**53,
                    "Q2_REQUEST_NUMBER")
            return int(item)
        if type(item) is int:
            require(abs(item) < 2**53, "Q2_REQUEST_NUMBER")
            return item
        if type(item) is dict:
            require(all(type(k) is str and k.isascii() for k in item), "Q2_REQUEST_KEY")
            return {k: normalize(v) for k, v in item.items()}
        if type(item) is list:
            return [normalize(v) for v in item]
        require(type(item) in (str, bool) or item is None, "Q2_REQUEST_TYPE")
        return item
    return json.dumps(normalize(value), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _messages(value: Any, system: str, code: str) -> None:
    require(type(value) is list and len(value) == 2, code)
    for message in value:
        fields(message, {"role", "content"}, code)
        text(message["content"], code)
    require(value[0]["role"] == "system" and value[0]["content"] == system
            and value[1]["role"] == "user", code)


def _q2(payloads: dict[str, bytes], bindings: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    profile = strict_json(payloads["q2_profile"])
    source = strict_json(payloads["q2_requests"])
    require(type(profile) is dict, "Q2_PROFILE")
    try:
        original_model = profile["release_subject"]["definition"]["model"]
        system = profile["release_subject"]["definition"]["system_instruction"]
        expected_input_digest = profile["request_source"]["sha256"]
    except (KeyError, TypeError) as exc:
        raise WorkloadError("Q2_PROFILE") from exc
    require(digest(payloads["q2_requests"]) == expected_input_digest, "Q2_REQUEST_SOURCE")
    text(system, "Q2_SYSTEM")
    fields(source, {"record_type", "selection_id", "data_origin", "contains_model_responses",
                    "language", "sampling", "request_hash_encoding", "groups",
                    "occurrence_inventory"}, "Q2_SOURCE_FIELDS")
    require(source["record_type"] == "q2_reference_request_workload_v0"
            and source["contains_model_responses"] is False
            and source["data_origin"] == "authored_controlled_inputs"
            and source["language"] == "en", "Q2_SOURCE_ROLE")
    fields(source["sampling"], {"method", "seed", "group_count", "repeats_per_group"},
           "Q2_SAMPLING")
    require(source["sampling"]["method"] == "complete_fixed_inventory", "Q2_SAMPLING")
    integer(source["sampling"]["seed"], 0, "Q2_SAMPLING")
    integer(source["sampling"]["group_count"], 50, "Q2_SAMPLING")
    integer(source["sampling"]["repeats_per_group"], 3, "Q2_SAMPLING")
    require(type(source["groups"]) is list and len(source["groups"]) == 50, "Q2_GROUP_COUNT")
    rows = []
    expected_occurrences = []
    for ordinal, group in enumerate(source["groups"], 1):
        fields(group, {"group_id", "task_family", "request", "request_sha256", "call_ids"},
               "Q2_GROUP_FIELDS")
        require(group["group_id"] == f"q2fx-{ordinal:03d}", "Q2_GROUP_ORDER")
        text(group["task_family"], "Q2_TASK_FAMILY")
        request = group["request"]
        fields(request, {"model_repository", "model_revision", "messages", "generation",
                         "seed", "context_reset"}, "Q2_REQUEST_FIELDS")
        _messages(request["messages"], system, "Q2_MESSAGES")
        require(request["model_repository"] == original_model["repository"]
                and request["model_revision"] == original_model["revision"], "Q2_ORIGINAL_MODEL")
        require(type(request["generation"]) is dict, "Q2_ORIGINAL_GENERATION")
        integer(request["generation"].get("max_new_tokens"), 32, "Q2_ORIGINAL_GENERATION")
        integer(request["seed"], 1729, "Q2_ORIGINAL_SEED")
        require(request["context_reset"] == "new_generate_call_no_conversation_history_no_reused_past_key_values",
                "Q2_CONTEXT_RESET")
        require(digest(_original_request_encoding(request)) == group["request_sha256"],
                "Q2_REQUEST_DIGEST")
        call_ids = [f"{group['group_id']}-r{repeat:02d}" for repeat in range(1, 4)]
        require(group["call_ids"] == call_ids, "Q2_CALL_ROSTER")
        for repeat, call_id in enumerate(call_ids, 1):
            expected_occurrences.append({
                "ordinal": len(expected_occurrences) + 1, "call_id": call_id,
                "group_id": group["group_id"], "repeat_index": repeat,
                "request_sha256": group["request_sha256"],
            })
        rows.append({
            "input_id": group["group_id"], "component": "q2_field_extraction",
            "ordinal": ordinal, "task_family": group["task_family"],
            "messages": request["messages"], "messages_sha256": digest(encode(request["messages"])),
            "max_new_tokens": 32, "repeats_per_request": 3,
            "prospective_occurrence_selection": "three_fresh_calls_no_retained_response",
            "original_provenance": {
                "source_ids": ["q2_profile", "q2_requests", "q2_acquisition"],
                "request_sha256": group["request_sha256"],
                "request_hash_encoding": source["request_hash_encoding"],
                "original_declared_call_ids": call_ids,
                "original_model_repository": request["model_repository"],
                "original_model_revision": request["model_revision"],
                "messages_unchanged": True, "old_request_object_reused": False,
            },
        })
    require(type(source["occurrence_inventory"]) is list
            and encode(source["occurrence_inventory"]) == encode(expected_occurrences),
            "Q2_OCCURRENCE_INVENTORY")
    return rows


def _q3(payloads: dict[str, bytes], bindings: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    profile = strict_json(payloads["q3_profile"])
    declared = strict_json(payloads["q3_context_bindings"])
    order_record = strict_json(payloads["q3_order"])
    require(type(profile) is dict and type(declared) is dict and type(order_record) is dict,
            "Q3_SOURCE_TYPE")
    require(profile.get("system_message") == ORIGINAL_Q3_SYSTEM_MESSAGE, "Q3_ORIGINAL_SYSTEM")
    integer(profile.get("generation", {}).get("max_new_tokens"), 256, "Q3_ORIGINAL_BUDGET")
    require(declared.get("baseline_commit") == HISTORICAL_CONTEXT_REF, "Q3_CONTEXT_REF")
    require(type(declared.get("sources")) is list and len(declared["sources"]) == 2
            and type(declared.get("contexts")) is list and len(declared["contexts"]) == 12,
            "Q3_CONTEXT_ROSTER")
    fixed = profile.get("fixed_inputs")
    require(type(fixed) is dict, "Q3_PROFILE_INPUTS")
    for source_id in ("q3_instructions", "q3_context_bindings", "q3_order", "q3_tasks"):
        require(fixed.get(bindings[source_id]["source_path"]) == digest(payloads[source_id]),
                "Q3_PROFILE_INPUT_DIGEST")
    original_sources = {}
    for source in declared["sources"]:
        fields(source, {"commit", "git_blob_sha1", "lines", "path", "repository",
                        "sha256", "size_bytes", "source_id", "url"}, "Q3_SOURCE_FIELDS")
        source_id = source["source_id"]
        require(source_id in ("SRC01", "SRC02") and source_id not in original_sources,
                "Q3_SOURCE_ID")
        binding = bindings["q3_source_" + source_id]
        raw = payloads["q3_source_" + source_id]
        require(source["commit"] == HISTORICAL_CONTEXT_REF
                and source["repository"] == REPOSITORY
                and source["path"] == binding["source_path"]
                and source["git_blob_sha1"] == binding["git_blob_sha1"]
                and source["sha256"] == binding["sha256"]
                and type(source["size_bytes"]) is int and source["size_bytes"] == len(raw)
                and type(source["lines"]) is int and source["lines"] == len(raw.splitlines()),
                "Q3_HISTORICAL_SOURCE_BINDING")
        original_sources[source_id] = raw
    contexts = {}
    context_bindings = {}
    for context in declared["contexts"]:
        fields(context, {"byte_end_exclusive", "byte_start", "context_id", "line_end",
                         "line_start", "no_observation_or_label", "section_title",
                         "sha256", "size_bytes", "source_git_blob_sha1", "source_id",
                         "source_range_only", "source_sha256"}, "Q3_CONTEXT_FIELDS")
        context_id = context["context_id"]
        require(type(context_id) is str and re.fullmatch(r"CTX(?:0[1-9]|1[0-2])", context_id)
                and context_id not in contexts, "Q3_CONTEXT_ID")
        require(context["source_id"] in original_sources
                and context["no_observation_or_label"] is True
                and context["source_range_only"] is True, "Q3_CONTEXT_ROLE")
        raw = original_sources[context["source_id"]]
        for key in ("byte_start", "byte_end_exclusive", "line_start", "line_end", "size_bytes"):
            require(type(context[key]) is int, "Q3_CONTEXT_COORDINATE")
        require(0 <= context["byte_start"] < context["byte_end_exclusive"] <= len(raw)
                and 1 <= context["line_start"] <= context["line_end"] <= len(raw.splitlines()),
                "Q3_CONTEXT_COORDINATE")
        selected = raw[context["byte_start"]:context["byte_end_exclusive"]]
        by_lines = b"".join(raw.splitlines(keepends=True)[context["line_start"] - 1:context["line_end"]])
        require(selected == by_lines and selected.endswith(b"\n")
                and len(selected) == context["size_bytes"]
                and digest(selected) == context["sha256"]
                and digest(raw) == context["source_sha256"]
                and git_blob_id(raw) == context["source_git_blob_sha1"], "Q3_CONTEXT_BYTES")
        contexts[context_id] = selected.decode("utf-8", "strict")
        context_bindings[context_id] = context
    require(set(contexts) == {f"CTX{i:02d}" for i in range(1, 13)}, "Q3_CONTEXT_SET")
    tasks_raw = payloads["q3_tasks"]
    require(tasks_raw.endswith(b"\n"), "Q3_TASK_LINES")
    lines = tasks_raw.splitlines()
    require(len(lines) == 204 and all(lines), "Q3_TASK_COUNT")
    tasks = [strict_json(line) for line in lines]
    by_id = {}
    by_proposition = {}
    for task in tasks:
        fields(task, {"context_id", "is_observation", "is_q1_label",
                      "logical_request_size_bytes", "logical_request_utf8_sha256",
                      "prompt_utf8_sha256", "proposition_id", "question",
                      "question_utf8_sha256", "record_type", "source_context_sha256",
                      "status", "task_form", "task_id", "task_pair_id"}, "Q3_TASK_FIELDS")
        require(type(task["task_id"]) is str
                and re.fullmatch(r"Q3P2-[0-9]{3}-[LA]", task["task_id"]) is not None
                and task["task_id"] not in by_id, "Q3_TASK_ID")
        require(task["record_type"] == "q3_p2_task_draft_v0_1"
                and task["status"] == "DRAFT_FOR_PRE_ACQUISITION_REVIEW"
                and task["is_observation"] is False and task["is_q1_label"] is False,
                "Q3_TASK_ROLE")
        require(task["task_form"] in ("contract_lookup", "rule_application")
                and task["context_id"] in contexts, "Q3_TASK_FORM")
        text(task["question"], "Q3_QUESTION")
        require(type(task["proposition_id"]) is str
                and re.fullmatch(r"P[0-9]{3}", task["proposition_id"]) is not None,
                "Q3_PROPOSITION")
        pair_key = (task["proposition_id"], task["task_form"])
        require(pair_key not in by_proposition, "Q3_PROPOSITION_PAIR")
        by_proposition[pair_key] = task["task_id"]
        by_id[task["task_id"]] = task
    require(Counter(t["task_form"] for t in tasks)
            == {"contract_lookup": 102, "rule_application": 102}, "Q3_FORM_COUNTS")
    order = order_record.get("task_ids")
    require(type(order) is list and all(type(x) is str for x in order)
            and len(order) == len(set(order)) == 204 and set(order) == set(by_id),
            "Q3_ORDER_ROSTER")
    propositions = sorted({t["proposition_id"] for t in tasks},
                          key=lambda p: digest(b"q3-p2-order-v0.1\0" + p.encode("ascii")))
    require(len(propositions) == 102, "Q3_PROPOSITION_COUNT")
    expected_order = []
    for complementary in (False, True):
        for index, proposition in enumerate(propositions):
            lookup = (index % 2 == 0) != complementary
            form = "contract_lookup" if lookup else "rule_application"
            require((proposition, form) in by_proposition, "Q3_PROPOSITION_PAIR")
            expected_order.append(by_proposition[(proposition, form)])
    require(order == expected_order, "Q3_ORDER_ALGORITHM")
    instructions = payloads["q3_instructions"].decode("utf-8", "strict")
    rows = []
    for ordinal, task_id in enumerate(order, 1):
        task = by_id[task_id]
        context = contexts[task["context_id"]]
        prompt = instructions + "\nQuestion:\n" + task["question"] + "\n"
        logical = "PULSE_Q3_CONTEXT_BEGIN\n" + context + "PULSE_Q3_CONTEXT_END\n\n" + prompt
        require(digest(task["question"].encode("utf-8")) == task["question_utf8_sha256"]
                and digest(context.encode("utf-8")) == task["source_context_sha256"]
                and digest(prompt.encode("utf-8")) == task["prompt_utf8_sha256"]
                and digest(logical.encode("utf-8")) == task["logical_request_utf8_sha256"]
                and type(task["logical_request_size_bytes"]) is int
                and len(logical.encode("utf-8")) == task["logical_request_size_bytes"],
                "Q3_REQUEST_BYTES")
        messages = [{"role": "system", "content": Q3_SYSTEM_MESSAGE},
                    {"role": "user", "content": logical}]
        old_messages = [{"role": "system", "content": ORIGINAL_Q3_SYSTEM_MESSAGE},
                        {"role": "user", "content": logical}]
        rows.append({
            "input_id": task_id, "component": "q3_grounded_response", "ordinal": ordinal,
            "task_form": task["task_form"], "task_pair_id": task["task_pair_id"],
            "proposition_id": task["proposition_id"], "context_id": task["context_id"],
            "messages": messages, "messages_sha256": digest(encode(messages)),
            "max_new_tokens": 256, "repeats_per_request": 1,
            "prospective_occurrence_selection": "fresh_response_no_historical_continuation",
            "original_provenance": {
                "source_ids": ["q3_profile", "q3_constructor", "q3_acquisition",
                               "q3_instructions", "q3_context_bindings", "q3_order",
                               "q3_tasks", "q3_source_" + context_bindings[task["context_id"]]["source_id"]],
                "source_context": context_bindings[task["context_id"]],
                "question_utf8_sha256": task["question_utf8_sha256"],
                "prompt_utf8_sha256": task["prompt_utf8_sha256"],
                "logical_request_utf8_sha256": task["logical_request_utf8_sha256"],
                "logical_request_size_bytes": task["logical_request_size_bytes"],
                "original_messages_sha256": digest(encode(old_messages)),
                "original_system_message": ORIGINAL_Q3_SYSTEM_MESSAGE,
                "system_message_changed_for_new_selection": True,
                "logical_request_unchanged": True,
                "original_model_repository": profile["model_repository"],
                "original_model_revision": profile["model_revision"],
            },
        })
    return rows


def construct(repo_root: str | Path, selection: dict[str, Any]) -> dict[str, Any]:
    """Return all 50 Q2 and 204 Q3 source-bound prospective request messages.

    selection supplies the new model identity and exact closed workload section.
    Other profile sections are retained in its canonical content hash but are
    validated by their owning runtime/tokenizer tools, not by this constructor.
    """
    _validate_selection(selection)
    root = Path(repo_root).resolve()
    require(root.is_dir(), "REPOSITORY_ROOT")
    payloads, bindings = _sources(root)
    requests = _q2(payloads, bindings) + _q3(payloads, bindings)
    require(len(requests) == len({r["input_id"] for r in requests}) == 254, "REQUEST_ROSTER")
    return {
        "record_type": "next_reference_workload_v0",
        "selection_id": selection["selection_id"],
        "selection_content_sha256": digest(encode(selection)),
        "model": {"repository": MODEL_REPOSITORY, "revision": MODEL_REVISION},
        "source_bindings_path": SOURCE_BINDINGS_PATH,
        "source_bindings_sha256": SOURCE_BINDINGS_SHA256,
        "sources": [bindings[key] for key in sorted(bindings)],
        "message_hash_encoding": HASH_ENCODING,
        "counts": {
            "unique_requests": 254, "q2_unique_requests": 50,
            "q2_planned_fresh_calls": 150, "q3_planned_fresh_calls": 204,
            "planned_fresh_calls": 354, "q3_contexts": 12,
            "q3_contract_lookup": 102, "q3_rule_application": 102,
        },
        "requests": requests,
        "claims": {
            "source_bytes_verified": True,
            "historical_responses_or_labels_reused": False,
            "tokenizer_executed": False, "model_weights_loaded": False,
            "model_inference_performed": False, "runtime_qualified": False,
            "execution_authenticated": False, "release_applicability_established": False,
            "metric_result_created": False, "production_gate_eligible": False,
            "authority_effect": "none",
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--selection", default=SELECTION_PATH,
                        help="Profile path relative to --repo-root, or inside that root.")
    parser.add_argument("--output", type=Path, help="Create a new JSON file; default: stdout.")
    args = parser.parse_args(argv)
    try:
        root = args.repo_root.resolve()
        profile_path = Path(args.selection)
        if profile_path.is_absolute():
            try:
                selected_relative = profile_path.relative_to(root).as_posix()
            except ValueError as exc:
                raise WorkloadError("SELECTION_PATH") from exc
        else:
            selected_relative = args.selection
        selection = strict_json(read_selected(root, selected_relative, 262144))
        artifact = construct(root, selection)
        raw = encode(artifact)
        if args.output is None:
            sys.stdout.buffer.write(raw)
        else:
            with args.output.open("xb") as stream:
                stream.write(raw)
        return 0
    except (WorkloadError, OSError) as exc:
        code = str(exc) if isinstance(exc, WorkloadError) else "OUTPUT_IO"
        print("next_reference_workload: " + code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

