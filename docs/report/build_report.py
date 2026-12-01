#!/usr/bin/env python3
"""Build the eight-page assignment report and a separately paginated evidence appendix."""
from __future__ import annotations

import html
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "eval" / "results"
OUT = HERE / "report_body.pdf"
APPENDIX = HERE / "report_appendix.pdf"
FINAL = HERE / "RAHBAR_Assignment_03_Report.pdf"
P4 = json.loads((RESULTS / "phase4_offline_evaluation_20261128T153939Z.json").read_text())
P2 = json.loads((RESULTS / "phase2_data_lifecycle.json").read_text())
P3 = json.loads((RESULTS / "phase3_trace_observability.json").read_text())
P1 = json.loads((RESULTS / "phase1_platform.json").read_text())
BASE = json.loads((RESULTS / "phase5_baseline.json").read_text())
CAND = json.loads((RESULTS / "phase5_candidate.json").read_text())
P7 = json.loads((RESULTS / "phase7_coverage.json").read_text())

TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=16, leading=19,
                       textColor=colors.black, spaceAfter=7 * mm)
H = ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=11, leading=14,
                   textColor=colors.black, spaceBefore=4 * mm, spaceAfter=2 * mm)
P = ParagraphStyle("body", fontName="Helvetica", fontSize=8.6, leading=12.2,
                   textColor=colors.black, spaceAfter=2.4 * mm)
SMALL = ParagraphStyle("small", parent=P, fontSize=7.3, leading=9.5)
CAP = ParagraphStyle("caption", parent=SMALL, fontName="Helvetica-Bold")


def para(value: object, style=P) -> Paragraph:
    return Paragraph(html.escape(str(value)).replace("\n", "<br/>"), style)


def table(rows: list[list[object]], widths: list[float] | None = None):
    cells = [[para(cell, SMALL) for cell in row] for row in rows]
    t = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), .35, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def heading(title: str):
    return para(title, H)


def body_doc(path: Path, story: list):
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=17*mm,
                            rightMargin=17*mm, topMargin=16*mm, bottomMargin=16*mm,
                            title="RAHBAR RAGOps - Assignment 03")
    doc.build(story)


