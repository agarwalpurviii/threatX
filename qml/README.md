# Member 1 guide

Run from the project root with the project environment active.

## URLs

Download [PhiUSIIL by A. Prasad and S. Chandra](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset)
from UCI once. Keep the ZIP in the ignored data directory. No URL in it is visited.

```sh
source .venv/bin/activate
curl -fsSL https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip -o qml/datasets/uci.zip
python -m qml.train url
python -c 'from backend.main import analyze_input; print(analyze_input("url", "https://www.example.com/")["qml_result"])'
```

The training script samples 150 examples per class from distinct hostnames
(ignoring www.). UCI label 0 means phishing and 1 means legitimate.
We measure length, hostname dots, digits and HTTPS use. These are clues only.
The sample can reflect dataset-specific patterns, including HTTPS frequency.

## Login activity

For a local demonstration with fictional data, run

```sh
python -m qml.train demo
THREATX_DEMO_AUTH=1 python -m streamlit run frontend/app.py
```

Upload sample_data/login_logs.csv. The demo generates 40 batches per class
with different failure probabilities, account counts and time gaps. Its scores
only test separation of these invented patterns. Keep demo mode off for real data.

For real training, provide qml/datasets/auth.csv with this header

```csv
window_id,timestamp,account,source_ip,outcome,label
```

Use independent, non-overlapping batches with at least two events spanning
at most five minutes. Give each batch a unique window_id and repeat its
verified label on each row. Use normal, brute_force or suspected_credential_stuffing.
Use ISO timestamps with offsets, a valid IP and success or failure.
Start with a small curated dataset with at least five batches per class.
Run `python -m qml.train auth_csv`. Keep sensitive records local.
For prediction upload just the four backend columns for one batch.
The model measures attempts, failure fraction, distinct accounts and average
seconds between events. It cannot establish the origin of credentials.

## How the comparison works

All three models share a stratified 80/20 split with seed 42. Each pipeline learns
min/max scaling from training data only. The SVM uses an RBF kernel.
The QSVM uses four simulated qubits, one ZZ feature map repetition and
statevector fidelity. Kernel matrix size grows quadratically with sample count.

The hybrid SVM averages the RBF and quantum fidelity matrices with fixed
50/50 weights before fitting one classifier. It uses the training variance
for RBF scaling even when predicting one example. The weights were chosen
for simplicity and were never tuned on test data.

The comparison run used 240 training and 60 test examples. Precision, recall
and F1 below refer to phishing. Times cover the entire test batch.

| Model | Accuracy | Precision | Recall | F1 | Fit | Predict |
| --- | --- | --- | --- | --- | --- | --- |
| SVM | 83.3% | 100% | 66.7% | 0.80 | 1 ms | <1 ms |
| QSVM | 95.0% | 100% | 90.0% | 0.95 | 109 ms | 52 ms |
| Hybrid | 90.0% | 100% | 80.0% | 0.89 | 109 ms | 53 ms |

Phishing links detected out of 30 (each # represents one link)

```text
SVM   ####################         20
QSVM  ###########################  27
Hybrid ########################     24
```

All three classified all 30 legitimate test examples correctly. One split is
insufficient to establish a general advantage. Training prints per-class
metrics and confusion matrices. Only load locally produced joblib files.

## Run and check

```sh
python -m pytest -q qml
THREATX_MODEL=hybrid python -m streamlit run frontend/app.py
```

Use THREATX_MODEL=qsvm for the QSVM or omit THREATX_MODEL for the classical SVM. Use the backend command above
to see the prediction directly. The dashboard's final risk depends on the
separate LLM and verification stages. Documents have no QML classifier.

## External login data check

Use [Wiefling et al., RBA v1.0.0](https://zenodo.org/records/6782156)
for offline research only. The local ignored qml/datasets/rba.csv contains
the first 40,000 rows restricted to Login Timestamp, User ID, IP Address
and Login Successful. To reproduce from the full archive, place the extracted
rba-dataset.csv at that path. The reader selects those same rows and columns.

Run `python -m qml.train demo` followed by `python -m qml.check_rba`.
The check groups by source IP and fixed five-minute intervals, excluding
singletons. This grouping differs from the app, which accepts one batch per file.
The prefix is not a random sample. Source IPs are synthesized, so groups may
not represent real sessions. The 5,497 eligible groups were scored using
the fictional demo models. Neither the attack IP flag nor the account takeover
flag establishes the attack method. Do not treat predictions as labels or
report accuracy for this check.

## Optional network-flow benchmark

Save the [Kaggle ZIP by Dhrubang Talukdar](https://www.kaggle.com/datasets/dhrubangtalukdar/cybersecurity-threat-detection-dataset)
as qml/datasets/talukdar.zip and run `python -m qml.check_network`.
The script uses source and destination ports and sent and received byte counts.
It samples 108 benign flows and keeps all 108 brute-force and 28 credential-stuffing
flows. This changes the class proportions. On the 49 held-out flows all three
models classified 42 correctly and mistook all five credential-stuffing flows
for brute force. Account IDs and login outcomes are absent. The script never
saves these models or replaces the authentication classifiers.
