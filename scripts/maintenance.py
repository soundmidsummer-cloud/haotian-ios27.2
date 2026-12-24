"""Read-only source validation and isolated upstream trials. Python 3.11+."""
import argparse
import configparser
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
DOC = ROOT / "docs/migration"
M = ROOT / "manifests"
CONFIG = configparser.ConfigParser()
CONFIG.read("upstream.lock", encoding="utf8")


def load(name):
    return json.loads((M / name).read_text("utf8"))


UP = load("upstream.lock")
QUEUE = load("queue.json")
K90 = load("k90.lock")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args, root=ROOT, env=None):
    return subprocess.check_output(["git", "-C", str(root), *args], env=env,
                                   text=True, encoding="utf8", errors="replace").strip()


def audit():
    found = sorted(str(p.as_posix()) for glob in ("patches/kernel-*.patch",
                   "patches/opencore-*.patch", "uefi/patches/*.patch") for p in Path().glob(glob))
    require(found == [q["path"] for q in QUEUE] and len(found) == UP["patch_count"], "queue drift")
    extra = load("auxiliary.json")
    paths = found + [q["path"] for q in extra]
    files = sorted(p.as_posix() for folder in ("boot", "uefi", "patches", "tools")
                   for p in Path(folder).rglob("*.patch"))
    require(sorted(paths) == files, "unclassified patch")
    for q in extra:
        path = Path(q["path"])
        require(not path.is_symlink() and sha(path) == q["sha256"] and q["abi"]
                and re.fullmatch("[a-f0-9]{40}", q["source"]), "auxiliary drift: " + str(path))
    for q in QUEUE:
        path = Path(q["path"])
        group = "uefi" if path.parts[0] == "uefi" else ("kernel" if path.name.startswith("kernel-") else "bootloader")
        require(group == q["component"] and not path.is_symlink() and sha(path) == q["sha256"],
                "patch mismatch: " + str(path))
        require(q["abi"] and re.fullmatch("[a-f0-9]{40}", q["source"]), "missing provenance")
        if group == "kernel":
            require(q["xnu"] == "12377.121.6", "unreviewed kernel ABI")
    require(UP["sha"] == CONFIG["kernel"]["sha"] == CONFIG["xnuloader"]["sha"]
            and UP["url"] == CONFIG["kernel"]["repo"] and UP["branch"] == CONFIG["kernel"]["ref"],
            "upstream locks disagree")
    for name, digest in load("migration.lock")["protected"].items():
        require(sha(Path(name)) == digest, "board change requires review: " + name)
    for p in [*ROOT.glob("*.toml"), *ROOT.glob("profiles/**/*.toml")]:
        tomllib.loads(p.read_text("utf8"))
    subprocess.run([sys.executable, "scripts/build_manifest.py", "--numbering"], check=True)


def firmware(args):
    entries = [line.split() for line in Path("proprietary-files.txt").read_text().splitlines()
               if line and not line.startswith("#")]
    names = set()
    selected = 0
    for group, name, length, digest in entries:
        require(name not in names and re.fullmatch(r"[\w.-]+", name) and name not in (".", ".."), name)
        names.add(name)
        require((length == digest == "-") or (length.isdigit() and int(length) > 0
                and re.fullmatch("[0-9a-f]{64}", digest)), "invalid manifest row")
        if args.group and args.group != group:
            continue
        selected += 1
        if args.directory:
            p = args.directory / name
            require(not p.is_symlink() and p.is_file() and p.stat().st_size, "missing input " + name)
            require(length == "-" or (int(length) == p.stat().st_size and sha(p) == digest),
                    "input mismatch " + name)
            print(name, sha(p), "local only" if digest == "-" else "matched")
    require(selected, "unknown firmware group")
    print(selected, "local inputs checked" if args.directory else "manifest entries only")


def replay(repo, commit, entries):
    with tempfile.TemporaryDirectory() as temp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp).resolve() / "trial"))
        git("read-tree", commit, root=repo, env=env)
        for item in entries:
            result = subprocess.run(["git", "-C", repo, "apply", "--cached", "--whitespace=nowarn",
                                     str(ROOT / item["path"])], env=env, capture_output=True, text=True)
            if result.returncode:
                return False, item["path"] + "\n" + result.stderr
        return True, git("write-tree", root=repo, env=env)


def patch_audit():
    for group in ("kernel", "bootloader", "uefi"):
        repo = ROOT / "upstream" / group
        pin = CONFIG[group]["sha"]
        require(git("rev-parse", "HEAD", root=repo) == pin, group + " wrong HEAD")
        ok, detail = replay(repo, pin, [q for q in QUEUE if q["component"] == group])
        require(ok, detail)
        print(group, pin, "=>", detail)


