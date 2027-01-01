"""Release contract shared by the packager and the inference process."""
import numpy as np

from hashlib import sha256

MODEL_SHA256 = "17e75fe2acc0e4b2d205e343b13dfe71aa5620f3dd57939dc95554aae12f88f7"
LABELS = ("angry", "disgust", "fear", "happy", "neutral", "sad", "surprise")
INPUT_SHAPE = (1, 160, 160, 3)
SIZE = 160 * 160


def validate_artifact(path, labels):
    if tuple(labels) != LABELS or sha256(path.read_bytes()).hexdigest() != MODEL_SHA256:
        raise ValueError("Unexpected model digest or label order")


def preprocess(payload):
    gray = np.frombuffer(payload, dtype=np.uint8).astype("float32").reshape(1, 160, 160, 1)
    return np.repeat(gray / 127.5 - 1, 3, axis=3)
