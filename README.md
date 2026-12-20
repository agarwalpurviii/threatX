# THREATX

**A Hybrid Quantum Machine Learning and Self-Verifying LLM Framework for Explainable Cyber Threat Detection**

THREATX is a five-member college research project. It will study phishing URLs and documents, brute-force login behavior, and suspected credential stuffing. The starter app accepts URLs, PDF and TXT documents, and authentication CSVs. It validates and parses inputs locally and displays an unavailable analysis state with uncertain risk.

## What the project studies

| Research target | What it means | Intended input |
| --- | --- | --- |
| Phishing URL | A link designed to trick someone into trusting a site or sharing information. | A single URL |
| Phishing document | A document that tries to persuade the reader to follow a link or take a risky action. | PDF or TXT |
| Brute-force login behavior | Repeated login attempts that may indicate password guessing against an account. | Authentication CSV |
| Suspected credential stuffing | Login activity consistent with attempts to reuse previously exposed credentials. Login records alone cannot prove where the credentials came from. | Authentication CSV |

QML stands for quantum machine learning. The planned experiment compares a classical support vector machine (SVM), a quantum-kernel version of that classifier (QSVM), and a hybrid approach. Gemini is the planned large language model (LLM) for contextual assessment. Verification is the step that checks whether the input supports the reported evidence and conclusion.

## Architecture

```text
URL, PDF, TXT or authentication CSV
  → Streamlit input forms
  → Backend validation and parsing
  → QML prediction and Gemini assessment
  → Evidence verification and explanation
  → Threat report in the Streamlit dashboard
```

Modules communicate through direct Python calls. The proposed URL classifier distinguishes legitimate URLs from phishing URLs. The proposed authentication classifier distinguishes normal activity, brute force, and suspected credential stuffing. The document path extracts text and visible URLs for future assessment.

### Follow one request through the code

1. A user enters a URL and selects **Check URL**. `frontend/app.py` calls `backend.main.analyze_input("url", url)`.
2. `backend/main.py` uses `backend/file_reader.py` to check the URL and builds a dictionary containing the trimmed URL. For document and CSV submissions, it passes the uploaded file bytes to the appropriate reader. A bad input raises `ValueError`, which the form shows as a validation message.
3. `backend/pipeline.py` passes the parsed dictionary to `qml.predict.predict()` and `llm.analysis.assess()`, then passes both results to `verification.verifier.verify()`. The starter functions return an explicit unavailable status. The pipeline assembles those results into one report.
4. `frontend/dashboard.py` displays the risk, threat type, and stage statuses. A valid submission currently produces **Uncertain** risk, **Unknown** threat type, and **Unavailable** for all three analysis stages.

The pipeline owns the report shape. The frontend reads that shape, the parsers own input validation, and each analysis module owns its own decisions. Follow this call path when debugging and start at the first step where the observed result differs from the expected one.

## Project layout and first tasks

| Member | Folder | Start here | First task |
| --- | --- | --- | --- |
| 1 · QML | `qml/` | `qml/preprocessing.py` | Define features and train/test preparation for URLs and login records, then build the classical SVM and a QSVM with a ZZ feature map and fidelity kernel. |
| 2 · Frontend | `frontend/` | `frontend/dashboard.py` | Display supported evidence and agreement when real results become available. |
| 3 · Backend | `backend/` | `backend/pipeline.py` | Connect the implemented modules and propagate their error and unavailable states. |
| 4 · LLM | `llm/` | `llm/gemini_client.py` | Implement client creation from environment configuration, then add structured assessments. Treat uploaded content as untrusted evidence. |
| 5 · Verification | `verification/` | `verification/verifier.py` | Check whether evidence supports predictions, flag contradictions, and justify risk decisions. |

`qml/datasets/` and `qml/saved_models/` are local working directories for data and trained models. `sample_data/` contains synthetic fixtures. Root files define dependencies, environment variables, Git exclusions, and contributor guidance.

### File and folder guide

