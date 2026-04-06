#!/usr/bin/env python3
"""
Evaluation Test Runner

Runs the evaluation agent against all test DBC files, compares results with
manifests, and generates a detailed markdown report.

Usage:
    # Run all evaluations (all 5 sets, all 6 variants each = 30 runs)
    python run_evaluation_tests.py run --all

    # Run a specific set
    python run_evaluation_tests.py run --sets 1 3

    # Run specific variants of a set
    python run_evaluation_tests.py run --sets 2 --variants fullcorrect 3wrong

    # Resume from a previous run (skip already-completed evaluations)
    python run_evaluation_tests.py run --all --resume

    # Generate report from existing results (no new evaluations)
    python run_evaluation_tests.py report

    # Generate report from a specific results directory
    python run_evaluation_tests.py report --results-dir eval_results/run_20260222_153000

    # Run N iterations for statistical analysis
    python run_evaluation_tests.py run --all --iterations 3
"""

import argparse
import html as html_mod
import json
import os
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path


def log(msg: str) -> None:
    """Print with timestamp and immediate flush."""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
TEST_DATA_DIR = SCRIPT_DIR / "testData" / "dbc_exports"
RUBRIC_DIR = PROJECT_ROOT / "rubric"
RESULTS_BASE_DIR = PROJECT_ROOT / "eval_results"
DEFAULT_DEST_DIR = "/Workspace/app/QgenAgent/eval/test_results"

ALL_SETS = [1, 2, 3, 4, 5]
ALL_VARIANTS = ["fullcorrect", "1wrong", "2wrong", "3wrong", "4wrong", "5wrong"]

FILE_TO_SECTION = {
    "01 SQL.py": "SQL",
    "01 SQL.sql": "SQL",
    "02 Python.py": "Python",
    "02 Scala.scala": "Scala",
    "03 Optimization.py": "Spark",
    "03 PySpark.py": "Spark",
    "03 Spark.py": "Spark",
}


def get_run_dir(base_dir: Path, run_id: str | None = None) -> Path:
    if run_id:
        return base_dir / run_id
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return base_dir / f"run_{timestamp}"


def find_latest_run_dir(base_dir: Path) -> Path | None:
    if not base_dir.exists():
        return None
    runs = sorted(base_dir.iterdir(), key=lambda p: p.name, reverse=True)
    for r in runs:
        if r.is_dir() and r.name.startswith("run_"):
            return r
    return None


def load_manifest(set_num: int, variant: str) -> dict:
    manifest_path = TEST_DATA_DIR / f"set{set_num}_{variant}.manifest.json"
    with open(manifest_path) as f:
        return json.load(f)


def get_dbc_path(set_num: int, variant: str) -> Path:
    return TEST_DATA_DIR / f"set{set_num}_{variant}.dbc"


def get_rubric_path(set_num: int) -> Path:
    return RUBRIC_DIR / f"set_{set_num}.json"


def run_single_evaluation(
    set_num: int, variant: str, output_path: Path,
    max_retries: int = 3, dest_dir: str = DEFAULT_DEST_DIR,
) -> dict:
    """Run a single evaluation and return the result."""
    dbc_path = get_dbc_path(set_num, variant)
    rubric_path = get_rubric_path(set_num)
    candidate = f"test_set{set_num}_{variant}"

    if not dbc_path.exists():
        return {"error": f"DBC file not found: {dbc_path}", "status": "file_missing"}
    if not rubric_path.exists():
        return {"error": f"Rubric file not found: {rubric_path}", "status": "file_missing"}

    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "uv", "run", "evaluate", "evaluate",
        "--dbc-file", str(dbc_path),
        "--rubric", str(rubric_path),
        "--candidate", candidate,
        "--dest-dir", dest_dir,
        "--max-retries", str(max_retries),
        "--output", str(output_path),
    ]

    start_time = time.time()
    log(f"  Running: set{set_num}_{variant}...")
    log(f"  CMD: {' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,
            cwd=str(PROJECT_ROOT),
        )
        elapsed = time.time() - start_time

        if result.returncode != 0:
            error_info = {
                "error": result.stderr or result.stdout or "Unknown error",
                "status": "eval_failed",
                "returncode": result.returncode,
                "elapsed_seconds": round(elapsed, 2),
                "stdout": result.stdout[-2000:] if result.stdout else "",
                "stderr": result.stderr[-2000:] if result.stderr else "",
            }
            error_path = output_path.with_suffix(".error.json")
            with open(error_path, "w") as f:
                json.dump(error_info, f, indent=2)
            log(f"  FAILED ({elapsed:.1f}s): {error_info['error'][:200]}")
            return error_info

        if output_path.exists():
            with open(output_path) as f:
                eval_result = json.load(f)
            eval_result["status"] = "success"
            eval_result["elapsed_seconds"] = round(elapsed, 2)
            log(f"  OK ({elapsed:.1f}s): finalScore={eval_result.get('finalScore', '?')}")
            return eval_result
        else:
            return {
                "error": "Output file not created despite exit code 0",
                "status": "output_missing",
                "elapsed_seconds": round(elapsed, 2),
            }

    except subprocess.TimeoutExpired:
        elapsed = time.time() - start_time
        log(f"  TIMEOUT ({elapsed:.1f}s)")
        return {"error": "Evaluation timed out (600s)", "status": "timeout", "elapsed_seconds": round(elapsed, 2)}
    except Exception as e:
        elapsed = time.time() - start_time
        log(f"  ERROR ({elapsed:.1f}s): {e}")
        return {"error": str(e), "status": "exception", "elapsed_seconds": round(elapsed, 2), "traceback": traceback.format_exc()}


def run_evaluations(
    sets: list[int],
    variants: list[str],
    run_dir: Path,
    resume: bool = False,
    dest_dir: str = DEFAULT_DEST_DIR,
) -> dict:
    """Run evaluations for specified sets and variants. Returns aggregated results."""
    results = {}
    run_dir.mkdir(parents=True, exist_ok=True)
    total = len(sets) * len(variants)
    completed = 0

    for set_num in sets:
        for variant in variants:
            key = f"set{set_num}_{variant}"
            output_path = run_dir / f"{key}.json"

            if resume and output_path.exists():
                log(f"[{completed+1}/{total}] Skipping {key} (already exists)")
                with open(output_path) as f:
                    results[key] = json.load(f)
                    results[key].setdefault("status", "success")
                completed += 1
                continue

            log(f"[{completed+1}/{total}] Evaluating {key}...")
            result = run_single_evaluation(set_num, variant, output_path, dest_dir=dest_dir)
            results[key] = result

            meta_path = run_dir / f"{key}.meta.json"
            meta = {
                "set": set_num,
                "variant": variant,
                "status": result.get("status"),
                "finalScore": result.get("finalScore"),
                "elapsed_seconds": result.get("elapsed_seconds"),
                "timestamp": datetime.now().isoformat(),
            }
            with open(meta_path, "w") as f:
                json.dump(meta, f, indent=2)

            completed += 1

    return results


