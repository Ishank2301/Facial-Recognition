import py_compile
import os

errors = []
for root, dirs, files in os.walk("."):
    for f in files:
        if f.endswith(".py"):
            path = os.path.join(root, f)
            try:
                py_compile.compile(path, doraise=True)
            except Exception as e:
                errors.append((path, e))

if errors:
    print("SYNTAX ERRORS:")
    for p, e in errors:
        print(p, "->", e)
    raise SystemExit(1)
else:
    print("All .py files compile OK")