def current(source):
    response = git("ls-remote", "--exit-code", source["url"], "refs/heads/" + source["branch"])
    return response.split()[0]


def report(name, body):
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    (DOC / name).write_text("# " + name.removesuffix(".md") + "\n\n" + stamp + "\n\n" + body + "\n",
                            encoding="utf8", newline="\n")
    print(body[:1800])


def compare(source, new, repo):
    run = lambda *args: git(*args, root=repo)
    run("init", "--bare", "-q")
    old = source["sha"]
    run("fetch", "--quiet", "--no-tags", source["url"], old, new)
    require(run("merge-base", old, new) == old, "non-fast-forward reference: review separately")
    span = old + ".." + new
    return (source["url"] + "\n\n" + span + "\n\n" + run("rev-list", "--count", span)
            + " commits\n\n~~~text\n" + run("log", "--format=%H %s", span)
            + "\n" + run("diff", "--name-status", span) + "\n~~~\n")


def stage_candidate(repo, new, todo, destination, expected):
    # Reapply to a fresh checkout and compare Git tree IDs before running tests.
    dest = destination.resolve()
    require(not dest.is_relative_to(ROOT) and not dest.exists(), "use a new directory outside the device repo")
    dest.mkdir(exist_ok=False)
    git("init", "-q", root=dest)
    git("config", "core.autocrlf", "false", root=dest)
    git("fetch", "--quiet", "--no-tags", repo, new, root=dest)
    git("checkout", "-q", "--detach", new, root=dest)
    for q in todo:
        git("apply", "--index", "--whitespace=nowarn", str(ROOT / q["path"]), root=dest)
    require(git("write-tree", root=dest) == expected, "checkout differs from replay tree")
    print("Candidate with local patches staged:", dest)


def sync(args):
    if args.stage:
        require(args.task in ("upstream-sync", "patch-rebase") and args.commit,
                "--stage needs a reviewed --commit for replay")
    if args.task == "k90-diff":
        parts = []
        for ref in K90["sources"]:
            new = current(ref)
            with tempfile.TemporaryDirectory() as repo:
                parts.append(compare(ref, new, repo) if new != ref["sha"] else ref["url"] + " unchanged " + new)
        report("k90-sync-report.md", "\n\n".join(parts) + "\n\nReference only. See k90-adoption-plan.md.")
        return
    new = args.commit or current(UP)
    require(re.fullmatch("[0-9a-f]{40}", new), "require full SHA")
    if args.task == "upstream-check":
        print("pinned", UP["sha"], "observed", UP["observed"], "remote", new)
        return
    with tempfile.TemporaryDirectory() as repo:
        text = compare(UP, new, repo)
        ok = True
        if args.task in ("upstream-sync", "patch-rebase"):
            todo = [q for q in QUEUE if q["component"] == "kernel"]
            # Do not apply a backport twice when its original commit is reachable.
            for commit in UP["backports"]:
                if subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", commit, new],
                                  capture_output=True).returncode == 0:
                    todo = [q for q in todo if q["source"] != commit]
                    text += "\nAlready present " + commit + "\n"
            ok, result = replay(repo, new, todo)
            text += "\n" + ("Candidate tree " if ok else "Conflict at ") + result
            if ok and args.stage:
                stage_candidate(repo, new, todo, args.stage, result)
                text += "\nIsolated checkout verified against the index tree."
            text += "\n\nTrial only. The device checkout and production lock were left intact."
        report("upstream-sync-report.md", text)
        require(ok, "resolve in a separate worktree before promotion")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices="migration-check patch-audit firmware-check verify-build upstream-check upstream-diff upstream-sync patch-rebase k90-diff".split())
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--group")
    parser.add_argument("--commit")
    parser.add_argument("--stage", type=Path, help="export a reviewed trial outside this repo")
    args = parser.parse_args()
    audit()
    if args.task == "firmware-check":
        firmware(args)
    elif args.task == "patch-audit":
        patch_audit()
    elif args.task == "verify-build":
        for script in ("scripts/test_haotian_sensors.py", "scripts/test-desktop.py",
                       "scripts/ci-test-artifact.py", "tools/phase8/test_audit.py", "tests/test_port.py"):
            subprocess.run([sys.executable, script], check=True)
        subprocess.run([sys.executable, 'scripts/uefi-observe.py', '--selftest'], check=True)
        if args.directory:
            subprocess.run(["bash", "scripts/verify-build-gates.sh", "--built", str(args.directory)], check=True)
    elif args.task == "migration-check":
        subprocess.run([sys.executable, "scripts/public_check.py"], check=True)
    else:
        sync(args)


if __name__ == "__main__":
    main()
