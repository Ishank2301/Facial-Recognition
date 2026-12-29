"""Build the seven-class comparison from published evaluation reports only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABELS = "angry disgust fear happy neutral sad surprise".split()
results = []
for model in ["scratch", "transfer_finetuned"]:
    path = ROOT / "outputs" / "metrics" / f"{model}_test_metrics.json"
    report = json.loads(path.read_text(encoding="utf8"))
    classes = {label: report["per_class"][label] for label in LABELS}
    assert sum(row["support"] for row in classes.values()) == report["n_test_images"]
    results.append({"accuracy": report["accuracy"], "classes": classes})
for label in LABELS:
    assert results[0]["classes"][label]["support"] == results[1]["classes"][label]["support"]
(ROOT / "demo" / "metrics.json").write_text(
    json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf8"
)
