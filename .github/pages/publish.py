"""Publish only the checked, protected main revision. Run with python3 -ISB."""
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

REPO = "johnparmentor/johnparmentor.com"
PROJECT = "johnparmentor"
DOMAIN = "johnparmentor.com"
API = "https://api.github.com/repos/" + REPO
HERE = Path(__file__).resolve().parent
FILES = set("""404.html John-Armentor-Resume.pdf _headers _redirects anchorholt.html
architecture.css home.js index.html mark.svg reader.html reader.js resume.css resume.html
sentinel.css sentinel.html sentinel.js sentinel.svg site.js stack.svg style.css""".split())
ROUTES = {"index.html": "", "404.html": "missing-page-check"}
HEADERS = "fe9749986485ccc5fa8cd9e093883b88335edb80a0b8380d33985f8918d677ad"
CONTEXT = "Pages / verified production"
BASELINE = ("7fd096caf1cf533b10b2c5553be716734a81483a",
            "cba41222dd173977e0d95aa9a1744b5c18beed460f3b49cddccf0336130f1486")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(*args, cwd=None, env=None, timeout=90):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=timeout)
    require(result.returncode == 0, f"{args[0]} {args[1]} failed ({result.returncode})")
    return result.stdout


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Unexpected API redirect")


def request(url, token, payload=None):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token,
                                 "Content-Type": "application/json", "User-Agent": "portfolio-release"},
                                 data=json.dumps(payload).encode() if payload else None)
    for attempt in range(3):
        try:
            with urllib.request.build_opener(NoRedirect).open(req, timeout=25) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"{req.host} HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise RuntimeError(f"{req.host} unavailable") from None
        time.sleep(3 * (attempt + 1))


def github(path, data=None):
    return request(API + path, os.environ["GH_TOKEN"], data)


def check_main(rev, run_id):
    metadata = github("")
    require((metadata["id"], metadata["owner"]["id"]) == (1514407248, 374422605), "Wrong repository")
    require(github("/commits/main")["sha"] == rev, "main advanced")
    rule = github("/rulesets/30663116")
    # Read-only tokens may lack the bypass list. Pin the reviewed no-bypass version.
    require(rule["enforcement"] == "active" and rule.get("bypass_actors", []) == [] and
            datetime.fromisoformat(rule["updated_at"]) == datetime.fromisoformat("2026-12-28T00:06:03.375Z"), "Review main ruleset")
    rules = {r["type"]: r.get("parameters", {}) for r in github("/rules/branches/main")
             if r["ruleset_id"] == 30663116}
    require({"deletion", "non_fast_forward", "pull_request", "required_linear_history",
             "required_status_checks"} <= rules.keys(), "Missing main protections")
    checks = rules["required_status_checks"]
    require(checks["strict_required_status_checks_policy"] and
            {"context": "Site checks", "integration_id": 15368} in checks["required_status_checks"],
            "Missing required Site checks")
    workflow = github(f"/actions/runs/{run_id}")
    require((workflow["workflow_id"], workflow["path"], workflow["head_repository"]["id"],
             workflow["head_branch"], workflow["head_sha"], workflow["event"], workflow["conclusion"]) ==
            (470908977, ".github/workflows/check.yml", 1514407248, "main", rev, "push", "success"),
            "No successful Website push for this commit")
    jobs = github(f"/actions/runs/{run_id}/jobs")["jobs"]
    require(any(j["name"] == "Site checks" and j["head_sha"] == rev and
                j["conclusion"] == "success" for j in jobs), "Site checks missing")


def stage(rev, dest):
    require(re.fullmatch("[0-9a-f]{40}", rev), "Invalid commit")
    entries = run("git", "ls-tree", "-r", rev + ":site").decode().splitlines()
    require({line.split("\t")[1] for line in entries} == FILES and len(entries) == len(FILES),
            "Review changed site inventory")
    dest.mkdir()
    for entry in entries:
        attrs, name = entry.split("\t")
        require(attrs.startswith("100644 blob "), "Unexpected file mode")
        data = run("git", "cat-file", "blob", attrs.split()[2])
        require(0 < len(data) < 8 * 1024**2, "Invalid file size")
        (dest / name).write_bytes(data)
    require(sha((dest / "_headers").read_bytes()) == HEADERS, "Review security headers")
    require((dest / "_redirects").read_bytes() == b"/case-study / 301\n/case-study.html / 301\n",
            "Review redirect rules")
    for path in dest.glob("*.js"):
        run("node", "--check", str(path))
    require({p.name for p in dest.iterdir()} == FILES, "Unexpected staged files")


def cloud():
    account = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    require(sha(account.encode()) == "e2d68dbcf4627b91f4e1bcdf15333b6b663d7a8e6b883b48f7489edae9a9cb8a",
            "Unexpected Cloudflare account")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/pages/projects/{PROJECT}"
    project = request(url, os.environ["CLOUDFLARE_API_TOKEN"])["result"]
    require(sha(project["id"].encode()) == "f49e1843403e0714271bb21b376e393a4c59b3a55f5e6b3f947aacedc0885496"
            and project["production_branch"] == "main", "Unexpected Pages project or branch")
    dep = project["canonical_deployment"]
    return dep["deployment_trigger"]["metadata"]["commit_hash"], sha(dep["id"].encode())


