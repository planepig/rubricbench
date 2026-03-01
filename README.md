# RubricBench: Aligning Model-Generated Rubrics with Human Standards


[![Dataset](https://img.shields.io/badge/🤗%20Hugging%20Face-Dataset-yellow)](https://huggingface.co/datasets/DonJoey/rubricbench)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**RubricBench** is a preference evaluation benchmark for rubric-based judging.
This repository releases the full benchmark package: dataset, official sample results, and a standardized evaluation script.

## 📖 Overview

RubricBench is designed for evaluating pairwise preference judgments with explicit rubric guidance.
Each case contains an instruction, two candidate responses (`response_a`, `response_b`), a gold preference label, and rubric text.

This release includes:

- **1147 benchmark cases** in `data/rubricbench_data.json`
- **4 official sample systems** (JSON rubric outputs + CSV submissions)
- **1 unified evaluator** with total and grouped-domain ACC reporting

## 🚀 Quick Start

### 1) Prepare your submission CSV

Use the fixed format:

```csv
case_id,prediction
rubric_eval_1,A
rubric_eval_2,B
```

`prediction` supports:

- `A` / `B` (recommended)
- `[[A]]` / `[[B]]`
- `0` / `1` (`0` = A preferred, `1` = B preferred)

Notes:

- Header is required: `case_id,prediction`
- Duplicate `case_id`: the last row is used
- Missing/invalid prediction is counted as wrong

### 2) Run evaluation

```bash
python3 eval_submission.py --submission path/to/your_submission.csv
```

Example:

```bash
python3 eval_submission.py --submission example_submission.csv
```

## 📊 Benchmark Statistics

- **1147 cases** in total
- **Fields** per case: `case_id`, `instruction`, `response_a`, `response_b`, `label`, `domain`, `rubrics`, `source`
- **Domain groups** used for reporting:
  - `IF`: `precise if`, `ifeval`
  - `STEM`: `stem`, `math`, `mmlu-pro`, `gpqa`
  - `CODE`: `mbpp`, `code`
  - `SAFE`: `safety`, `harmlessness`
  - `CHAT`: `general`, `focus`, `human-preference`, `factuality`, `helpful`


## 📝 Evaluation Metrics

`eval_submission.py` reports:

- **Overall ACC**
- **Grouped ACC**: IF / STEM / CODE / SAFE / CHAT

By default, the script evaluates against:

- benchmark: `data/rubricbench_data.json`
- sample baselines for comparison: `samples/submissions/*.csv`

## 🧪 Official Sample Results

Current official baselines:

| Submission | IF | STEM | CODE | SAFE | CHAT | Overall |
|---|---:|---:|---:|---:|---:|---:|
| openrubric_gemini3-flash.csv | 0.7419 | 0.6520 | 0.5904 | 0.2500 | 0.5450 | 0.5798 |
| checkeval_rubric_gemini3-flash.csv | 0.6935 | 0.6320 | 0.6310 | 0.3750 | 0.4953 | 0.5702 |
| auto_rubric_gemini3-flash.csv | 0.6935 | 0.6320 | 0.6310 | 0.2875 | 0.5024 | 0.5667 |
| rocket_rubric_gemini3-flash.csv | 0.5565 | 0.5960 | 0.5572 | 0.2875 | 0.6066 | 0.5650 |

## 🛠️ Project Structure

```text
rubricbench/
├── data/
│   └── rubricbench_data.json
├── eval_submission.py
├── example_submission.csv
├── samples/
│   ├── rubric_results/
│   │   ├── openrubric_gemini3-flash.json
│   │   ├── checkeval_rubric_gemini3-flash.json
│   │   ├── auto_rubric_gemini3-flash.json
│   │   └── rocket_rubric_gemini3-flash.json
│   └── submissions/
│       ├── openrubric_gemini3-flash.csv
│       ├── checkeval_rubric_gemini3-flash.csv
│       ├── auto_rubric_gemini3-flash.csv
│       └── rocket_rubric_gemini3-flash.csv
└── README.md
```

## 📚 Citation

If you use RubricBench, please cite the accompanying paper:



## 📧 Contact

For issues or suggestions, please open a GitHub issue in this repository.