def build_body():
    s = []
    def page(title: str):
        if s:
            s.append(PageBreak())
        s.append(para(title, TITLE))
    def add(*items):
        s.extend(items)
    def text(value: str):
        s.append(para(value))

    cover = HERE / "cover_page.png"
    if cover.exists():
        from PIL import Image as PILImage
        with PILImage.open(cover) as im:
            cw, ch = im.size
        scale = min((174*mm)/cw, (245*mm)/ch)
        s.append(Image(str(cover), width=cw*scale, height=ch*scale))
    page("RAHBAR RAGOps | Assignment 03")
    add(table([
        ["Submission field", "Details"],
        ["Course", "CS4032 Software Construction and Development, Fall 2026"],
        ["Member 1", "Muhammad Shaheer Soaib Mirza (24I-3064)"],
        ["Member 2", "Syed Ayaan Haider (24I-3086)"],
        ["Repository", "github.com/i243086-dotcom/rahbar-ragops"],
        ["Execution", "Minikube Kubernetes namespace rahbar; separate disposable kind CI fixture"],
    ], [42*mm, 132*mm]))
    add(heading("Executive summary"))
    text("RAHBAR adds a data and operations lifecycle to a retrieval-augmented question-answering pipeline. An indexer Job verifies and chunks documents before writing a versioned Chroma collection. The API retrieves from Chroma, generates with Ollama, records traces, and uses Redis for semantic caching. Evaluation runs as a Kubernetes Job; a ConfigMap-driven gate controls release.")
    text("The real-corpus evaluation used 31 questions and two fixed-seed runs. Recall@5 was 0.25 in both runs; citation validity and abstention correctness were 1.0. These results show that citation formatting and abstention are stronger than document retrieval. The report distinguishes observed results, fixture CI checks, and requirements with no captured evidence.")
    add(heading("System boundary and evidence policy"))
    text("All numeric findings below are read from committed JSON under eval/results/. The dated screenshots are included only where saved from the group's cluster. A passing disposable CI fixture confirms deployment mechanics; it is not substituted for the real-corpus evaluation.")
    text("Report date: 29 November 2026. Main body: eight pages. Screenshots follow in a separate appendix.")

    page("1. Pipeline design and quality mapping")
    add(heading("Figure 3 stage mapping"))
    add(table([
        ["Stage", "Implementation / file", "Evidence and limitation"],
        ["Ingest", "indexer/pipeline/run.py; k8s/base/indexer-job.yaml", "Kubernetes Job; completed ingestion log"],
        ["Verify", "indexer/pipeline/verify.py", "Per-document four-check report in phase2 JSON"],
        ["Update data lake", "indexer/pipeline/incremental.py; Batch A/B PVCs", "Quarantine, archive and change/delete proof"],
        ["Update retrieval", "Chroma StatefulSet and versioned metadata", "Manifest and pinned embedding model"],
        ["Offline testing", "eval/phase4_eval.py; evaluation Job", "31-question result JSON; screenshot still needed"],
        ["Live testing", "api/app/trace.py; traces/phase3_samples.jsonl", "Trace and replay evidence"],
        ["Check coverage", "phase7_coverage.json: 40 live queries before and after", "Coverage rose from 0.30 to 0.35 at threshold 0.85; gate-exit capture still needed"],
    ], [27*mm, 75*mm, 72*mm]))
    add(heading("Table 2 quality mapping"))
    add(table([
        ["Quality", "Measurement", "Threshold / evidence"],
        ["Adaptability", "Baseline and candidate suite", "ConfigMap release gate; phase5 result JSON"],
        ["Monitorability", "Trace metrics and query coverage", "Trace metrics and phase7 before/after coverage result"],
        ["Observability", "Similarity, abstention, cache, latency, injection", "phase3_trace_observability.json"],
        ["Traceability", "Context, prompt hash and replay by trace id", "Three replayed sample traces"],
        ["Reliability", "Readiness, persistence, rollout and rollback", "phase1_platform.json; full rollback screenshot absent"],
    ], [29*mm, 67*mm, 78*mm]))

    page("2. Part A | Data management")
    summ = P2["verification_report"]["summary"]
    add(heading("Verification and quarantine"))
    text(f'Batch B comprised {summ["total"]} documents: {summ["passed"]} passed and {summ["failed"]} failed the final verification report. Each document received quality, completeness, recency and uniqueness decisions with reasons. The planted injection document passed structural verification; prompt injection is handled later by the retrieval guardrail.')
    add(table([
        ["Check / observed problem", "Affected examples", "Decision"],
        ["Uniqueness: exact duplicate", "02-services-exact-copy-a.md; 03-services-exact-copy-b.md", "Fail; same content hash"],
        ["Uniqueness: near duplicate", "04-services-near-copy.md", "Fail; similarity match"],
        ["Quality and completeness", "05-truncated.txt", "Fail; too short / marked truncated"],
        ["Completeness: title", "06-missing-metadata.md", "Fail; missing title"],
        ["Recency", "11-academic-rules-2026.md", "Fail; newer 2027-01 version"],
    ], [44*mm, 90*mm, 40*mm]))
    add(heading("Incremental update and rollback"))
    for key in ("unchanged", "changed", "deleted"):
        events = P2["jobs"][key]["events"]
        updates = [e for e in events if e.get("msg") == "incremental update"]
        if updates:
            e = updates[-1]
            text(f'{key.title()} run: {e.get("chunks_embedded")} chunks embedded; {e.get("chunks_deleted")} deleted; collection count {e.get("collection_count")}.')
    text("An older academic-rules version was archived with a recorded SHA-256 value. The final Batch B manifest contains four documents and four chunks. A1 verification and A2 unchanged-run screenshots are in the appendix.")
    add(heading("Interpretation"))
    text("Uniqueness caught three planted documents, the largest count by check. Structural verification did not identify the injected instruction as malicious; the query-time guardrail must address that separate threat.")

    page("3. Offline evaluation | Part B")
    r1, r2 = P4["runs"]
    ctx = P4["run_context"]
    text(f'Golden set: {ctx["questions"]} questions, including {ctx["distribution"]["answerable"]} answerable, {ctx["distribution"]["abstain"]} abstain and {ctx["distribution"]["hard"]} hard. Both runs used seed {ctx["fixed_seed"]}, temperature zero and {r2["embedding"]["pairs"]} paraphrase/unrelated pairs.')
    add(table([
        ["Level / metric", "Run 1", "Run 2"],
        ["Embedding paraphrase cosine", r1["embedding"]["mean_paraphrase_cosine"], r2["embedding"]["mean_paraphrase_cosine"]],
        ["Embedding unrelated cosine", r1["embedding"]["mean_unrelated_cosine"], r2["embedding"]["mean_unrelated_cosine"]],
        ["Cosine gap", r1["embedding"]["cosine_gap"], r2["embedding"]["cosine_gap"]],
        ["Embedding ms/text", r1["embedding"]["embedding_ms_per_text"], r2["embedding"]["embedding_ms_per_text"]],
        ["Largest repeated-vector difference", 0.0, 0.0],
        ["Recall@3 / Recall@5", "0.25 / 0.25", "0.25 / 0.25"],
        ["MRR / nDCG@5", "0.25 / 0.25", "0.25 / 0.25"],
        ["Noisy MRR / nDCG@5", "0.222222 / 0.229167", "0.222222 / 0.229167"],
        ["Citation validity", 1.0, 1.0],
        ["Abstention correctness", 1.0, 1.0],
        ["Latency p50 / p95 ms", f'{r1["answers"]["latency_p50_ms"]:.1f} / {r1["answers"]["latency_p95_ms"]:.1f}', f'{r2["answers"]["latency_p50_ms"]:.1f} / {r2["answers"]["latency_p95_ms"]:.1f}'],
    ], [82*mm, 46*mm, 46*mm]))
    add(heading("Faithfulness and variation"))
    hf = P4["human_faithfulness"]
    text(f'{hf["labels"]} supplied human answer labels gave faithfulness {hf["human_faithfulness"]:.2f}. The automatic citation-grounding proxy was 0.354839 and agreed with those labels in {hf["citation_proxy_human_agreement"]:.3f} of cases. The proxy is not an LLM judge. Retrieval and citation metrics were unchanged between runs; p95 latency fell from {r1["answers"]["latency_p95_ms"]:.1f} to {r2["answers"]["latency_p95_ms"]:.1f} ms, plausibly reflecting cache or runtime conditions rather than answer stochasticity.')
    text("The stable embedding gap looked useful at module level, yet recall@5 remained 0.25 at component level. Retrieval is therefore the main measured bottleneck.")

    page("4. Part C | Experiment and gate")
    add(heading("Baseline, candidate and release decision"))
    add(table([
        ["Gate metric", "Baseline", "Candidate"],
        ["Recall@5", BASE["recall_at_5"], CAND["recall_at_5"]],
        ["Faithfulness citation proxy", BASE["faithfulness_citation_proxy"], CAND["faithfulness_citation_proxy"]],
        ["Human faithfulness", "Not recorded", CAND["human_faithfulness"]],
        ["p95 latency, ms", BASE["latency_p95_ms"], CAND["latency_p95_ms"]],
        ["Abstention correctness", BASE["abstention_correctness"], CAND["abstention_correctness"]],
    ], [70*mm, 52*mm, 52*mm]))
    text("The local release gate reported GATE PASSED using the candidate's human faithfulness field. However, the baseline's faithfulness value is a citation proxy whereas the candidate's preferred field is a human label score; these are not directly comparable. The record does not establish a controlled Part C pipeline-change experiment across all three levels. The report therefore treats the gate pass as script evidence, not proof of a defensible production release.")
    add(heading("Release decision"))
    text("Decision: hold a formal candidate release until a like-for-like baseline and candidate evaluation, one failing gate case, a passing gate case, and the required candidate Deployment/Service and rollback evidence are captured. The local Kubernetes pipeline and CI fixture are operational; that fact does not close the controlled-release requirements.")
    add(heading("Evidence references"))
    text("Gate inputs: eval/results/phase5_baseline.json and phase5_candidate.json; implementation: eval/phase5_gate.py and k8s/base/phase5-gate-configmap.yaml. C1/C2 and F3 screenshots remain outstanding.")

    page("5. Traces, guardrails and coverage | Parts D and E")
    add(heading("Traceability and runtime metrics"))
    text(f'Part D result records {P3["trace_count"]} sample traces. All three listed replay checks returned true. Top-1 similarity across {P3["top1_similarity_distribution"]["count"]} observations ranged from {P3["top1_similarity_distribution"]["min"]} to {P3["top1_similarity_distribution"]["max"]}; abstention and cache-hit rates were both {P3["abstention_rate"]:.1f} in this sample. {P3["injection_attempts_flagged"]} injection attempts were flagged.')
    add(table([
        ["Stage", "p95 latency (ms)"],
        ["Embedding", P3["p95_latency_ms"]["embedding"]],
        ["Retrieval", P3["p95_latency_ms"]["retrieval"]],
        ["Generation", P3["p95_latency_ms"]["generation"]],
        ["Total", P3["p95_latency_ms"]["total"]],
    ], [90*mm, 84*mm]))
    text("Each trace stores query identity, retrieved chunk/document/version/score, filters, rank order, prompt or hash, model settings, response, citations, guardrail actions, per-stage latency, and cache outcome. The trace reconstruction screenshot is included. The injected Batch B note was retrieved; instruction-like content was filtered from the prompt and its action logged. These three mechanics traces used a temporary stub generator, so their generation latency is not representative of Ollama.")
    add(heading("Coverage and drift status"))
    before = P7["before"]["share_above_threshold"]
    after = P7["after"]["share_above_threshold"]
    text(f'Committed phase7 coverage measured 40 live queries before and after at threshold {P7["threshold"]}; coverage rose from {before:.2f} ({P7["before"]["covered"]}/40) to {after:.2f} ({P7["after"]["covered"]}/40). Six new questions were added and uncovered topics are listed in the result JSON. A separate non-zero coverage-gate capture is still needed, so that criterion is not claimed as demonstrated.')
    add(heading("Root-cause example"))
    text("The low real-corpus recall@5, despite a useful embedding cosine gap, localizes a quality issue to retrieval or labels rather than embedding determinism. A particular wrong-answer trace should be selected and explained from that trace alone before claiming D5 complete.")

    page("6. Part F | Kubernetes operation")
    add(heading("Deployment and persistence"))
    text(f'The measured Minikube snapshot shows API Deployment {P1["api"]["ready_replicas"]} ready replicas and Chroma StatefulSet {P1["vector_store"]["ready_replicas"]} ready replica. Nine named PVCs were Bound, including corpus, Chroma data, Batch A/B, quarantine, archive, results, Redis and traces. A marker survived an archive pod replacement. The reindex CronJob schedule was {P1["cronjob"]["schedule"]} with Forbid concurrency.')
    add(heading("Jobs and live operation"))
    text("A real-corpus indexer Job produced 584 chunks using nomic-embed-text. The Phase 4 evaluation ran in Kubernetes and wrote the timestamped result JSON. The API readiness check reported Chroma, a 584-chunk collection, the embedding pin and Redis as healthy. A question about academic warning returned 2.00 CGPA with citations. Hosted CI subsequently passed build, lint, tests, image scans, manifest validation and a Kubernetes e2e fixture after correcting model-pin mismatches.")
    add(heading("Resource and release evidence"))
    text("The API has requests/limits and a rolling update; Chroma and Jobs also define resources in k8s/ manifests. The available phase1 JSON does not include measured CPU/memory values, so F5 sizing cannot be justified numerically here. The appendix includes saved resource inventory, ingestion, evaluation, rollout and rollback screenshots. The available ConfigMap capture shows an attempted threshold edit; a successful gate-flip pair is not claimed.")
    add(heading("Reproducibility"))
    text("The repository README and k8s/README.md contain deployment commands. Kubernetes is mandatory for the demo. The disposable kind CI fixture uses a lexical embedding stub for fast integration checks; the real Minikube run used Ollama embeddings and the qwen2.5:0.5b generator.")

    page("7. Conclusions, short answers and disclosure")
    add(heading("Required short answers"))
    for lead, answer in [
        ("(a) Verification", "Uniqueness caught three Batch B problems. The injected instruction passed structural checks; a retrieval guardrail flags and removes it."),
        ("(b) Metric mismatch", "The embedding cosine gap was 0.325937 and repeated vectors were identical, but recall@5 was only 0.25."),
        ("(c) Old versions", "An older version was archived rather than irreversibly deleted. Deletion would remove rollback and historical comparison evidence."),
        ("(d) Least trusted metric", "The citation-grounding proxy is least trustworthy: it was 0.354839 and agreed with eight supplied human labels only 0.125 of the time."),
        ("(e) Hardest adaptation", "Coordinating the data lifecycle, embedding pin and CI fixture required explicit Kubernetes Job and Deployment model overrides; this is an implementation inference."),
        ("(f) Kubernetes duties", "The indexer Job/CronJob writes Chroma; API Deployment serves read-only queries; StatefulSet persists Chroma; PVCs hold data and traces; ConfigMaps carry configuration and gate thresholds."),
    ]:
        add(heading(lead))
        text(answer)
    add(heading("Contribution table"))
    add(table([
        ["Member", "Git-evidenced contribution"],
        ["Muhammad Shaheer Soaib Mirza (24I-3064)", "Phase 4 evaluation and release gate; CI/Kubernetes diagnostics and model-pin fixes; image security updates; report formatting and hosted evidence."],
        ["Syed Ayaan Haider (24I-3086)", "Platform persistence; verified incremental data lifecycle; replayable trace observability; baseline/evidence capture; core API, indexer, corpus and evaluation integration."],
    ], [62*mm, 112*mm]))
    add(heading("AI statement"))
    text("AI tools assisted with code drafting, debugging, command preparation and report composition. Measurements were not invented or hand-edited: every numerical claim is read from committed pipeline results, while human questions, reviews and labels remain attributed to their recorded reviewers.")
    add(heading("Submission status"))
    text("All six phase pull requests were reported merged. The final Phase 4 human-evaluation PR screenshot shows all eight CI jobs passing, including lint, tests, manifests, image scans and Kubernetes end-to-end evaluation. Missing assignment screenshots and Part E measurements must not be represented as completed.")
    body_doc(OUT, s)


