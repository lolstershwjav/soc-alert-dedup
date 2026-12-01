# SOC Alert Deduplication

Offline analyst triage using character n-gram TF-IDF and cosine similarity. Groups repeated endpoint alerts without deleting originals. Groups require identical host and severity and every pair must meet the similarity threshold. Greedy grouping is deterministic by alert ID; it is not globally optimal clustering.

## Run (Python 3.11+)

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python detector.py data/alerts.json --output findings.json
```

Input is a JSON array of objects with unique string `id`, `host`, `message`, and `severity`. Output retains every alert ID, representative ID, and minimum within-group similarity. The supplied synthetic fixture contains 27 alerts across three hosts and three event families; the default threshold produces nine groups (66.7% fewer review groups). This is a controlled demonstration, not a real SOC performance estimate.

## Limitations

Lexical similarity is not semantic equivalence. Repeated messages may represent separate incidents. Do not automatically close alerts based on these groups. Fit is batch-local, so scores change with the input corpus. Pairwise similarity requires quadratic memory; use bounded batches for larger workloads. No production logs or credentials are included. Evaluate false merges and missed duplicates on analyst-labeled data before deployment.