def load_run_results(run_dir: Path) -> dict:
    """Load all evaluation results from a run directory."""
    results = {}
    for json_file in sorted(run_dir.glob("set*.json")):
        if json_file.name.endswith(".meta.json") or json_file.name.endswith(".error.json"):
            continue
        key = json_file.stem
        with open(json_file) as f:
            data = json.load(f)
            data.setdefault("status", "success")
            results[key] = data
    return results


def parse_key(key: str) -> tuple[int, str]:
    """Parse 'set1_fullcorrect' -> (1, 'fullcorrect')."""
    parts = key.split("_", 1)
    set_num = int(parts[0].replace("set", ""))
    variant = parts[1]
    return set_num, variant


def manifest_expected_section_issues(manifest: dict) -> dict[str, dict]:
    """
    From a manifest, derive per-section expected issues.
    Returns: {section_name: {"affected_questions": [...], "issue_count": N, "issue_types": [...]}}
    """
    section_issues = {}
    for file_info in manifest.get("files", []):
        filename = file_info["file"]
        section = FILE_TO_SECTION.get(filename)
        if not section:
            for pattern_key, sec_name in FILE_TO_SECTION.items():
                if pattern_key.lower() in filename.lower():
                    section = sec_name
                    break
        if section:
            section_issues[section] = {
                "affected_questions": file_info.get("affected_questions", []),
                "issue_count": file_info.get("issue_count", 0),
                "issue_types": file_info.get("issue_types", []),
            }
    return section_issues


def analyze_result(eval_result: dict, manifest: dict, rubric: dict) -> dict:
    """Analyze a single evaluation result against its manifest and rubric."""
    analysis = {
        "status": eval_result.get("status", "unknown"),
        "final_score": eval_result.get("finalScore"),
        "section_results": eval_result.get("sectionResults", {}),
        "expected_issues": manifest.get("total_issues", 0),
        "expected_affected_questions": manifest.get("affected_questions", []),
        "variant": manifest.get("variant"),
        "is_fullcorrect": manifest.get("variant") == "fullcorrect",
        "section_analysis": {},
        "per_question_analysis": {},
        "issues": [],
        "successes": [],
    }

    if eval_result.get("status") != "success":
        analysis["issues"].append(f"Evaluation did not succeed: {eval_result.get('error', 'unknown')}")
        return analysis

    section_expected = manifest_expected_section_issues(manifest)
    rubric_result = eval_result.get("rubricResult", {})

    for section_name, questions in rubric_result.items():
        expected = section_expected.get(section_name, {})
        affected_qs = expected.get("affected_questions", ["none"])
        has_issues = expected.get("issue_count", 0) > 0

        section_analysis = {
            "total_max": 0,
            "total_obtained": 0,
            "percentage": 0,
            "expected_affected_questions": affected_qs,
            "expected_issue_count": expected.get("issue_count", 0),
            "question_results": [],
            "correct_deductions": [],
            "missed_deductions": [],
            "false_deductions": [],
        }

        for q in questions:
            q_num = str(q.get("questionNumber", ""))
            max_pts = q.get("MaxPoints", 0)
            obtained = q.get("ObtainedPoints", 0)
            comments = q.get("Comments", "")

            section_analysis["total_max"] += max_pts
            section_analysis["total_obtained"] += obtained

            q_should_be_affected = q_num in affected_qs and affected_qs != ["none"]
            q_has_deduction = obtained < max_pts

            q_result = {
                "question": q_num,
                "max_points": max_pts,
                "obtained": obtained,
                "percentage": round(obtained / max_pts * 100, 1) if max_pts > 0 else 0,
                "should_be_affected": q_should_be_affected,
                "has_deduction": q_has_deduction,
                "comments": comments,
            }
            section_analysis["question_results"].append(q_result)

            if q_should_be_affected and q_has_deduction:
                section_analysis["correct_deductions"].append(q_num)
            elif q_should_be_affected and not q_has_deduction:
                section_analysis["missed_deductions"].append(q_num)
            elif not q_should_be_affected and q_has_deduction and not analysis["is_fullcorrect"]:
                section_analysis["false_deductions"].append(q_num)

        total_max = section_analysis["total_max"]
        section_analysis["percentage"] = round(
            section_analysis["total_obtained"] / total_max * 100, 1
        ) if total_max > 0 else 0

        analysis["section_analysis"][section_name] = section_analysis

        for q_num in section_analysis["missed_deductions"]:
            analysis["issues"].append(
                f"{section_name} Q{q_num}: Affected in manifest but evaluator gave full marks (missed deduction)"
            )

        for q_num in section_analysis["false_deductions"]:
            analysis["issues"].append(
                f"{section_name} Q{q_num}: NOT affected in manifest but evaluator deducted points (false deduction)"
            )

        for q_num in section_analysis["correct_deductions"]:
            analysis["successes"].append(
                f"{section_name} Q{q_num}: Correctly identified and deducted for affected question"
            )

    if analysis["is_fullcorrect"]:
        if analysis["final_score"] is not None and analysis["final_score"] < 95:
            analysis["issues"].append(
                f"Fullcorrect variant scored only {analysis['final_score']}% (expected ~100%)"
            )
        elif analysis["final_score"] is not None and analysis["final_score"] >= 95:
            analysis["successes"].append(
                f"Fullcorrect variant correctly scored {analysis['final_score']}%"
            )

    return analysis