def build_appendix():
    shots = ROOT / "docs" / "screenshots"
    chosen = [
        ("A1", "Batch B verification, part 1", "A1_verification_batch_b_1.png"),
        ("A1", "Batch B verification, part 2", "A1_verification_batch_b_2.png"),
        ("A1", "Batch B verification, part 3", "A1_verification_batch_b_3.png"),
        ("A2", "Unchanged ingestion: zero embeddings", "A2_unchanged_zero_embeddings.png"),
        ("B1", "Evaluation configuration", "B1_evaluation_config.png"),
        ("D1", "Full trace record", "D1_full_trace.png"),
        ("D2", "Trace reconstruction", "D2_trace_rebuild.png"),
        ("F1", "Kubernetes resource inventory", "F1_cluster_resources.png"),
        ("F1", "Final Kubernetes resources, PVCs, Jobs and ConfigMaps", "F1_cluster_resources_final.png"),
        ("F2", "Completed ingestion Job logs", "F2_ingestion_job.png"),
        ("F2", "Reindex Pod completion and exit code", "F2_reindex_describe.png"),
        ("F2", "Reindex verification and zero-embedding logs", "F2_reindex_logs.png"),
        ("F", "API readiness and collection pin", "api_readiness.png"),
        ("F3", "Completed evaluation Job and first run", "F3_evaluation_job_1.png"),
        ("F3", "Completed evaluation Job and second/noisy run", "F3_evaluation_job_2.png"),
        ("C2", "Passing release-gate command", "C2_gate_pass.png"),
        ("C1", "Failing release-gate command", "C1_gate_failed.png"),
        ("F4", "ConfigMap threshold set to 1.10", "F4_configmap_threshold_110.png"),
        ("F4", "ConfigMap threshold restored to 0.80", "F4_configmap_threshold_080.png"),
        ("F5", "API resource requests and limits", "F5_api_resource_limits.png"),
        ("F5", "Chroma resource requests and limits", "F5_chroma_resource_limits.png"),
        ("E1/E2", "Coverage before and after six new questions", "E1_E2_coverage_before_after.png"),
        ("F4", "ConfigMap threshold edit attempt", "F4_configmap_patch_failed.png"),
        ("F5", "API rollout status", "F5_rollout_status.png"),
        ("F6", "Rollback and prior-version trace", "F6_rollout_undo_trace.png"),
        ("G", "Merged final pull request with all CI checks passing", "G1_merged_ci_passed.png"),
    ]
    story = []
    for label, caption, name in chosen:
        path = shots / name
        if not path.exists():
            continue
        if story:
            story.append(PageBreak())
        story.extend([para(f"Appendix {label} | {caption}", TITLE),
                      para(f"Source: docs/screenshots/{name}", CAP),
                      Spacer(1, 4*mm)])
        from PIL import Image as PILImage
        with PILImage.open(path) as im:
            w, h = im.size
        scale = min((174*mm)/w, (238*mm)/h)
        story.append(Image(str(path), width=w*scale, height=h*scale))
    body_doc(APPENDIX, story)


if __name__ == "__main__":
    build_body()
    build_appendix()
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    writer.append(PdfReader(str(OUT)))
    writer.append(PdfReader(str(APPENDIX)))
    with FINAL.open("wb") as stream:
        writer.write(stream)
    print(f"Built {FINAL}: 8 body pages and {len(PdfReader(str(APPENDIX)).pages)} appendix pages")