| Path | Purpose |
| --- | --- |
| `README.md` | Start here for setup, the request flow, module contracts, and contributor workflow. |
| `AGENTS.md` | Short contributor rules on ownership, interfaces, secrets, and research integrity. |
| `requirements.txt` | Pins the versions of the 12 direct Python dependencies. |
| `.env.example` | Tracks the names of the future Gemini settings, with blank values. |
| `.gitignore` | Excludes local environment files, Python caches, and the contents of the data and model folders. |
| `.venv/` | The local Python environment. `bin/` contains the Python and pip launchers, `lib/` holds packages, and `pyvenv.cfg` records the base Python. Each teammate uses their own copy. |
| `backend/` | Receives raw input, validates it, and builds a report. |
| `backend/main.py` | Exposes `analyze_input()`, the entry point used by Streamlit and Python callers. |
| `backend/file_reader.py` | Checks URLs, extracts PDF and TXT text and visible links, and reads authentication CSV rows. |
| `backend/pipeline.py` | Calls the three analysis stages and assembles their results. |
| `frontend/` | Contains the Streamlit app and its display code. |
| `frontend/app.py` | Renders the input tabs and handles submissions and validation messages. |
| `frontend/dashboard.py` | Renders the report and the status of each stage. |
| `frontend/styles.css` | Sets the page spacing, content width, and heading spacing. |
| `qml/` | Holds the planned classical and quantum model code. |
| `qml/preprocessing.py` | Defines the planned dataset-cleaning, feature-building, and train/test interfaces. |
| `qml/train_svm.py` | Defines the classical SVM training interface. |
| `qml/train_qsvm.py` | Defines the quantum SVM training interface. |
| `qml/predict.py` | Returns the unavailable prediction today and defines a future model-loading function. |
| `qml/datasets/` | Local location for research datasets. |
| `qml/saved_models/` | Local location for generated model and preprocessing artifacts. |
| `qml/datasets/.gitkeep`, `qml/saved_models/.gitkeep` | Empty files that allow Git to preserve the two otherwise empty folders. |
| `llm/` | Holds Gemini configuration, prompt drafts, and assessment code. |
| `llm/gemini_client.py` | Reads local settings and defines a future client-creation function. |
| `llm/prompts.py` | Holds draft instructions for analysing phishing and login inputs as untrusted data. |
| `llm/analysis.py` | Returns the unavailable Gemini assessment through the agreed interface. |
| `verification/` | Holds evidence checking, explanations, and evaluation code. |
| `verification/verifier.py` | Returns the starter uncertain-risk result and defines where verification belongs. |
| `verification/explainability.py` | Explains the empty-evidence state. Summaries with evidence are planned. |
| `verification/evaluation.py` | Defines future metrics and model-comparison functions. |
| `sample_data/` | Contains small fictional inputs for checking the app workflow. |
| `sample_data/urls.csv` | Lists example URLs to paste individually into the URL form. |
| `sample_data/document.txt` | Provides a sample UTF-8 document with a visible link. |
| `sample_data/login_logs.csv` | Provides fictional authentication rows with the expected headers. |

The `__init__.py` files in `backend/`, `frontend/`, `qml/`, `llm/`, and `verification/` identify the folders as Python packages and describe their purpose. Python may create `__pycache__/` folders with compiled bytecode for faster imports. Git ignores them.

## Install and run

From the project root, use Python 3.12. Create the environment with `python3.12 -m venv .venv` if it is missing. Reuse an existing Python 3.12 environment.

```sh
source .venv/bin/activate
python --version
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run frontend/app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`. In VS Code, select `.venv/bin/python` if the workspace is using a different interpreter. The direct dependencies are pinned to versions resolved for Python 3.12 on Apple Silicon.

Activation selects the workspace Python for the current terminal session. `python --version` should show Python 3.12, and `python -m pip check` should report `No broken requirements found.` Run these commands from the project root so Python can find the packages beside `frontend/`. Press **Ctrl+C** in the terminal to stop Streamlit.

Gemini configuration is optional for this starter. When implementing the integration, copy `.env.example` to a root-level `.env` and set `GEMINI_API_KEY` and `GEMINI_MODEL` locally. Explicit environment variables take precedence over the file. The running starter works with no credentials and no saved models.

## Try the inputs

- Paste a URL from `sample_data/urls.csv` into the URL tab. The application parses the URL locally.
- Upload `sample_data/document.txt` or a PDF with extractable text in the Document tab. TXT is UTF-8. PDF OCR and password-protected PDFs are outside the starter's supported inputs.
- Upload `sample_data/login_logs.csv` in the Authentication CSV tab. Required headers are `timestamp`, `account`, `source_ip`, and `outcome`. The starter checks the CSV structure and required values. Detailed event validation and feature aggregation are future work.

The samples use fictional accounts, reserved domains, and documentation IP ranges. Use them to exercise the workflow. Model evaluation requires separate labelled data.

For a quick validation check, submit `example.com` without an HTTP or HTTPS scheme and confirm that the URL form shows a message. Then submit `https://www.example.com/` and check for the uncertain report. URL validation checks the structure of the input. It cannot establish whether a link is safe, and the app does not visit it.

## Module contracts

Call `backend.main.analyze_input(input_type, content)` with `url` and a string, or with `pdf`, `txt`, or `auth_csv` and file bytes. It raises `ValueError` for invalid input. The backend passes a dictionary containing `url`, `text` and `urls`, or `records` to the analysis stages, depending on the input type.

| Input type | Parsed dictionary |
| --- | --- |
| `url` | `url` is the trimmed HTTP or HTTPS URL string. |
| `pdf`, `txt` | `text` is the extracted text and `urls` is a list of distinct visible HTTP(S) URLs in source order. |
| `auth_csv` | `records` is a list of dictionaries with `timestamp`, `account`, `source_ip`, and `outcome` stored as strings. |

