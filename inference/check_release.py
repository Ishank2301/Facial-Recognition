"""Run python inference/check_release.py PATH_TO_PREPARED_RELEASE with httpx installed."""
from pathlib import Path
import sys
from unittest.mock import patch
import tempfile

import numpy as np
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
try:
    import ai_edge_litert.interpreter
except ImportError:  # Windows reference runtime for the same flatbuffer
    import tensorflow as tf
    sys.modules["ai_edge_litert.interpreter"] = tf.lite

import main
import contract

api = TestClient(main.app)
payload = bytes(contract.SIZE)
headers = {"content-type": "application/octet-stream", "authorization": "Bearer unit-test"}
assert api.get("/api/health").status_code == 200
with patch.object(main, "lock") as lock:
    assert api.post("/api/predict", content=payload).status_code == 401
    with patch.object(main, "query", return_value=[{"digest": main.sha256(b"unit-test").hexdigest()}]):
        def post(body, extra=None):
            return api.post("/api/predict", content=body, headers={**headers, **(extra or {})})

        assert post(payload, {"sec-fetch-site": "cross-site"}).status_code == 401
        for bad in [payload[:-1], payload + b"x"]:
            assert post(bad).status_code == 422
            assert post(bad, {"content-length": str(contract.SIZE)}).status_code == 422
    lock.__enter__.assert_not_called()

with patch.object(main.model, "invoke", side_effect=RuntimeError("private")):
    assert api.get("/api/health").status_code == 503
with patch.object(main.model, "get_tensor", return_value=np.full((1, len(contract.LABELS)), np.nan)):
    assert api.get("/api/health").status_code == 503
np.testing.assert_equal(main.model.get_tensor(main.source["index"]), 0)
assert api.get("/api/health").status_code == 200

model = main.ROOT / "classifier.tflite"
with tempfile.TemporaryDirectory() as tmp:
    damaged = Path(tmp) / "damaged"
    data = bytearray(model.read_bytes())
    data[-1] ^= 1
    damaged.write_bytes(data)
    with np.testing.assert_raises(ValueError):
        contract.validate_artifact(damaged, contract.LABELS)
    with np.testing.assert_raises(ValueError):
        contract.validate_artifact(model, contract.LABELS[::-1])

pixels = np.arange(25600, dtype=np.uint8).reshape(160, 160)
reference = np.stack([pixels.astype(np.float32)] * 3, axis=-1)[None] / 127.5 - 1
actual = main.preprocess(pixels.tobytes())
assert actual.shape == (1, 160, 160, 3)
np.testing.assert_array_equal(actual, reference)
assert tuple(main.infer(actual)) == contract.LABELS
