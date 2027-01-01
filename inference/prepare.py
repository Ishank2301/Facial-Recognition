"""Create a minimal server directory and a separate owner key outside this checkout."""
import hashlib
from contract import LABELS, validate_artifact
import json
from pathlib import Path
import secrets
import shutil
import sqlite3
import sys

src = Path(__file__).resolve().parent
checkout = src.parent
artifacts = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
key = out.with_suffix(".key")
if out.is_relative_to(checkout) or key.exists():
    raise ValueError("Use a new destination outside the checkout.")
out.mkdir(parents=True, exist_ok=False)
for name in ["main.py", "contract.py", "index.html", "vercel.json", "requirements.txt", ".python-version"]:
    shutil.copyfile(src / name, out / name)
token = secrets.token_urlsafe(36)
db = sqlite3.connect(out / "report.sqlite")
db.execute("CREATE TABLE owner(digest TEXT NOT NULL)")
db.execute("INSERT INTO owner VALUES (?)", (hashlib.sha256(token.encode()).hexdigest(),))
db.execute("CREATE TABLE classes(idx INTEGER PRIMARY KEY, label TEXT UNIQUE NOT NULL)")
model = artifacts / "saved_models" / "transfer_finetuned_tflite_dynamic_range_int8.tflite"
report = checkout / "outputs" / "metrics" / "transfer_finetuned_optimization_results.json"
data = json.loads(report.read_text())
if model.stat().st_size != data["results"]["tflite_dynamic_range_int8"]["size_bytes"]:
    raise ValueError("Model and benchmark sizes differ")
shutil.copyfile(model, out / "classifier.tflite")
labels = LABELS
validate_artifact(out / "classifier.tflite", labels)
db.execute("CREATE TABLE metrics(id TEXT PRIMARY KEY, accuracy REAL, samples INTEGER, bytes INTEGER)")
for name, result in data["results"].items():
    db.execute("INSERT INTO metrics VALUES (?, ?, ?, ?)",
               (name, result["accuracy"], data["n_accuracy_samples"], result["size_bytes"]))
db.executemany("INSERT INTO classes VALUES (?, ?)", enumerate(labels))
db.commit()
db.close()
with key.open("x", encoding="ascii") as f:
    f.write(token)
