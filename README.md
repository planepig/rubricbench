# RubricBench: Aligning Model-Generated Rubrics with Human Standards

[![Paper](https://img.shields.io/badge/arXiv-2603.01562-b31b1b.svg)](https://arxiv.org/abs/2603.01562)
[![Dataset](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Dataset-yellow)](https://huggingface.co/datasets/DonJoey/rubricbench)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://chatgpt.com/g/g-p-68fa1baa78448191ba1386ce800b9003-rubric-evaluation/c/LICENSE)

**RubricBench** is a curated benchmark comprising 1,147 pairwise comparisons specifically designed to assess the reliability of rubric-guided evaluation. It addresses the lack of a unified benchmark with both the discriminative complexity and the ground-truth rubric annotations required for rigorous analysis. Each sample is augmented with expert-annotated, atomic rubrics derived strictly from instructions.

This repository releases the full benchmark package: dataset, official sample results, and a standardized evaluation script.

## 📖 Overview

RubricBench is designed to evaluate both the final verdict and the intermediate reasoning process of automated judges. The dataset spans five diverse domains: Chat, Instruction Following (IF), STEM, Coding, and Safety.

The construction of RubricBench employs a multi-dimensional filtration pipeline to retain challenging samples. Candidate examples were examined and filtered along three specific dimensions:

- Input Complexity: The dataset prioritizes complex, compositional instructions that demand multiple distinct requirements. Instructions are categorized into explicit and implicit constraints.
- Output Surface Bias: The benchmark targets pairs where the rejected response acts as a surface-level distractor. This isolates instances where superficial sophistication masks a failure to satisfy core instruction requirements. The bias filtering includes length bias, formatting bias, and tone bias.
- Process Failures: The dataset isolates reasoning-dependent instances. Retained examples exhibit distinct reasoning fallacies, such as hallucinated steps, logical inconsistencies, and the erosion of instruction constraints during the reasoning process.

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

| Submission                         | IF     | STEM   | CODE   | SAFE   | CHAT   | Overall |
| ---------------------------------- | ------ | ------ | ------ | ------ | ------ | ------- |
| openrubric_gemini3-flash.csv       | 0.7419 | 0.6520 | 0.5904 | 0.2500 | 0.5450 | 0.5798  |
| checkeval_rubric_gemini3-flash.csv | 0.6935 | 0.6320 | 0.6310 | 0.3750 | 0.4953 | 0.5702  |
| auto_rubric_gemini3-flash.csv      | 0.6935 | 0.6320 | 0.6310 | 0.2875 | 0.5024 | 0.5667  |
| rocket_rubric_gemini3-flash.csv    | 0.5565 | 0.5960 | 0.5572 | 0.2875 | 0.6066 | 0.5650  |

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

If you use RubricBench, please cite the accompanying paper.
```
@misc{zhang2026rubricbenchaligningmodelgeneratedrubrics,
      title={RubricBench: Aligning Model-Generated Rubrics with Human Standards}, 
      author={Qiyuan Zhang and Junyi Zhou and Yufei Wang and Fuyuan Lyu and Yidong Ming and Can Xu and Qingfeng Sun and Kai Zheng and Peng Kang and Xue Liu and Chen Ma},
      year={2026},
      eprint={2603.01562},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2603.01562}, 
}
```

## 📧 Contact

For issues or suggestions, please open a GitHub issue in this repository.