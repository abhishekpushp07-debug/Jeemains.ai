import subprocess, sys


def test_colleges_and_rank_accuracy_suites_pass():
    files = ["tests/test_phase31_pipeline.py", "tests/test_phase28_accuracy.py", "tests/test_phase29_accuracy.py", "tests/test_phase30_accuracy.py"]
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files], cwd="/app/backend", capture_output=True, text=True, timeout=900)
    print(p.stdout[-1500:])
    assert p.returncode == 0, p.stdout[-2500:]