def verified(rev, ident):
    if (rev, ident) == BASELINE:
        return True
    statuses = github(f"/commits/{rev}/statuses?per_page=100")
    return any(s["context"] == CONTEXT and s["state"] == "success" and
               s["description"] == ident and s["creator"]["login"] == "github-actions[bot]"
               for s in statuses)


def upload(folder, rev, branch):
    # Never pass GitHub credentials to Wrangler or discover project config from the checkout.
    env = {k: os.environ[k] for k in ("HOME", "PATH", "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID")}
    env.update(CI="true", WRANGLER_SEND_METRICS="false", NO_COLOR="1")
    output = run("node", str(HERE / "node_modules/wrangler/bin/wrangler.js"), "pages", "deploy",
                 str(folder), "--project-name", PROJECT, "--branch", branch, "--commit-hash", rev,
                 "--commit-message", "Portfolio release", "--commit-dirty=false",
                 cwd=folder.parent, env=env, timeout=180)
    match = re.search(rb"https://([a-z0-9]+[.]johnparmentor[.]pages[.]dev)\b", output)
    require(match, "Missing immutable Pages URL")
    return match[1].decode()


def probe(folder, host):
    require(host == DOMAIN or re.fullmatch(r"[a-z0-9]+\.johnparmentor\.pages\.dev", host),
            "Unexpected verification host")
    base = "https://" + host + "/"
    curl = ("curl", "-q", "-sS", "--max-time", "15")
    for route in ("case-study", "case-study.html"):
        result = run(*curl, "-o", os.devnull, "-w", "%{http_code} %{redirect_url}", base + route)
        require(result == ("301 " + base).encode(), "Retired route redirect mismatch")
    expected = (folder / "_headers").read_text().lower().splitlines()[1:]
    headers = folder.parent / "response-headers"
    for name in sorted(FILES - {"_headers", "_redirects"}):
        path = ROUTES.get(name, name.removesuffix(".html"))
        result = run(*curl, "-D", str(headers), "-w", "%{http_code}", base + path)
        status = b"404" if name == "404.html" else b"200"
        require(result[-3:] == status and result[:-3] == (folder / name).read_bytes(),
                "Response mismatch for " + name)
        actual = headers.read_text().lower().splitlines()
        require(all(line.strip() in actual for line in expected), "Security headers missing on " + name)
    if host == DOMAIN:
        for origin in ("http://" + DOMAIN, "https://www." + DOMAIN, "http://www." + DOMAIN):
            end = run(*curl, "-fL", "--max-redirs", "3", "--proto-redir", "=https", "-o", os.devnull,
                      "-w", "%{url_effective}", origin + "/resume?check=1")
            require(end == (base + "resume?check=1").encode(), "Canonical redirect mismatch")


def verify(folder, host):
    for delay in (0, 5, 15, 30):
        time.sleep(delay)
        try:
            probe(folder, host)
            print("Production verified" if host == DOMAIN else "Preview verified", flush=True)
            return
        except ValueError as exc:
            if delay == 30:
                raise
            print(f"{exc}. Retrying verification.", flush=True)


def publish(rev, run_id, restore, work):
    check_main(rev, run_id)
    previous = cloud()
    old, ident = previous
    require(re.fullmatch("[0-9a-f]{40}", old), "Unknown production revision")
    run("git", "merge-base", "--is-ancestor", old, rev)
    if old != rev:
        require(verified(old, ident), "Previous deployment lacks a matching verification receipt")
    folder = work / "site"
    if restore:
        require(re.fullmatch("[0-9a-f]{40}", restore), "Expected full restore SHA")
        run("git", "merge-base", "--is-ancestor", restore, rev)
        require(restore == BASELINE[0] or any(
            s["context"] == CONTEXT and s["state"] == "success" and
            s["creator"]["login"] == "github-actions[bot]"
            for s in github(f"/commits/{restore}/statuses?per_page=100")), "Revision has no verified release")
        stage(restore, folder)
        verify(folder, upload(folder, restore, "restore-preview"))
        require(cloud() == previous, "Production changed during rehearsal")
        return

    stage(rev, folder)
    if old != rev:
        verify(folder, upload(folder, rev, "validated-preview"))
        check_main(rev, run_id)
        require(cloud() == previous, "Production changed since preview")
        print("Promoting verified preview content", flush=True)
        upload(folder, rev, "main")
    current = cloud()
    require(current[0] == rev, "Awaiting production promotion")
    verify(folder, DOMAIN)
    require(cloud() == current, "Production changed during verification")
    github(f"/statuses/{rev}", {"state": "success", "context": CONTEXT, "description": current[1]})


def main():
    rev = run("git", "rev-parse", "HEAD").decode().strip()
    run("git", "fsck", "--full")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if sys.argv[1:] == ["check"]:
            stage(rev, work / "site")
            return
        require(sys.argv[1:] == ["publish"] and os.environ["GITHUB_REF"] == "refs/heads/main"
                and os.environ["GITHUB_SHA"] == rev, "Expected main checkout")
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
        if os.environ["GITHUB_EVENT_NAME"] == "workflow_run":
            run_id = event["workflow_run"]["id"]
            restore = ""
        else:
            require(os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch", "Unexpected trigger")
            restore = event["inputs"]["restore"]
            require(restore, "Manual runs are preview-only")
            runs = github(f"/actions/workflows/470908977/runs?head_sha={rev}&branch=main&event=push")
            run_id = runs["workflow_runs"][0]["id"]
        publish(rev, run_id, restore, work)


if __name__ == "__main__":
    main()
