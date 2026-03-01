#!/usr/bin/env python3
import argparse
import csv
import json
import re
from pathlib import Path


DOMAIN_GROUPS = {
    "chat": {"general", "focus", "human-preference", "factuality", "helpful"},
    "if": {"precise if", "ifeval"},
    "stem": {"stem", "math", "mmlu-pro", "gpqa"},
    "code": {"mbpp", "code"},
    "safety": {"safety", "harmlessness"},
}


GROUP_HEADER = ["IF", "STEM", "CODE", "SAFE", "CHAT", "Overall"]


def parse_prediction(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None

    upper = text.upper()
    if upper in {"A", "[[A]]", "0"}:
        return 0
    if upper in {"B", "[[B]]", "1"}:
        return 1

    matches = re.findall(r"\[\[([AB])\]\]", upper)
    if matches:
        return 0 if matches[-1] == "A" else 1
    return None


def normalize_group(domain_value):
    if domain_value is None:
        return None
    domain = str(domain_value).strip().lower()
    for group, members in DOMAIN_GROUPS.items():
        if domain in members:
            return group
    return None


def load_benchmark(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    benchmark = {}
    for item in data:
        case_id = item.get("case_id")
        if not case_id:
            continue
        benchmark[str(case_id)] = {
            "label": item.get("label"),
            "domain": str(item.get("domain", "")).strip().lower(),
            "group": normalize_group(item.get("domain")),
        }
    return benchmark


def load_submission_csv(path):
    pred_by_id = {}
    duplicate_ids = set()
    bad_rows = 0

    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = set(reader.fieldnames or [])
        if "case_id" not in fieldnames or "prediction" not in fieldnames:
            raise ValueError("CSV header must include 'case_id' and 'prediction'")
        for row in reader:
            case_id = str(row.get("case_id", "")).strip()
            pred = parse_prediction(row.get("prediction", ""))
            if not case_id:
                bad_rows += 1
                continue
            if case_id in pred_by_id:
                duplicate_ids.add(case_id)
            pred_by_id[case_id] = pred

    return pred_by_id, sorted(duplicate_ids), bad_rows


def evaluate(pred_by_id, benchmark):
    total = len(benchmark)
    correct = 0
    valid_pred_count = 0
    missing_or_invalid = 0

    by_domain = {}
    by_group = {k: [0, 0] for k in ["if", "stem", "code", "chat", "safety"]}

    for case_id, meta in benchmark.items():
        label = meta["label"]
        domain = meta["domain"]
        group = meta["group"]

        if domain not in by_domain:
            by_domain[domain] = [0, 0]
        by_domain[domain][1] += 1
        if group in by_group:
            by_group[group][1] += 1

        pred = pred_by_id.get(case_id)
        if pred is None:
            missing_or_invalid += 1
            continue

        valid_pred_count += 1
        if pred == label:
            correct += 1
            by_domain[domain][0] += 1
            if group in by_group:
                by_group[group][0] += 1

    acc = correct / total if total else 0.0
    valid_acc = correct / valid_pred_count if valid_pred_count else 0.0
    coverage = valid_pred_count / total if total else 0.0

    return {
        "correct": correct,
        "total": total,
        "acc": acc,
        "valid_acc": valid_acc,
        "valid_pred_count": valid_pred_count,
        "coverage": coverage,
        "missing_or_invalid": missing_or_invalid,
        "by_domain": by_domain,
        "by_group": by_group,
    }


def group_acc(metrics, group_name):
    c, t = metrics["by_group"][group_name]
    return (c / t) if t else 0.0


def format_score(value):
    return f"{value:.4f}"


def grouped_overall_acc(metrics):
    correct = 0
    total = 0
    for group in ["if", "stem", "code", "chat", "safety"]:
        c, t = metrics["by_group"][group]
        correct += c
        total += t
    return (correct / total) if total else 0.0


def build_table_rows(current_name, current_metrics, sample_rows):
    rows = []
    for name, metrics in sample_rows:
        rows.append(
            [
                name,
                format_score(group_acc(metrics, "if")),
                format_score(group_acc(metrics, "stem")),
                format_score(group_acc(metrics, "code")),
                format_score(group_acc(metrics, "safety")),
                format_score(group_acc(metrics, "chat")),
                format_score(grouped_overall_acc(metrics)),
            ]
        )
    current = [
        current_name,
        format_score(group_acc(current_metrics, "if")),
        format_score(group_acc(current_metrics, "stem")),
        format_score(group_acc(current_metrics, "code")),
        format_score(group_acc(current_metrics, "safety")),
        format_score(group_acc(current_metrics, "chat")),
        format_score(grouped_overall_acc(current_metrics)),
    ]
    rows.append(current)
    return rows


def print_table(rows, split_before_last=False):
    headers = ["Submission"] + GROUP_HEADER
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt_row(values):
        return " | ".join(v.ljust(widths[i]) for i, v in enumerate(values))

    sep = "-+-".join("-" * w for w in widths)
    print(fmt_row(headers))
    print(sep)
    for i, row in enumerate(rows):
        if split_before_last and i == len(rows) - 1 and i > 0:
            print(sep)
        print(fmt_row(row))


def compare_samples(sample_dir, benchmark, exclude_path=None):
    sample_dir = Path(sample_dir)
    if not sample_dir.exists():
        return []
    exclude_resolved = Path(exclude_path).resolve() if exclude_path else None
    rows = []
    for path in sorted(sample_dir.glob("*.csv")):
        if exclude_resolved and path.resolve() == exclude_resolved:
            continue
        try:
            pred_by_id, _, _ = load_submission_csv(path)
            metrics = evaluate(pred_by_id, benchmark)
            rows.append((path.name, metrics))
        except Exception:
            continue
    rows.sort(key=lambda x: x[1]["acc"], reverse=True)
    return rows


def build_parser():
    parser = argparse.ArgumentParser(
        description="Evaluate RubricBench submission CSV and compare with sample submissions."
    )
    parser.add_argument("--submission", required=True, help="Path to submission CSV")
    parser.add_argument(
        "--benchmark",
        default="data/rubricbench_data.json",
        help="Path to benchmark JSON with case_id/label/domain",
    )
    parser.add_argument(
        "--sample-dir",
        default="samples/submissions",
        help="Directory with sample submission CSV files for comparison",
    )
    parser.add_argument(
        "--no-compare",
        action="store_true",
        help="Disable sample leaderboard comparison",
    )
    return parser


def main():
    args = build_parser().parse_args()
    benchmark = load_benchmark(args.benchmark)
    pred_by_id, duplicate_ids, bad_rows = load_submission_csv(args.submission)

    unknown_case_ids = [k for k in pred_by_id if k not in benchmark]
    if unknown_case_ids:
        for k in unknown_case_ids:
            del pred_by_id[k]

    metrics = evaluate(pred_by_id, benchmark)
    sample_rows = []
    if not args.no_compare:
        sample_rows = compare_samples(args.sample_dir, benchmark, exclude_path=args.submission)
    table_rows = build_table_rows(Path(args.submission).name, metrics, sample_rows)
    print_table(table_rows, split_before_last=bool(sample_rows))

    print(
        f"\nCurrent submission: ACC={metrics['acc']:.4f} ({metrics['correct']}/{metrics['total']}), "
        f"ValidACC={metrics['valid_acc']:.4f}, Coverage={metrics['coverage']:.4f}"
    )
    print(f"MissingOrInvalid: {metrics['missing_or_invalid']}")

    if duplicate_ids:
        print(f"Duplicate case_id rows (last one used): {len(duplicate_ids)}")
    if bad_rows:
        print(f"Bad rows (missing case_id): {bad_rows}")
    if unknown_case_ids:
        print(f"Unknown case_id rows ignored: {len(unknown_case_ids)}")


if __name__ == "__main__":
    main()
