FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 7: Challenge and review: FastAPI foundations
Resource: review_stage1.py
Purpose: Send a complete and changed ticket request, measure the two probe pairs, and retain actual responses.

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:8000"


def request(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    outgoing = Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urlopen(outgoing, timeout=10) as response:
            return {"status": response.status, "body": json.loads(response.read())}
    except HTTPError as error:
        return {"status": error.code, "body": json.loads(error.read())}


def pair(path):
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(request, "GET", path) for _ in range(2)]
        responses = [future.result() for future in futures]
    return {
        "elapsed_seconds": round(time.perf_counter() - start, 3),
        "statuses": [response["status"] for response in responses],
    }


def main(mode):
    if mode == "input":
        complete_body = {"title": "Printer jams", "description": "Paper stops halfway"}
        changed_body = {"description": "Paper stops halfway"}
        complete = request("POST", "/tickets", complete_body)
        changed = request("POST", "/tickets", changed_body)
        errors = changed["body"].get("detail", [])
        record = {
            "complete_request": complete_body,
            "complete_response": complete,
            "changed_request": changed_body,
            "changed_response": changed,
            "checks": {
                "complete_succeeded": 200 <= complete["status"] < 300,
                "changed_rejected_with_422": changed["status"] == 422,
                "error_points_to_missing_title": isinstance(errors, list)
                and any(error.get("loc", [])[:2] == ["body", "title"] for error in errors),
            },
        }
        filename = "stage1_input.json"
    elif mode in ("before", "after"):
        record = {
            "blocking": pair("/probe/blocking"),
            "waiting": pair("/probe/waiting"),
        }
        filename = f"stage1_{mode}.json"
    else:
        raise SystemExit("Use: python review_stage1.py input|before|after")

    text = json.dumps(record, indent=2)
    Path(filename).write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"Saved {filename}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Use: python review_stage1.py input|before|after")
    main(sys.argv[1])


Verified course plan date: 2026-11-03