You can run the backend by itself from the project root, with the virtual environment active.

```sh
python -c 'from backend.main import analyze_input; report = analyze_input("url", "https://www.example.com/"); print(report["threat_type"], report["risk_level"])'
```

The expected output is `unknown uncertain`. This isolates parsing and report assembly when debugging a form.

| Result | Field | Meaning |
| --- | --- | --- |
| QML prediction | `status` | `ok`, `unknown`, `unavailable`, or `error`. |
| | `predicted_label` | Class label or `None` when no class is supported. |
| | `features` | Dictionary of features used, or an empty dictionary. |
| | `limitations` | List of messages about gaps or constraints. |
| LLM assessment | `status` | Same status values as QML. |
| | `predicted_label` | Class label or `None`. |
| | `evidence` | List of specific observations from the input. |
| | `explanation` | Explanation text or `None`. |
| | `limitations` | List of messages about gaps or constraints. |
| Verification | `status` | Same status values as QML. |
| | `risk_level` | `high`, `low`, or `uncertain`. |
| | `agreement` | `True` or `False` when predictions can be compared, otherwise `None`. |
| | `supported_evidence` | List of observations checked against the input. |
| | `explanation` | Text explaining the risk decision or why it is uncertain. |
| | `limitations` | List of messages about gaps or constraints. |
| Final report | `input_type` | `url`, `pdf`, `txt`, or `auth_csv`. |
| | `threat_type` | Supported class label or `unknown`. |
| | `risk_level` | Risk from the verification result. |
| | `qml_result` | QML prediction dictionary. |
| | `llm_result` | LLM assessment dictionary. |
| | `verification_result` | Verification dictionary. |
| | `recommendations` | List of evidence-based action messages, empty when unavailable. |
| | `is_mock` | Boolean. Set to `True` only for a fabricated example report. |

Use `ok` when a stage completes with an outcome, `unknown` when the available input cannot support an outcome, `unavailable` when a stage cannot run, and `error` when a stage fails. Suggested shared labels are `legitimate` and `phishing` for phishing assessment, and `normal`, `brute_force`, and `suspected_credential_stuffing` for authentication assessment. Missing predictions stay unset and missing evidence yields uncertain risk. The starter returns `is_mock=False` because it reports actual stage availability and contains no example prediction. Confidence scores are outside this contract.

## Implementation status

| Area | Working today | Still to build |
| --- | --- | --- |
| Frontend and backend | Three forms, four input paths, readable validation messages, and report assembly and display. | Display checked evidence and agreement as real analysis becomes available. |
| QML | Importable interfaces and an explicit unavailable result. | Feature extraction, train/test preparation, classical and quantum training, and model loading and inference. |
| Gemini | Environment configuration reader, prompt drafts, and an explicit unavailable result. | Client creation, API calls, and parsing and validating responses against the report contract. |
| Verification | Uncertain-risk fallback and a message for empty evidence. | Source evidence checks, prediction comparison, contradiction handling, and evidence-based explanations. |
| Evaluation | Function signatures for metrics and model comparisons. | Accuracy, precision, recall, and F1 on the same labelled test examples for all model variants. |

Functions marked with `NotImplementedError` are placeholders. The working Streamlit path calls the stage functions that return unavailable results, so the app can run while all five members develop their parts.

## Keep development simple

- Start in the file listed for your role. Make the smallest change that works through that module's public function and leaves the shared dictionary fields usable by other modules.
- Keep input parsing in the backend, presentation in the frontend, and analysis in its owner module. Parse each submission once and reuse that parsed data.
- Keep expensive work outside the page-load path. Train models in the QML training modules. Load a model only when inference needs it. Create the Gemini client only when an assessment needs it.
- Check one valid input, one invalid input, and any unavailable state your change touches. Start with the synthetic samples and the direct backend command above.
- When verification needs the original parsed input to check a claim, coordinate that interface change with the backend and LLM owners before wiring it in. Keep labelled experiments separate from the Streamlit workflow and compare models on the same test data.

## Git collaboration

If the team starts from this folder, one member can run `git init -b main` to initialize local history. Review `git status --short`, stage the scaffold with `git add AGENTS.md README.md requirements.txt .env.example .gitignore backend frontend llm qml sample_data verification`, and make the baseline commit. Once the team has agreed on a shared repository, teammates should clone that shared copy and set up their own `.venv`.

For a normal change:

1. Start from the team's current `main`. Create a focused branch with a descriptive name such as `git switch -c qml/preprocessing`.
2. Work in your module, run the relevant checks, and inspect `git diff` and `git status --short`.
3. Stage the specific files you intended to change with `git add <file>`. Check `git diff --staged` and make a commit that describes what changed.
4. Ask a teammate to review the change. Explain how to repeat your check, and call out any dictionary fields or shared functions that callers need to know about.

Keep local secrets, raw datasets, and generated models out of commits. Use `git check-ignore -v <path>` if you're unsure which rule applies.
