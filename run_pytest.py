import pytest

rc = pytest.main(["-q", "tests/test_pipeline.py"])
print("PYTEST_EXIT_CODE", rc)