def generate_report(
    results: dict,
    run_dir: Path,
    iteration: int | None = None,
) -> str:
    """Generate a detailed markdown report comparing results with manifests."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    iter_label = f" (Iteration {iteration})" if iteration else ""

    lines = [
        f"# Evaluation Agent Test Report{iter_label}",
        f"",
        f"**Generated:** {timestamp}  ",
        f"**Results Directory:** `{run_dir}`  ",
        f"",
    ]

    # Collect analyses
    all_analyses = {}
    sets_data: dict[int, dict] = {}

    for key, eval_result in sorted(results.items()):
        set_num, variant = parse_key(key)
        manifest = load_manifest(set_num, variant)
        rubric_path = get_rubric_path(set_num)
        with open(rubric_path) as f:
            rubric = json.load(f)

        analysis = analyze_result(eval_result, manifest, rubric)
        all_analyses[key] = analysis

        if set_num not in sets_data:
            sets_data[set_num] = {}
        sets_data[set_num][variant] = analysis

    # ── Executive Summary ──
    total_evals = len(all_analyses)
    successful = sum(1 for a in all_analyses.values() if a["status"] == "success")
    failed = total_evals - successful

    total_issues_found = sum(len(a.get("issues", [])) for a in all_analyses.values())
    total_successes = sum(len(a.get("successes", [])) for a in all_analyses.values())

    all_correct_deductions = 0
    all_missed_deductions = 0
    all_false_deductions = 0
    for a in all_analyses.values():
        for sec in a.get("section_analysis", {}).values():
            all_correct_deductions += len(sec.get("correct_deductions", []))
            all_missed_deductions += len(sec.get("missed_deductions", []))
            all_false_deductions += len(sec.get("false_deductions", []))

    total_deduction_checks = all_correct_deductions + all_missed_deductions
    detection_accuracy = round(
        all_correct_deductions / total_deduction_checks * 100, 1
    ) if total_deduction_checks > 0 else 0

    false_positive_total = all_false_deductions + all_correct_deductions + all_missed_deductions
    false_positive_rate = round(
        all_false_deductions / false_positive_total * 100, 1
    ) if false_positive_total > 0 else 0

    lines.extend([
        "## Executive Summary",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Total Evaluations | {total_evals} |",
        f"| Successful | {successful} |",
        f"| Failed | {failed} |",
        f"| Issue Detection Accuracy | {detection_accuracy}% ({all_correct_deductions}/{total_deduction_checks}) |",
        f"| False Deduction Rate | {false_positive_rate}% ({all_false_deductions}/{false_positive_total}) |",
        f"| Total Quality Issues | {total_issues_found} |",
        f"| Total Correct Behaviors | {total_successes} |",
        "",
    ])

    # Fullcorrect accuracy
    fullcorrect_scores = []
    for key, analysis in all_analyses.items():
        if analysis.get("is_fullcorrect") and analysis.get("final_score") is not None:
            fullcorrect_scores.append(analysis["final_score"])

    if fullcorrect_scores:
        avg_fc = round(sum(fullcorrect_scores) / len(fullcorrect_scores), 1)
        min_fc = min(fullcorrect_scores)
        max_fc = max(fullcorrect_scores)
        lines.extend([
            "### Fullcorrect Variant Scoring",
            "",
            f"Fullcorrect submissions should score ~100%. "
            f"Avg: **{avg_fc}%**, Min: **{min_fc}%**, Max: **{max_fc}%**",
            "",
        ])

    # Score monotonicity check
    lines.extend(["### Score Monotonicity (should decrease with more errors)", ""])
    lines.append("| Set | fullcorrect | 1wrong | 2wrong | 3wrong | 4wrong | 5wrong | Monotonic? |")
    lines.append("|-----|-------------|--------|--------|--------|--------|--------|------------|")

    for set_num in sorted(sets_data.keys()):
        set_variants = sets_data[set_num]
        scores = []
        score_cells = []
        for v in ALL_VARIANTS:
            a = set_variants.get(v)
            if a and a.get("final_score") is not None:
                s = a["final_score"]
                scores.append(s)
                score_cells.append(f"{s}")
            else:
                score_cells.append("N/A")
                scores.append(None)

        is_monotonic = True
        for i in range(1, len(scores)):
            if scores[i] is not None and scores[i - 1] is not None:
                if scores[i] > scores[i - 1]:
                    is_monotonic = False
                    break

        mono_label = "Yes" if is_monotonic else "**NO**"
        lines.append(f"| Set {set_num} | {' | '.join(score_cells)} | {mono_label} |")

    lines.append("")

    # ── Areas Working Well ──
    lines.extend(["## Areas Working Well", ""])
    strength_categories: dict[str, list[str]] = {}
    for key, analysis in sorted(all_analyses.items()):
        for s in analysis.get("successes", []):
            cat = s.split(":")[0] if ":" in s else "General"
            strength_categories.setdefault(cat, []).append(f"- **{key}**: {s}")

    if strength_categories:
        for cat, items in sorted(strength_categories.items()):
            lines.append(f"### {cat}")
            lines.extend(items[:10])
            if len(items) > 10:
                lines.append(f"- ... and {len(items) - 10} more")
            lines.append("")
    else:
        lines.append("No specific strengths identified from this run.\n")

    # ── Areas Needing Improvement ──
    lines.extend(["## Areas Needing Improvement", ""])
    issue_categories: dict[str, list[str]] = {}
    for key, analysis in sorted(all_analyses.items()):
        for issue in analysis.get("issues", []):
            if "missed deduction" in issue.lower():
                cat = "Missed Deductions (False Negatives)"
            elif "false deduction" in issue.lower():
                cat = "False Deductions (False Positives)"
            elif "fullcorrect" in issue.lower():
                cat = "Fullcorrect Scoring"
            elif "did not succeed" in issue.lower():
                cat = "Evaluation Failures"
            else:
                cat = "Other"
            issue_categories.setdefault(cat, []).append(f"- **{key}**: {issue}")

    if issue_categories:
        for cat, items in sorted(issue_categories.items()):
            lines.append(f"### {cat}")
            lines.extend(items)
            lines.append("")
    else:
        lines.append("No issues identified - all evaluations matched expectations.\n")

    # ── Per-Section Analysis ──
    lines.extend(["## Per-Section Performance Across All Sets", ""])

    section_stats: dict[str, dict] = {}
    for analysis in all_analyses.values():
        if analysis.get("status") != "success":
            continue
        for sec_name, sec_data in analysis.get("section_analysis", {}).items():
            if sec_name not in section_stats:
                section_stats[sec_name] = {
                    "correct": 0, "missed": 0, "false": 0,
                    "scores": [], "fullcorrect_scores": [],
                }
            stats = section_stats[sec_name]
            stats["correct"] += len(sec_data.get("correct_deductions", []))
            stats["missed"] += len(sec_data.get("missed_deductions", []))
            stats["false"] += len(sec_data.get("false_deductions", []))
            stats["scores"].append(sec_data.get("percentage", 0))
            if analysis.get("is_fullcorrect"):
                stats["fullcorrect_scores"].append(sec_data.get("percentage", 0))

    if section_stats:
        lines.append("| Section | Avg Score | FC Avg | Correct Deductions | Missed | False Positives | Detection Rate |")
        lines.append("|---------|-----------|--------|--------------------|--------|-----------------|----------------|")
        for sec_name in sorted(section_stats.keys()):
            s = section_stats[sec_name]
            avg = round(sum(s["scores"]) / len(s["scores"]), 1) if s["scores"] else 0
            fc_avg = round(sum(s["fullcorrect_scores"]) / len(s["fullcorrect_scores"]), 1) if s["fullcorrect_scores"] else 0
            total_checks = s["correct"] + s["missed"]
            det_rate = round(s["correct"] / total_checks * 100, 1) if total_checks > 0 else 100
            lines.append(
                f"| {sec_name} | {avg}% | {fc_avg}% | {s['correct']} | {s['missed']} | {s['false']} | {det_rate}% |"
            )
        lines.append("")

    # ── Detailed Per-Set Analysis ──
    lines.extend(["---", "", "## Detailed Per-Set Analysis", ""])

    for set_num in sorted(sets_data.keys()):
        set_variants = sets_data[set_num]
        rubric_path = get_rubric_path(set_num)
        with open(rubric_path) as f:
            rubric = json.load(f)

        lines.extend([f"### Set {set_num}", ""])

        rubric_sections = list(rubric.keys())
        lines.append(f"**Rubric sections:** {', '.join(rubric_sections)}  ")
        lines.append("")

        # Summary table for this set
        lines.append("| Variant | Status | Final Score | " + " | ".join(rubric_sections) + " | Issues Found | Missed Deductions | False Deductions |")
        lines.append("|---------|--------|-------------|" + "|".join(["------" for _ in rubric_sections]) + "|--------------|-------------------|------------------|")

        for variant in ALL_VARIANTS:
            analysis = set_variants.get(variant)
            if not analysis:
                continue

            status = analysis.get("status", "?")
            score = analysis.get("final_score")
            score_str = f"{score}" if score is not None else "N/A"

            sec_scores = []
            total_missed = 0
            total_false = 0
            for sec_name in rubric_sections:
                sec_data = analysis.get("section_analysis", {}).get(sec_name)
                if sec_data:
                    sec_scores.append(f"{sec_data['percentage']}%")
                    total_missed += len(sec_data.get("missed_deductions", []))
                    total_false += len(sec_data.get("false_deductions", []))
                else:
                    sec_scores.append("N/A")

            lines.append(
                f"| {variant} | {status} | {score_str} | "
                + " | ".join(sec_scores)
                + f" | {len(analysis.get('issues', []))} | {total_missed} | {total_false} |"
            )

        lines.append("")

        # Detailed per-variant breakdown
        for variant in ALL_VARIANTS:
            analysis = set_variants.get(variant)
            if not analysis or analysis.get("status") != "success":
                continue

            manifest = load_manifest(set_num, variant)
            lines.extend([
                f"#### Set {set_num} - {variant}",
                "",
                f"**Manifest:** {manifest.get('total_issues', 0)} total issues, "
                f"affected questions: {manifest.get('affected_questions', [])}  ",
                f"**Final Score:** {analysis.get('final_score', 'N/A')}  ",
                "",
            ])

            section_expected = manifest_expected_section_issues(manifest)

            for sec_name in rubric_sections:
                sec_data = analysis.get("section_analysis", {}).get(sec_name)
                if not sec_data:
                    continue

                expected = section_expected.get(sec_name, {})
                lines.extend([
                    f"**{sec_name}** (Score: {sec_data['percentage']}%, "
                    f"Expected issues: {expected.get('issue_count', 0)}, "
                    f"Affected Qs: {expected.get('affected_questions', ['none'])})",
                    "",
                ])

                if sec_data.get("question_results"):
                    lines.append("| Q# | Max | Obtained | % | Should Be Affected | Deducted | Verdict | LLM Comment |")
                    lines.append("|----|-----|----------|---|-------------------|----------|---------|-------------|")

                    for qr in sec_data["question_results"]:
                        should_affect = "Yes" if qr["should_be_affected"] else "No"
                        deducted = "Yes" if qr["has_deduction"] else "No"

                        if qr["should_be_affected"] and qr["has_deduction"]:
                            verdict = "CORRECT"
                        elif qr["should_be_affected"] and not qr["has_deduction"]:
                            verdict = "**MISSED**"
                        elif not qr["should_be_affected"] and qr["has_deduction"]:
                            if analysis.get("is_fullcorrect"):
                                verdict = "**FALSE DEDUCTION**"
                            else:
                                verdict = "FALSE DEDUCTION"
                        else:
                            verdict = "CORRECT"

                        comment_text = qr.get("comments", "").replace("|", "\\|").replace("\n", " ")
                        lines.append(
                            f"| Q{qr['question']} | {qr['max_points']} | {qr['obtained']} | "
                            f"{qr['percentage']}% | {should_affect} | {deducted} | {verdict} | {comment_text} |"
                        )

                    lines.append("")

            if analysis.get("issues"):
                lines.append("**Issues:**")
                for issue in analysis["issues"]:
                    lines.append(f"- {issue}")
                lines.append("")

            if analysis.get("successes"):
                lines.append("**Correct Behaviors:**")
                for s in analysis["successes"]:
                    lines.append(f"- {s}")
                lines.append("")

    # ── Recommendations ──
    lines.extend(["---", "", "## Recommendations", ""])

    recommendations = []

    if all_missed_deductions > 0:
        recommendations.append(
            f"**Reduce false negatives:** {all_missed_deductions} questions with known issues "
            f"were given full marks. Review evaluation prompts and rubric instructions to improve "
            f"detection of `removed_answer` and `broken_logic_or_syntax` issues."
        )

    if all_false_deductions > 0:
        recommendations.append(
            f"**Reduce false positives:** {all_false_deductions} questions without known issues "
            f"received point deductions. The evaluator may be over-penalizing or misinterpreting "
            f"correct but unconventional solutions."
        )

    if fullcorrect_scores and min(fullcorrect_scores) < 90:
        recommendations.append(
            f"**Improve fullcorrect accuracy:** Some fullcorrect variants scored below 90% "
            f"(minimum: {min(fullcorrect_scores)}%). The evaluator should give near-perfect "
            f"scores to fully correct submissions."
        )

    any_non_monotonic = False
    for set_num in sorted(sets_data.keys()):
        set_variants = sets_data[set_num]
        scores = [set_variants.get(v, {}).get("final_score") for v in ALL_VARIANTS]
        for i in range(1, len(scores)):
            if scores[i] is not None and scores[i - 1] is not None:
                if scores[i] > scores[i - 1]:
                    any_non_monotonic = True
                    break

    if any_non_monotonic:
        recommendations.append(
            "**Score monotonicity:** Scores do not consistently decrease as more errors "
            "are introduced. This suggests the evaluator's sensitivity to error severity "
            "needs calibration."
        )

    if failed > 0:
        recommendations.append(
            f"**Fix evaluation failures:** {failed} evaluations failed to complete. "
            f"Review error logs and ensure the pipeline is robust."
        )

    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"{i}. {rec}")
            lines.append("")
    else:
        lines.append("No specific recommendations - the evaluation agent is performing well across all test cases.\n")

    return "\n".join(lines)


def generate_html_report(
    results: dict,
    run_dir: Path,
    iteration: int | None = None,
) -> str:
    """Generate a visual HTML report with charts comparing results with manifests."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    iter_label = f" (Iteration {iteration})" if iteration else ""

    all_analyses = {}
    sets_data: dict[int, dict] = {}

    for key, eval_result in sorted(results.items()):
        set_num, variant = parse_key(key)
        manifest = load_manifest(set_num, variant)
        rubric_path = get_rubric_path(set_num)
        with open(rubric_path) as f:
            rubric = json.load(f)
        analysis = analyze_result(eval_result, manifest, rubric)
        all_analyses[key] = analysis
        if set_num not in sets_data:
            sets_data[set_num] = {}
        sets_data[set_num][variant] = analysis

    total_evals = len(all_analyses)
    successful = sum(1 for a in all_analyses.values() if a["status"] == "success")
    failed = total_evals - successful

    all_correct = all_missed = all_false = 0
    for a in all_analyses.values():
        for sec in a.get("section_analysis", {}).values():
            all_correct += len(sec.get("correct_deductions", []))
            all_missed += len(sec.get("missed_deductions", []))
            all_false += len(sec.get("false_deductions", []))

    total_checks = all_correct + all_missed
    detection_accuracy = round(all_correct / total_checks * 100, 1) if total_checks > 0 else 0
    fp_total = all_false + all_correct + all_missed
    false_positive_rate = round(all_false / fp_total * 100, 1) if fp_total > 0 else 0

    fullcorrect_scores = [
        a["final_score"] for a in all_analyses.values()
        if a.get("is_fullcorrect") and a.get("final_score") is not None
    ]
    fc_avg = round(sum(fullcorrect_scores) / len(fullcorrect_scores), 1) if fullcorrect_scores else 0

    # Per-section stats
    section_stats: dict[str, dict] = {}
    for a in all_analyses.values():
        if a.get("status") != "success":
            continue
        for sec_name, sec_data in a.get("section_analysis", {}).items():
            if sec_name not in section_stats:
                section_stats[sec_name] = {"correct": 0, "missed": 0, "false": 0, "scores": [], "fc_scores": []}
            s = section_stats[sec_name]
            s["correct"] += len(sec_data.get("correct_deductions", []))
            s["missed"] += len(sec_data.get("missed_deductions", []))
            s["false"] += len(sec_data.get("false_deductions", []))
            s["scores"].append(sec_data.get("percentage", 0))
            if a.get("is_fullcorrect"):
                s["fc_scores"].append(sec_data.get("percentage", 0))

    # Build chart data
    score_chart_labels = json.dumps(ALL_VARIANTS)
    score_datasets = []
    colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]
    for i, set_num in enumerate(sorted(sets_data.keys())):
        scores = []
        for v in ALL_VARIANTS:
            a = sets_data[set_num].get(v)
            scores.append(a["final_score"] if a and a.get("final_score") is not None else "null")
        score_datasets.append({
            "label": f"Set {set_num}",
            "data": scores,
            "borderColor": colors[i % len(colors)],
            "backgroundColor": colors[i % len(colors)] + "33",
            "tension": 0.3,
            "fill": False,
        })

    sec_names = sorted(section_stats.keys())
    det_rates = []
    for sn in sec_names:
        s = section_stats[sn]
        t = s["correct"] + s["missed"]
        det_rates.append(round(s["correct"] / t * 100, 1) if t > 0 else 100)

    # Build per-set detail HTML
    set_details_html = ""
    for set_num in sorted(sets_data.keys()):
        set_variants = sets_data[set_num]
        rubric_path = get_rubric_path(set_num)
        with open(rubric_path) as f:
            rubric = json.load(f)
        rubric_sections = list(rubric.keys())

        rows_html = ""
        for variant in ALL_VARIANTS:
            a = set_variants.get(variant)
            if not a:
                continue
            status = a.get("status", "?")
            score = a.get("final_score")
            score_str = f"{score}%" if score is not None else "N/A"
            status_cls = "success" if status == "success" else "error"

            sec_cells = ""
            total_missed = total_false = 0
            for sec_name in rubric_sections:
                sec_data = a.get("section_analysis", {}).get(sec_name)
                if sec_data:
                    pct = sec_data["percentage"]
                    cls = "high" if pct >= 80 else ("mid" if pct >= 50 else "low")
                    sec_cells += f'<td class="score-{cls}">{pct}%</td>'
                    total_missed += len(sec_data.get("missed_deductions", []))
                    total_false += len(sec_data.get("false_deductions", []))
                else:
                    sec_cells += '<td class="na">N/A</td>'

            score_cls = ""
            if score is not None:
                score_cls = "high" if score >= 80 else ("mid" if score >= 50 else "low")

            rows_html += f"""<tr>
                <td><span class="variant-badge">{variant}</span></td>
                <td class="status-{status_cls}">{status}</td>
                <td class="score-{score_cls}"><strong>{score_str}</strong></td>
                {sec_cells}
                <td>{total_missed}</td>
                <td>{total_false}</td>
            </tr>"""

        sec_headers = "".join(f"<th>{s}</th>" for s in rubric_sections)

        # Per-variant question detail
        variant_details = ""
        for variant in ALL_VARIANTS:
            a = set_variants.get(variant)
            if not a or a.get("status") != "success":
                continue
            manifest = load_manifest(set_num, variant)
            section_expected = manifest_expected_section_issues(manifest)

            q_tables = ""
            for sec_name in rubric_sections:
                sec_data = a.get("section_analysis", {}).get(sec_name)
                if not sec_data or not sec_data.get("question_results"):
                    continue
                expected = section_expected.get(sec_name, {})
                q_rows = ""
                for qr in sec_data["question_results"]:
                    if qr["should_be_affected"] and qr["has_deduction"]:
                        verdict = "CORRECT"
                        v_cls = "correct"
                    elif qr["should_be_affected"] and not qr["has_deduction"]:
                        verdict = "MISSED"
                        v_cls = "missed"
                    elif not qr["should_be_affected"] and qr["has_deduction"] and not a.get("is_fullcorrect"):
                        verdict = "FALSE POS"
                        v_cls = "false-pos"
                    elif not qr["should_be_affected"] and qr["has_deduction"] and a.get("is_fullcorrect"):
                        verdict = "FALSE POS"
                        v_cls = "false-pos"
                    else:
                        verdict = "CORRECT"
                        v_cls = "correct"
                    pct_cls = "high" if qr["percentage"] >= 80 else ("mid" if qr["percentage"] >= 50 else "low")
                    comment_html = html_mod.escape(qr.get("comments", ""))
                    q_rows += f"""<tr>
                        <td>Q{qr['question']}</td>
                        <td>{qr['max_points']}</td>
                        <td>{qr['obtained']}</td>
                        <td class="score-{pct_cls}">{qr['percentage']}%</td>
                        <td>{"Yes" if qr["should_be_affected"] else "No"}</td>
                        <td class="verdict-{v_cls}">{verdict}</td>
                        <td class="llm-comment">{comment_html}</td>
                    </tr>"""
                q_tables += f"""<div class="section-block">
                    <h5>{sec_name} <span class="section-score">({sec_data['percentage']}%)</span>
                        <span class="issue-info">Expected issues: {expected.get('issue_count', 0)}, Affected Qs: {expected.get('affected_questions', ['none'])}</span>
                    </h5>
                    <table class="q-table"><thead><tr><th>Q#</th><th>Max</th><th>Got</th><th>%</th><th>Should Affect</th><th>Verdict</th><th>LLM Comment</th></tr></thead>
                    <tbody>{q_rows}</tbody></table>
                </div>"""

            variant_details += f"""<details class="variant-detail">
                <summary><strong>{variant}</strong> — Score: {a.get('final_score', 'N/A')}%,
                    Issues: {manifest.get('total_issues', 0)}, Affected Qs: {manifest.get('affected_questions', [])}</summary>
                <div class="variant-body">{q_tables}</div>
            </details>"""

        set_details_html += f"""<div class="set-card" id="set-{set_num}">
            <h3>Set {set_num}</h3>
            <p class="rubric-info">Sections: {', '.join(rubric_sections)}</p>
            <table class="set-table"><thead><tr>
                <th>Variant</th><th>Status</th><th>Score</th>{sec_headers}<th>Missed</th><th>False Pos</th>
            </tr></thead><tbody>{rows_html}</tbody></table>
            <div class="variant-details">{variant_details}</div>
        </div>"""

    # Issues lists
    missed_items = []
    false_items = []
    for key, a in sorted(all_analyses.items()):
        for issue in a.get("issues", []):
            if "missed deduction" in issue.lower():
                missed_items.append(f"<li><strong>{key}</strong>: {issue}</li>")
            elif "false deduction" in issue.lower():
                false_items.append(f"<li><strong>{key}</strong>: {issue}</li>")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evaluation Report{iter_label}</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#0f172a;color:#e2e8f0;line-height:1.6}}
