#!/usr/bin/env python3
"""Root-tag releases for the openPractice Triad.

A release IS a tag `vMAJOR.MINOR.PATCH[-PRERELEASE]` on a commit of this
assembly root. The tag names exactly one commit here, and that commit records
exactly one commit of each leg (the gitlink, held in lockstep with
`contracts/<role>-pin.yaml` by `scripts/validate-pins.py`). Nothing is tagged
in the legs: the root tag is the only version, and the legs' commits are read
from it.

This file is the project's own (it has no row in `contracts/shape-pin.yaml`).
Standard library only, like the shape's validators.

    python3 scripts/release.py check  <tag>           # refuse a bad release
    python3 scripts/release.py notes  <tag> [-o FILE] # markdown release notes
    python3 scripts/release.py bundle <tag> [-d DIR]  # full-source tarball
    python3 scripts/release.py next   major|minor|patch [--pre rc]

`check`, `notes` and `bundle` read the tag, never the working tree, so they
give the same answer on any checkout that has the tag and the legs' objects.
Exit codes: 0 ok, 1 usage or environment, 2 refusal.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = "openPractice"
LEGS = ("spec", "code")
DEFAULT_BRANCH = "main"
SEMVER = re.compile(
    r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*))?$"
)
LOG_CAP = 200


class Refusal(Exception):
    pass


def git(*args: str, cwd: Path = ROOT, check: bool = True) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise Refusal(f"git {' '.join(args)}: {proc.stderr.strip() or 'failed'}")
    return proc.stdout.strip()


def parse_version(tag: str) -> tuple[int, int, int, str | None]:
    m = SEMVER.match(tag)
    if not m:
        raise Refusal(f"{tag!r} is not a release tag: expected vMAJOR.MINOR.PATCH[-PRERELEASE]")
    return int(m[1]), int(m[2]), int(m[3]), m[4]


def is_prerelease(tag: str) -> bool:
    return parse_version(tag)[3] is not None


def tag_commit(tag: str) -> str:
    sha = git("rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", check=False)
    if not sha:
        raise Refusal(f"tag {tag} does not exist here (git fetch --tags?)")
    return sha


def read_pin(rev: str, role: str) -> dict[str, str]:
    """`commit:` and `tree_sha256:` of contracts/<role>-pin.yaml AT `rev`."""
    text = git("show", f"{rev}:contracts/{role}-pin.yaml")
    out = {}
    for key in ("commit", "tree_sha256", "source_repository", "submodule_path"):
        m = re.search(rf'^\s*{key}:\s*"?([^"\s#]+)"?', text, re.M)
        if m:
            out[key] = m[1]
    return out


def gitlink(rev: str, path: str) -> str:
    line = git("ls-tree", rev, "--", path)
    parts = line.split()
    if len(parts) < 3 or parts[1] != "commit":
        raise Refusal(f"{rev} records no gitlink at {path}")
    return parts[2]


def legs_at(rev: str) -> dict[str, dict[str, str]]:
    legs = {}
    for role in LEGS:
        pin = read_pin(rev, role)
        path = pin.get("submodule_path", role)
        legs[role] = {**pin, "path": path, "gitlink": gitlink(rev, path)}
    return legs


def previous_release(tag: str) -> str | None:
    """The highest release tag reachable from `tag^`. A stable release skips
    pre-releases, so its notes cover everything since the last stable one."""
    sha = tag_commit(tag)
    parents = git("rev-list", "--parents", "-n", "1", sha).split()[1:]
    if not parents:
        return None
    candidates = git("tag", "--merged", parents[0], "--list", "v*").splitlines()
    stable = not is_prerelease(tag)
    best, best_key = None, None
    for t in candidates:
        try:
            ma, mi, pa, pre = parse_version(t)
        except Refusal:
            continue
        if stable and pre is not None:
            continue
        key = (ma, mi, pa, pre is None, pre or "")
        if best_key is None or key > best_key:
            best, best_key = t, key
    return best


# --- check ------------------------------------------------------------------

def cmd_check(args: argparse.Namespace) -> int:
    tag = args.tag
    parse_version(tag)
    sha = tag_commit(tag)
    findings = []

    branch_ref = f"refs/remotes/origin/{DEFAULT_BRANCH}"
    if git("rev-parse", "--verify", "--quiet", branch_ref, check=False):
        if subprocess.run(["git", "merge-base", "--is-ancestor", sha, branch_ref],
                          cwd=ROOT).returncode != 0:
            findings.append(f"{tag} ({sha[:12]}) is not on origin/{DEFAULT_BRANCH}: "
                            "releases are cut from the default branch only")
    else:
        findings.append(f"origin/{DEFAULT_BRANCH} is not fetched, so {tag} cannot be "
                        "shown to be on it (git fetch origin main)")

    for role, leg in legs_at(sha).items():
        if leg.get("commit") != leg["gitlink"]:
            findings.append(f"{role}: gitlink {leg['gitlink'][:12]} != contracts/{role}-pin.yaml "
                            f"commit {leg.get('commit', '?')[:12]} at {tag}")
        legdir = ROOT / leg["path"]
        if not (legdir / ".git").exists():
            findings.append(f"{role}: leg not checked out at {leg['path']} "
                            "(git submodule update --init)")
        elif subprocess.run(["git", "cat-file", "-e", f"{leg['gitlink']}^{{commit}}"],
                            cwd=legdir, capture_output=True).returncode != 0:
            findings.append(f"{role}: commit {leg['gitlink'][:12]} is not in the leg's objects")

    prev = previous_release(tag)
    if prev:
        if parse_version(tag)[:3] < parse_version(prev)[:3]:
            findings.append(f"{tag} is lower than the previous release {prev}")

    for f in findings:
        print(f"  FAIL  {f}")
    if findings:
        print(f"release {tag}: REFUSED")
        return 2
    print(f"  ok  {tag} -> {sha[:12]} on origin/{DEFAULT_BRANCH}; legs in lockstep"
          + (f"; previous release {prev}" if prev else "; first release"))
    print(f"release {tag}: ok")
    return 0


# --- notes ------------------------------------------------------------------

def log_lines(rng: str, cwd: Path, path: str | None = None) -> list[str]:
    args = ["log", "--no-merges", "--format=- %h %s", rng]
    if path is not None:
        args += ["--", path]
    out = git(*args, cwd=cwd, check=False)
    return [line for line in out.splitlines() if line]


def section(title: str, lines: list[str], empty: str) -> list[str]:
    out = [f"### {title}", ""]
    if not lines:
        out.append(f"_{empty}_")
    else:
        out += lines[:LOG_CAP]
        if len(lines) > LOG_CAP:
            out.append(f"- … and {len(lines) - LOG_CAP} more")
    return out + [""]


def build_notes(tag: str) -> str:
    sha = tag_commit(tag)
    prev = previous_release(tag)
    legs = legs_at(sha)
    prev_legs = legs_at(tag_commit(prev)) if prev else {}

    out = [f"## {PROJECT} {tag}", ""]
    out.append(f"Assembly root `{sha[:12]}`"
               + (f" — changes since **{prev}**." if prev else " — first release."))
    out += ["", "| Leg | Repository | Commit | tree_sha256 |", "|---|---|---|---|"]
    out.append(f"| assembly | `opensoft/{PROJECT}` | `{sha[:12]}` | — |")
    for role, leg in legs.items():
        repo = leg.get("source_repository", "?")
        out.append(f"| {role} | `{repo}` | [`{leg['gitlink'][:12]}`]"
                   f"(https://github.com/{repo}/tree/{leg['gitlink']}) | "
                   f"`{leg.get('tree_sha256', '?')[:16]}…` |")
    out.append("")

    for role, leg in legs.items():
        legdir = ROOT / leg["path"]
        old = prev_legs.get(role, {}).get("gitlink")
        new = leg["gitlink"]
        if old == new:
            out += section(f"{role} leg", [], f"unchanged at {new[:12]}")
            continue
        rng = f"{old}..{new}" if old else new
        title = f"{role} leg ({old[:12]}..{new[:12]})" if old else f"{role} leg (to {new[:12]})"
        out += section(title, log_lines(rng, legdir), "no commits readable here")

    rng = f"{prev}..{tag}" if prev else tag
    root_lines = [l for l in log_lines(rng, ROOT) if not re.search(r"^- \w+ Bump (spec|code) leg", l)]
    out += section("assembly root", root_lines, "no changes beyond leg pins")
    return "\n".join(out).rstrip() + "\n"


def cmd_notes(args: argparse.Namespace) -> int:
    notes = build_notes(args.tag)
    if args.output:
        Path(args.output).write_text(notes)
    else:
        sys.stdout.write(notes)
    return 0


# --- bundle -----------------------------------------------------------------

def append_archive(out: tarfile.TarFile, cwd: Path, rev: str, prefix: str) -> None:
    proc = subprocess.Popen(["git", "archive", "--format=tar", f"--prefix={prefix}", rev],
                            cwd=cwd, stdout=subprocess.PIPE)
    assert proc.stdout is not None
    with tarfile.open(fileobj=proc.stdout, mode="r|") as src:
        for member in src:
            data = src.extractfile(member) if member.isfile() else None
            out.addfile(member, data)
    if proc.wait() != 0:
        raise Refusal(f"git archive {rev} failed in {cwd}")


def cmd_bundle(args: argparse.Namespace) -> int:
    tag = args.tag
    sha = tag_commit(tag)
    legs = legs_at(sha)
    outdir = Path(args.dir)
    outdir.mkdir(parents=True, exist_ok=True)
    name = f"{PROJECT}-{tag}"
    tarball = outdir / f"{name}.tar.gz"

    manifest = {
        "project": PROJECT,
        "tag": tag,
        "prerelease": is_prerelease(tag),
        "assembly": {"repository": f"opensoft/{PROJECT}", "commit": sha},
        "legs": {role: {"repository": leg.get("source_repository"), "path": leg["path"],
                        "commit": leg["gitlink"], "tree_sha256": leg.get("tree_sha256")}
                 for role, leg in legs.items()},
    }
    manifest_bytes = (json.dumps(manifest, indent=2) + "\n").encode()

    with tarfile.open(tarball, "w:gz") as out:
        append_archive(out, ROOT, sha, f"{name}/")
        for leg in legs.values():
            append_archive(out, ROOT / leg["path"], leg["gitlink"], f"{name}/{leg['path']}/")
        info = tarfile.TarInfo(f"{name}/RELEASE-MANIFEST.json")
        info.size = len(manifest_bytes)
        info.mtime = int(git("show", "-s", "--format=%ct", sha))
        out.addfile(info, io.BytesIO(manifest_bytes))

    (outdir / "RELEASE-MANIFEST.json").write_bytes(manifest_bytes)
    digest = hashlib.sha256(tarball.read_bytes()).hexdigest()
    (outdir / "SHA256SUMS").write_text(
        f"{digest}  {tarball.name}\n"
        f"{hashlib.sha256(manifest_bytes).hexdigest()}  RELEASE-MANIFEST.json\n")
    print(tarball)
    return 0


# --- next -------------------------------------------------------------------

def cmd_next(args: argparse.Namespace) -> int:
    tags = git("tag", "--list", "v*").splitlines()
    versions = []
    for t in tags:
        try:
            versions.append(parse_version(t))
        except Refusal:
            pass
    stable = sorted(v[:3] for v in versions if v[3] is None)
    ma, mi, pa = stable[-1] if stable else (0, 0, 0)
    if args.part == "major":
        base = (ma + 1, 0, 0)
    elif args.part == "minor":
        base = (ma, mi + 1, 0)
    else:
        base = (ma, mi, pa + 1)
    if not stable and args.part != "major":
        base = (0, 1, 0) if args.part == "minor" else (0, 0, 1)
    tag = "v{}.{}.{}".format(*base)
    if args.pre:
        n = sum(1 for v in versions if v[:3] == base and v[3] and v[3].startswith(args.pre + "."))
        tag += f"-{args.pre}.{n + 1}"
    print(tag)
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="refuse a tag that is not a valid release")
    c.add_argument("tag")
    c.set_defaults(func=cmd_check)
    n = sub.add_parser("notes", help="markdown release notes for a tag")
    n.add_argument("tag")
    n.add_argument("-o", "--output")
    n.set_defaults(func=cmd_notes)
    b = sub.add_parser("bundle", help="tarball of root + both legs at the tag")
    b.add_argument("tag")
    b.add_argument("-d", "--dir", default="dist")
    b.set_defaults(func=cmd_bundle)
    x = sub.add_parser("next", help="print the next version tag")
    x.add_argument("part", choices=("major", "minor", "patch"))
    x.add_argument("--pre", help="pre-release label, e.g. rc")
    x.set_defaults(func=cmd_next)
    args = p.parse_args(argv)
    try:
        return args.func(args)
    except Refusal as exc:
        print(f"release: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
