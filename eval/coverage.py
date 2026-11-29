#!/usr/bin/env python3
"""Measure live-query coverage against the golden questions before and after expansion.

The live queries are deterministic test inputs, not claims about actual users. The default
threshold follows the assignment's 85 percent example and is reported explicitly.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml


DOMAIN_TOPICS = {
    "academic rules": [
        "What CGPA causes academic warning?",
        "What attendance percentage is required?",
        "What is the summer semester duration?",
        "What is the course withdrawal deadline?",
        "What CGPA is required for graduation?",
        "What documents are required for a retake?",
        "How many courses can be repeated in summer?",
        "What grounds allow campus transfer?",
        "What CGPA qualifies for the gold medal?",
        "What must appear on the first report page?",
    ],
    "services": [
        "Where do I submit a service request?",
        "What information belongs in a service request?",
        "How quickly is a complete service request acknowledged?",
        "Which student identifier is required for a request?",
    ],
    "grading": [
        "How many grade points does an A receive?",
        "What is the minimum CGPA for warning?",
        "How does probation affect registration?",
        "What is the grading policy for repeated courses?",
    ],
    "evaluation": [
        "What fields are recorded in a query trace?",
        "What checks does document verification perform?",
        "How are duplicate documents detected?",
        "What does the release gate do when thresholds fail?",
        "Which Kubernetes object runs the evaluation?",
        "What similarity threshold flags a coverage gap?",
        "How is an injected instruction handled?",
        "What is the rollout policy for a passing candidate?",
        "How does the API expose readiness?",
        "How are superseded documents archived?",
    ],
}

OUTSIDE_TOPICS = {
    "library": ["What time does the library open tomorrow?", "Are library books available on Sunday?", "Where is the library help desk?"],
    "cafeteria": ["What is today's cafeteria menu?", "How much is lunch in the cafeteria?", "What time does the cafeteria close?"],
    "hostel": ["What are the hostel fees per semester?", "What time is hostel curfew?", "How do I reserve a hostel room?"],
    "transport": ["Which bus arrives before first class?", "What is the campus shuttle fare?", "Where is the evening bus stop?"],
}


def load_questions(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".jsonl":
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return list(data.get("questions") or [])


def embed(client: httpx.Client, ollama: str, model: str, texts: list[str]) -> list[list[float]]:
    response = client.post(f"{ollama.rstrip('/')}/api/embed", json={"model": model, "input": texts})
    response.raise_for_status()
    return response.json()["embeddings"]


def cosine(a: list[float], b: list[float]) -> float:
    import math
    numerator = sum(x * y for x, y in zip(a, b))
    denominator = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return numerator / denominator if denominator else 0.0


def live_queries() -> list[dict[str, str]]:
    rows = [{"id": f"domain-{i:02d}", "topic": topic, "query": query}
            for i, (topic, query) in enumerate(
                ((topic, query) for topic, values in DOMAIN_TOPICS.items() for query in values), 1)]
    rows.extend({"id": f"outside-{i:02d}", "topic": topic, "query": query}
                for i, (topic, query) in enumerate(
                    ((topic, query) for topic, values in OUTSIDE_TOPICS.items() for query in values), 1))
    return rows[:28] + rows[28:40]


def evaluate(queries: list[dict[str, str]], golden: list[dict[str, Any]], vectors: list[list[float]], threshold: float) -> dict[str, Any]:
    rows = []
    for query, vector in zip(queries, vectors):
        scores = sorted(((cosine(vector, gv), item) for gv, item in zip(golden_vectors, golden)), reverse=True, key=lambda x: x[0])
        best_score, best_item = scores[0]
        rows.append({**query, "best_score": round(best_score, 6), "best_golden_id": best_item.get("id"), "covered": best_score >= threshold})
    uncovered = defaultdict(list)
    for row in rows:
        if not row["covered"]:
            uncovered[row["topic"]].append(row["query"])
    return {"queries": len(rows), "threshold": threshold, "covered": sum(r["covered"] for r in rows),
            "share_above_threshold": round(sum(r["covered"] for r in rows) / len(rows), 6),
            "uncovered_by_topic": dict(uncovered), "rows": rows}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama", default="http://127.0.0.1:11434")
    parser.add_argument("--model", default="nomic-embed-text")
    parser.add_argument("--golden", type=Path, default=Path("eval/golden.jsonl"))
    parser.add_argument("--new", type=Path, default=Path("eval/coverage_new_questions.yaml"))
    parser.add_argument("--threshold", type=float, default=0.85)
    parser.add_argument("--out", type=Path, default=Path("eval/results/phase7_coverage.json"))
    args = parser.parse_args()
    original = load_questions(args.golden)
    new = load_questions(args.new)
    if len(new) < 6:
        raise SystemExit("at least six new golden questions are required")
    queries = live_queries()
    with httpx.Client(timeout=120.0) as client:
        q_vectors = embed(client, args.ollama, args.model, [q["query"] for q in queries])
        global golden_vectors
        golden_vectors = embed(client, args.ollama, args.model, [q["question"] for q in original])
        before = evaluate(queries, original, q_vectors, args.threshold)
        golden_vectors = embed(client, args.ollama, args.model, [q["question"] for q in original + new])
        after = evaluate(queries, original + new, q_vectors, args.threshold)
    result = {"schema_version": 1, "generated_at": datetime.now(UTC).isoformat(), "model": args.model,
              "threshold": args.threshold, "threshold_justification": "85 percent follows the assignment's worked example.",
              "live_query_policy": "deterministic test inputs, not claims about actual users",
              "before": before, "after": after,
              "new_question_ids": [q.get("id") for q in new]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"before": before["share_above_threshold"], "after": after["share_above_threshold"],
                      "before_uncovered": before["uncovered_by_topic"], "after_uncovered": after["uncovered_by_topic"],
                      "result": str(args.out)}, indent=2))
    return 0 if after["share_above_threshold"] >= args.threshold else 1


if __name__ == "__main__":
    main()
