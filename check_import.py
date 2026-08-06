import importlib

try:
    m = importlib.import_module("facekit")
    print("OK", getattr(m, "__file__", "pkg"))
except Exception as e:
    print("ERROR", type(e).__name__, e)