.container{{max-width:1400px;margin:0 auto;padding:24px}}
h1{{font-size:1.8rem;margin-bottom:4px}}
h2{{font-size:1.4rem;margin:32px 0 16px;padding-bottom:8px;border-bottom:1px solid #334155}}
h3{{font-size:1.2rem;margin-bottom:12px;color:#93c5fd}}
h5{{font-size:.95rem;color:#cbd5e1;margin-bottom:8px}}
.subtitle{{color:#94a3b8;font-size:.9rem;margin-bottom:24px}}
.grid{{display:grid;gap:16px}}
.grid-4{{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}}
.grid-3{{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}}
.grid-2{{grid-template-columns:repeat(auto-fit,minmax(400px,1fr))}}
.card{{background:#1e293b;border-radius:12px;padding:20px;border:1px solid #334155}}
.card-accent{{border-left:4px solid #3b82f6}}
.metric-value{{font-size:2rem;font-weight:700;line-height:1.2}}
.metric-label{{font-size:.85rem;color:#94a3b8;margin-top:2px}}
.text-green{{color:#34d399}}.text-red{{color:#f87171}}.text-yellow{{color:#fbbf24}}.text-blue{{color:#60a5fa}}.text-purple{{color:#a78bfa}}
table{{width:100%;border-collapse:collapse;font-size:.85rem;margin:8px 0}}
th{{background:#334155;padding:8px 10px;text-align:left;font-weight:600;color:#cbd5e1;position:sticky;top:0}}
td{{padding:7px 10px;border-bottom:1px solid #1e293b}}
tr:hover{{background:#334155}}
.set-table th,.set-table td{{text-align:center}}
.set-table th:first-child,.set-table td:first-child{{text-align:left}}
.q-table{{font-size:.8rem}}
.q-table th{{background:#1e293b;font-size:.75rem}}
.score-high{{color:#34d399;font-weight:600}}.score-mid{{color:#fbbf24}}.score-low{{color:#f87171;font-weight:600}}
.na{{color:#64748b}}
.status-success{{color:#34d399}}.status-error{{color:#f87171}}
.verdict-correct{{color:#34d399;font-weight:600}}.verdict-missed{{color:#f87171;font-weight:700;background:#451a1a;border-radius:4px;padding:2px 6px}}
.verdict-false-pos{{color:#fbbf24;font-weight:600;background:#3b2f00;border-radius:4px;padding:2px 6px}}
.variant-badge{{background:#334155;padding:2px 10px;border-radius:12px;font-size:.8rem;font-weight:500}}
.llm-comment{{font-size:.75rem;color:#94a3b8;text-align:left;max-width:500px;line-height:1.4}}
.set-card{{background:#1e293b;border-radius:12px;padding:24px;border:1px solid #334155;margin-bottom:24px}}
.rubric-info{{color:#94a3b8;font-size:.85rem;margin-bottom:12px}}
.section-block{{margin:12px 0;padding:12px;background:#0f172a;border-radius:8px}}
.section-score{{color:#60a5fa;font-weight:400}}
.issue-info{{color:#64748b;font-size:.75rem;font-weight:400;margin-left:8px}}
.variant-details{{margin-top:16px}}
details{{margin:4px 0}}
summary{{cursor:pointer;padding:8px 12px;background:#0f172a;border-radius:6px;font-size:.9rem;border:1px solid #334155}}
summary:hover{{background:#1a2744}}
.variant-body{{padding:12px 0 4px}}
.chart-container{{position:relative;height:350px;width:100%}}
.issues-list{{max-height:300px;overflow-y:auto;font-size:.83rem}}
.issues-list li{{padding:4px 0;border-bottom:1px solid #1e293b}}
.mono-table td:last-child{{font-weight:700}}
.mono-yes{{color:#34d399}}.mono-no{{color:#f87171}}
.nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}
.nav a{{background:#334155;color:#e2e8f0;padding:6px 16px;border-radius:8px;text-decoration:none;font-size:.85rem}}
.nav a:hover{{background:#475569}}
</style>
</head>
<body>
<div class="container">
<h1>Evaluation Agent Test Report{iter_label}</h1>
<p class="subtitle">Generated: {timestamp} &bull; Results: <code>{run_dir}</code></p>

<nav class="nav">
    <a href="#summary">Summary</a>
    <a href="#charts">Charts</a>
    <a href="#sections">Sections</a>
    <a href="#issues">Issues</a>
    {"".join(f'<a href="#set-{s}">Set {s}</a>' for s in sorted(sets_data.keys()))}
</nav>

<h2 id="summary">Executive Summary</h2>
<div class="grid grid-4">
    <div class="card card-accent"><div class="metric-value text-blue">{successful}/{total_evals}</div><div class="metric-label">Evaluations Succeeded</div></div>
    <div class="card card-accent"><div class="metric-value text-green">{detection_accuracy}%</div><div class="metric-label">Issue Detection Accuracy ({all_correct}/{total_checks})</div></div>
    <div class="card card-accent"><div class="metric-value text-yellow">{false_positive_rate}%</div><div class="metric-label">False Deduction Rate ({all_false}/{fp_total})</div></div>
    <div class="card card-accent"><div class="metric-value text-purple">{fc_avg}%</div><div class="metric-label">Fullcorrect Avg Score (expect ~100%)</div></div>
</div>

<h2 id="charts">Score Trends &amp; Detection Analysis</h2>
<div class="grid grid-2">
    <div class="card"><h3>Scores by Variant</h3><div class="chart-container"><canvas id="scoreTrend"></canvas></div></div>
    <div class="card"><h3>Per-Section Detection Rate</h3><div class="chart-container"><canvas id="detectionChart"></canvas></div></div>
</div>

<div class="grid grid-2" style="margin-top:16px">
    <div class="card"><h3>Detection Breakdown</h3><div class="chart-container"><canvas id="breakdownChart"></canvas></div></div>
    <div class="card">
        <h3>Score Monotonicity</h3>
        <table class="mono-table"><thead><tr><th>Set</th>{"".join(f"<th>{v}</th>" for v in ALL_VARIANTS)}<th>Monotonic?</th></tr></thead><tbody>"""

    for set_num in sorted(sets_data.keys()):
        sv = sets_data[set_num]
        scores = []
        cells = ""
        for v in ALL_VARIANTS:
            a = sv.get(v)
            s = a["final_score"] if a and a.get("final_score") is not None else None
            scores.append(s)
            cls = ""
            if s is not None:
                cls = "score-high" if s >= 80 else ("score-mid" if s >= 50 else "score-low")
            cells += f'<td class="{cls}">{s if s is not None else "N/A"}</td>'
        mono = True
        for i in range(1, len(scores)):
            if scores[i] is not None and scores[i-1] is not None and scores[i] > scores[i-1]:
                mono = False
                break
        m_cls = "mono-yes" if mono else "mono-no"
        html += f'<tr><td>Set {set_num}</td>{cells}<td class="{m_cls}">{"Yes" if mono else "NO"}</td></tr>'

    html += f"""</tbody></table>
    </div>
</div>

<h2 id="sections">Per-Section Performance</h2>
<div class="grid grid-3">"""

    for sec_name in sec_names:
        s = section_stats[sec_name]
        avg = round(sum(s["scores"]) / len(s["scores"]), 1) if s["scores"] else 0
        fc = round(sum(s["fc_scores"]) / len(s["fc_scores"]), 1) if s["fc_scores"] else 0
        t = s["correct"] + s["missed"]
        dr = round(s["correct"] / t * 100, 1) if t > 0 else 100
        dr_cls = "text-green" if dr >= 80 else ("text-yellow" if dr >= 60 else "text-red")
        html += f"""<div class="card">
            <h3>{sec_name}</h3>
            <div class="grid grid-3" style="margin:8px 0">
                <div><div class="metric-value {dr_cls}" style="font-size:1.5rem">{dr}%</div><div class="metric-label">Detection Rate</div></div>
                <div><div class="metric-value text-blue" style="font-size:1.5rem">{avg}%</div><div class="metric-label">Avg Score</div></div>
                <div><div class="metric-value text-purple" style="font-size:1.5rem">{fc}%</div><div class="metric-label">FC Avg</div></div>
            </div>
            <table><tr><td>Correct Deductions</td><td class="text-green">{s['correct']}</td></tr>
            <tr><td>Missed Deductions</td><td class="text-red">{s['missed']}</td></tr>
            <tr><td>False Positives</td><td class="text-yellow">{s['false']}</td></tr></table>
        </div>"""

    html += f"""</div>

<h2 id="issues">Issues Detail</h2>
<div class="grid grid-2">
    <div class="card"><h3 class="text-red">Missed Deductions ({len(missed_items)})</h3>
        <ul class="issues-list">{"".join(missed_items) if missed_items else "<li>None</li>"}</ul></div>
    <div class="card"><h3 class="text-yellow">False Deductions ({len(false_items)})</h3>
        <ul class="issues-list">{"".join(false_items) if false_items else "<li>None</li>"}</ul></div>
</div>

<h2>Detailed Per-Set Results</h2>
{set_details_html}

</div>

<script>
const scoreTrendCtx = document.getElementById('scoreTrend').getContext('2d');
new Chart(scoreTrendCtx, {{
    type: 'line',
    data: {{ labels: {score_chart_labels}, datasets: {json.dumps(score_datasets)} }},
    options: {{
        responsive: true, maintainAspectRatio: false,
        scales: {{
            y: {{ min: 0, max: 105, title: {{ display: true, text: 'Score %', color: '#94a3b8' }}, grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }},
            x: {{ grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }}
        }},
        plugins: {{ legend: {{ labels: {{ color: '#e2e8f0' }} }} }}
    }}
}});

const detCtx = document.getElementById('detectionChart').getContext('2d');
new Chart(detCtx, {{
    type: 'bar',
    data: {{
        labels: {json.dumps(sec_names)},
        datasets: [{{
            label: 'Detection Rate %',
            data: {json.dumps(det_rates)},
            backgroundColor: {json.dumps(det_rates)}.map(v => v >= 80 ? '#34d39966' : v >= 60 ? '#fbbf2466' : '#f8717166'),
            borderColor: {json.dumps(det_rates)}.map(v => v >= 80 ? '#34d399' : v >= 60 ? '#fbbf24' : '#f87171'),
            borderWidth: 2, borderRadius: 6
        }}]
    }},
    options: {{
        responsive: true, maintainAspectRatio: false,
        scales: {{
            y: {{ min: 0, max: 105, title: {{ display: true, text: 'Detection Rate %', color: '#94a3b8' }}, grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }},
            x: {{ grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }}
        }},
        plugins: {{ legend: {{ display: false }} }}
    }}
}});

const bkCtx = document.getElementById('breakdownChart').getContext('2d');
new Chart(bkCtx, {{
    type: 'doughnut',
    data: {{
        labels: ['Correct Deductions', 'Missed Deductions', 'False Positives'],
        datasets: [{{ data: [{all_correct}, {all_missed}, {all_false}], backgroundColor: ['#34d399','#f87171','#fbbf24'], borderWidth: 0 }}]
    }},
    options: {{
        responsive: true, maintainAspectRatio: false,
        plugins: {{
            legend: {{ position: 'bottom', labels: {{ color: '#e2e8f0', padding: 16 }} }}
        }}
    }}
}});
</script>
</body></html>"""

    return html


def generate_multi_iteration_report(
    iteration_dirs: list[Path],
    output_path: Path,
) -> str:
    """Generate a cross-iteration comparison report."""
    lines = [
        "# Multi-Iteration Evaluation Report",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Iterations:** {len(iteration_dirs)}  ",
        "",
        "## Score Consistency Across Iterations",
        "",
    ]

    all_iteration_scores: dict[str, list[float]] = {}

    for i, run_dir in enumerate(iteration_dirs, 1):
        results = load_run_results(run_dir)
        for key, eval_result in results.items():
            score = eval_result.get("finalScore")
            if score is not None:
                all_iteration_scores.setdefault(key, []).append(score)

    lines.append("| Test Case | " + " | ".join(f"Iter {i+1}" for i in range(len(iteration_dirs))) + " | Mean | Std Dev | Range |")
    lines.append("|-----------|" + "|".join(["------" for _ in iteration_dirs]) + "|------|---------|-------|")

    for key in sorted(all_iteration_scores.keys()):
        scores = all_iteration_scores[key]
        mean = round(sum(scores) / len(scores), 1)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std_dev = round(variance ** 0.5, 1)
        score_range = round(max(scores) - min(scores), 1)

        score_cells = [str(s) for s in scores]
        while len(score_cells) < len(iteration_dirs):
            score_cells.append("N/A")

        lines.append(
            f"| {key} | " + " | ".join(score_cells)
            + f" | {mean} | {std_dev} | {score_range} |"
        )

    lines.append("")

    high_variance = [
        (key, scores)
        for key, scores in all_iteration_scores.items()
        if len(scores) > 1 and (max(scores) - min(scores)) > 10
    ]

    if high_variance:
        lines.extend(["## High Variance Cases (Range > 10 points)", ""])
        for key, scores in sorted(high_variance, key=lambda x: max(x[1]) - min(x[1]), reverse=True):
            lines.append(f"- **{key}**: scores {scores}, range = {max(scores) - min(scores)}")
        lines.append("")

    report_text = "\n".join(lines)
    with open(output_path, "w") as f:
        f.write(report_text)
    return report_text


def main():
    parser = argparse.ArgumentParser(
        description="Run evaluation agent tests and generate reports",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # 'run' command
    run_parser = subparsers.add_parser("run", help="Run evaluations")
    run_parser.add_argument("--all", action="store_true", help="Run all sets and variants")
    run_parser.add_argument("--sets", nargs="+", type=int, choices=ALL_SETS, help="Which sets to run")
    run_parser.add_argument("--variants", nargs="+", choices=ALL_VARIANTS, help="Which variants to run")
    run_parser.add_argument("--resume", action="store_true", help="Skip already-completed evaluations")
    run_parser.add_argument("--iterations", type=int, default=1, help="Number of iterations to run")
    run_parser.add_argument("--run-id", type=str, help="Custom run ID (default: timestamp)")
    run_parser.add_argument("--max-retries", type=int, default=3, help="Max judge retries per section")
    run_parser.add_argument("--dest-dir", type=str, default=DEFAULT_DEST_DIR, help="Databricks workspace destination directory")

    # 'report' command
    report_parser = subparsers.add_parser("report", help="Generate report from existing results")
    report_parser.add_argument("--results-dir", type=str, help="Path to results directory")
    report_parser.add_argument("--all-iterations", action="store_true", help="Generate multi-iteration report")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "run":
        sets = ALL_SETS if args.all else (args.sets or ALL_SETS)
        variants = args.variants or ALL_VARIANTS

        log("=" * 60)
        log("Evaluation Test Runner")
        log("=" * 60)
        dest_dir = args.dest_dir

        log(f"Sets: {sets}")
        log(f"Variants: {variants}")
        log(f"Iterations: {args.iterations}")
        log(f"Dest dir: {dest_dir}")
        log(f"Total evaluations: {len(sets) * len(variants) * args.iterations}")
        log("=" * 60)

        iteration_dirs = []

        for iteration in range(1, args.iterations + 1):
            log("=" * 60)
            log(f"ITERATION {iteration}/{args.iterations}")
            log("=" * 60)

            if args.iterations > 1:
                run_dir = get_run_dir(RESULTS_BASE_DIR, f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_iter{iteration}")
            else:
                run_dir = get_run_dir(RESULTS_BASE_DIR, args.run_id)

            log(f"Results directory: {run_dir}")

            results = run_evaluations(sets, variants, run_dir, resume=args.resume, dest_dir=dest_dir)
            iteration_dirs.append(run_dir)

            log("Generating reports...")
            report_text = generate_report(results, run_dir, iteration if args.iterations > 1 else None)
            report_path = run_dir / "EVALUATION_REPORT.md"
            with open(report_path, "w") as f:
                f.write(report_text)
            log(f"Markdown report: {report_path}")

            html_text = generate_html_report(results, run_dir, iteration if args.iterations > 1 else None)
            html_path = run_dir / "EVALUATION_REPORT.html"
            with open(html_path, "w") as f:
                f.write(html_text)
            log(f"HTML report: {html_path}")

            summary_path = run_dir / "run_summary.json"
            successful = sum(1 for r in results.values() if r.get("status") == "success")
            failed = sum(1 for r in results.values() if r.get("status") != "success")
            summary = {
                "iteration": iteration,
                "timestamp": datetime.now().isoformat(),
                "sets": sets,
                "variants": variants,
                "total_evaluations": len(results),
                "successful": successful,
                "failed": failed,
                "scores": {
                    k: v.get("finalScore")
                    for k, v in results.items()
                    if v.get("status") == "success"
                },
            }
            with open(summary_path, "w") as f:
                json.dump(summary, f, indent=2)

            log(f"Iteration {iteration} complete: {successful} succeeded, {failed} failed")

        if args.iterations > 1 and len(iteration_dirs) > 1:
            multi_report_path = RESULTS_BASE_DIR / "MULTI_ITERATION_REPORT.md"
            generate_multi_iteration_report(iteration_dirs, multi_report_path)
            log(f"Multi-iteration report: {multi_report_path}")

    elif args.command == "report":
        if args.results_dir:
            run_dir = Path(args.results_dir)
        else:
            run_dir = find_latest_run_dir(RESULTS_BASE_DIR)

        if not run_dir or not run_dir.exists():
            log("No results directory found. Run evaluations first.")
            sys.exit(1)

        if args.all_iterations:
            iteration_dirs = sorted([
                d for d in RESULTS_BASE_DIR.iterdir()
                if d.is_dir() and d.name.startswith("run_")
            ])
            if len(iteration_dirs) < 2:
                log("Need at least 2 iteration directories for multi-iteration report.")
                sys.exit(1)
            multi_report_path = RESULTS_BASE_DIR / "MULTI_ITERATION_REPORT.md"
            generate_multi_iteration_report(iteration_dirs, multi_report_path)
            log(f"Multi-iteration report: {multi_report_path}")
        else:
            log(f"Loading results from: {run_dir}")
            results = load_run_results(run_dir)
            if not results:
                log("No results found in directory.")
                sys.exit(1)

            report_text = generate_report(results, run_dir)
            report_path = run_dir / "EVALUATION_REPORT.md"
            with open(report_path, "w") as f:
                f.write(report_text)
            log(f"Markdown report: {report_path}")

            html_text = generate_html_report(results, run_dir)
            html_path = run_dir / "EVALUATION_REPORT.html"
            with open(html_path, "w") as f:
                f.write(html_text)
            log(f"HTML report: {html_path}")


if __name__ == "__main__":
    main()
