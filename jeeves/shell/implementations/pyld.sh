install_packages --no-default-groups --group test
# Pytest ends with 1 when some tests fail.
PYTHONPATH=/tmp/capture uv run --no-sync python -m pytest -p pytest_results tests/test_manifests.py \
    --tests=/tmp/specification/tests/manifest.jsonld >&2 || test $? -eq 1
