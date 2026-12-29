"""Checks tracked files for accidental personal data and common secret formats."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ALLOW = ROOT / ".privacy-assets.json"
approved = json.loads(ALLOW.read_text(encoding="utf-8")) if ALLOW.exists() else {}
errors = []
files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
for name in filter(None, files):
    path = ROOT / name
    if not path.is_file():
        continue
    basename = path.name.lower()
    private_name = basename.startswith(".env") or re.search(r"(?:credentials|client_secret|oauth_token|cookies).*\.json$|(?:owner|tokens?)\.json$|\.(?:pem|p12|pfx|session)$", basename)
    if private_name and not any(word in basename for word in ("example", "sample", "template")):
        errors.append((name, 0, "private local configuration must not be tracked"))
    raw = subprocess.check_output(["git", "show", ":" + name], cwd=ROOT) if __import__("os").getenv("PRIVACY_STAGED") == "1" else path.read_bytes()
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if approved.get(name) != sha:
            errors.append((name, 0, "new or changed binary asset needs privacy review"))
        continue
    for number, line in enumerate(content.splitlines(), 1):
        if re.search(r"[A-Za-z]:[\\/]+Users[\\/]+(?!User\b|Public\b|Default\b|<|\{|\$)[^\\/\s\"']+", line):
            errors.append((name, number, "personal user directory"))
        emails = re.findall(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", line, re.I)
        if any(not re.search(r"noreply|example\.(com|org)|localhost", email, re.I) for email in emails):
            errors.append((name, number, "personal email"))
        if re.search(r"(?:https?://)?(?:www\.)?(?:twitch\.tv|twitter\.com|x\.com|youtube\.com/@|instagram\.com|tiktok\.com)/[^\s'\"<>]+", line, re.I) and not re.search(r"example|your_|oauth2|\{", line, re.I):
            errors.append((name, number, "hardcoded social account"))
        secret = re.search(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{30,}|sk-(?:proj-|ant-)?[A-Za-z0-9_-]{25,}|\d{7,12}:[A-Za-z0-9_-]{30,})\b|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", line)
        if secret and not re.search(r"example|exemple|your|votre|change|xxx|dummy|fake|123456789|abcdef", line, re.I):
            errors.append((name, number, "possible secret; value hidden"))
# Check both identities: GitHub's API can otherwise default to a profile name.
safe_names = {"Project Maintainer", "github-actions[bot]", "dependabot[bot]", "GitHub"}
identities = subprocess.check_output(
    ["git", "log", "--all", "--format=%an%x00%ae%x00%cn%x00%ce"], cwd=ROOT
).decode().splitlines()
for identity in identities:
    author, author_email, committer, committer_email = identity.split("\0")
    # Web merges use the contributor's public GitHub profile as author.
    # Keep that existing public attribution without allowing arbitrary local names.
    github_generated = (committer == "GitHub" and committer_email == "noreply@github.com"
                        and author_email.lower().endswith("@users.noreply.github.com"))
    if (author not in safe_names and not github_generated) or committer not in safe_names:
        errors.append((".git", 0, "use a neutral commit name; run tools/setup_privacy.py"))
    if any("noreply" not in email.lower() for email in (author_email, committer_email)):
        errors.append((".git", 0, "author and committer must use noreply email addresses"))
if __import__("os").getenv("PRIVACY_STAGED") == "1":
    for role in ("AUTHOR", "COMMITTER"):
        identity = subprocess.check_output(["git", "var", "GIT_" + role + "_IDENT"], cwd=ROOT).decode()
        match = re.match(r"(.*?) <([^>]+)>", identity)
        if not match or match[1] not in safe_names or "noreply" not in match[2].lower():
            errors.append((".git", 0, "prospective commit identity is not private; run tools/setup_privacy.py"))
if errors:
    for name, line, label in errors:
        print(f"{name}:{line}: {label}")
    sys.exit(1)
print("Privacy checks passed")
