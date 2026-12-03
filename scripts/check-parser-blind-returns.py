"""Validate returned blind annotations and preserve disagreements for a third reviewer."""

import argparse
from collections import Counter
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory, read_json, write_json, write_jsonl
from fgir.semantic_data import parsing_sets


def check_returns(tasks_path, exports, output):
    tasks = {row["task_id"]: row for row in read_json(tasks_path)}
    task_hash = file_digest(tasks_path)
    responses = {}
    names = {}
    for source in exports:
        payload = read_json(source)
        role, phase = payload.get("role"), payload.get("phase")
        name, rows = payload.get("author"), payload.get("rows")
        if (payload.get("schema_version") != "fgir-parser-blind-review-v1" or payload.get("task_sha256") != task_hash
                or role not in ("A", "B", "C", "D") or phase not in ("initial", "review")
                or not isinstance(name, str) or not name.strip() or not isinstance(rows, list) or not rows):
            raise ValueError(f"Unbound or malformed return: {source}")
        name = " ".join(name.split())
        if names.setdefault(role, name).casefold() != name.casefold():
            raise ValueError(f"Different declared authors for role {role}: {source}")
        for row in rows:
            task = tasks.get(row["task_id"])
            if task is None or task[phase] != role or row.get("confirmed") is not True:
                raise ValueError(f"Unassigned or unconfirmed response: {source} / {row.get('task_id')}")
            parsing = {key: row[key] for key in ("entities", "relations")}
            parsing_sets(parsing, task["caption"], task["task_id"])
            notes = row.get("notes", "")
            if not isinstance(notes, str) or (not parsing["entities"] and not notes.strip()):
                raise ValueError(f"Empty parsing needs a reason: {task['task_id']}")
            key = (task["task_id"], phase)
            value = {"role": role, "declared_author": name, "parsing": parsing, "notes": notes}
            if responses.setdefault(key, value) != value:
                raise ValueError(f"Conflicting returns for {task['task_id']} / {phase}")
    if len({name.casefold() for name in names.values()}) != len(names):
        raise ValueError("Distinct blind-review roles must have distinct declared authors.")
    records = []
    for task_id, task in tasks.items():
        initial, review = (responses.get((task_id, phase)) for phase in ("initial", "review"))
        if initial is None or review is None:
            state, difference = "missing_return", []
        else:
            left, right = (parsing_sets(item["parsing"], task["caption"]) for item in (initial, review))
            difference = [field for field in left if left[field] != right[field]]
            state = "needs_adjudication" if difference else "canonical_agreement"
        records.append({"task_id": task_id, "caption": task["caption"], "initial": initial, "review": review,
                        "status": state, "different_fields": difference})
    summary = {"task_sha256": task_hash, "task_count": len(tasks), "return_count": len(responses),
               "states": dict(Counter(row["status"] for row in records)),
               "input_sha256": {str(path): file_digest(path) for path in exports},
               "scope": "Checks task binding and declared roles only; authorship requires human confirmation. No gold or score is produced."}
    with new_directory(output) as target:
        write_jsonl(target / "comparison.jsonl", records)
        write_json(target / "receipt.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("exports", type=Path, nargs="+")
    args = parser.parse_args()
    print(check_returns(args.tasks, args.exports, args.output))
