"""Install repository-local privacy checks and a neutral commit identity."""
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for key, value in (("core.hooksPath", ".githooks"),
                   ("user.name", "Project Maintainer"),
                   ("user.email", "noreply@example.com")):
    subprocess.check_call(["git", "config", "--local", key, value], cwd=ROOT)
print("Local privacy checks installed; commits use a neutral name and a reserved example address.")
