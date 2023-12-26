import subprocess, sys
def test_help():
    r = subprocess.run([sys.executable, "-m", "escapegen.cli", "--help"],
        capture_output=True, text=True,
        env={**__import__("os").environ, "PYTHONPATH": "escape_pkg"})
    assert r.returncode == 0
