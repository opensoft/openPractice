# Releasing openPractice

A release is a **tag on this assembly root**. Nothing else is versioned.

- The tag is `vMAJOR.MINOR.PATCH` (stable) or `vMAJOR.MINOR.PATCH-<pre>`,
  e.g. `v0.2.0-rc.1` (pre-release).
- The tag names one root commit. That commit's gitlinks, held in lockstep
  with `contracts/spec-pin.yaml` and `contracts/code-pin.yaml`, name exactly
  one commit of each leg. **The legs are never tagged.** To find out which spec
  and code went into a release, read them from the root tag.
- Releases are cut from `main` only. Tag a commit that has already merged.

## Cut a release

```sh
git switch main && git pull --ff-only && git submodule update --init
make validate                                  # pins ok
python3 scripts/release.py next minor          # prints e.g. v0.2.0 (or: major, patch, --pre rc)
git tag -a v0.2.0 -m "openPractice v0.2.0"
python3 scripts/release.py check v0.2.0        # the same gate CI runs
python3 scripts/release.py notes v0.2.0        # preview the notes
git push origin v0.2.0
```

Pushing the tag runs `.github/workflows/release.yml`. It:

1. checks out the tag and both legs, with full history;
2. runs the gate: naming, manifest, lockstep pins, then `release.py check`.
   The check refuses a tag that isn't on `origin/main`, a tag whose gitlink
   disagrees with its pin file, and a version lower than the previous release;
3. generates notes: a table of the root, spec and code commits and their
   tree digests, plus the commits in each leg and in the root since the
   previous release. A stable release is compared with the previous *stable*
   release, so its notes include everything shipped in the rcs before it;
4. publishes a GitHub release with three files attached:
   - `openPractice-<tag>.tar.gz`: the full source, with the root and both legs
     at their pinned commits;
   - `RELEASE-MANIFEST.json`: the commits and digests;
   - `SHA256SUMS`.

   A tag with a `-` in it becomes a pre-release. Any other tag is marked
   as Latest.

## Fixing a bad release

Never move a published tag. Fix the problem on `main`, then tag a new patch
version. If the workflow failed before it published anything, delete the tag
(`git push origin :refs/tags/vX.Y.Z`) and push it again after the fix. If the
release already exists, re-running the workflow updates its notes and
replaces its files.

## Notes

- `scripts/release.py` and `release.yml` belong to this project. Neither has a
  row in `contracts/shape-pin.yaml`, so you can edit them here. Changing the
  shape's Makefile is drift, so there's no `make release` target.
- The legs are public. If a leg becomes private, set the `SHAPE_LEGS_TOKEN`
  secret (contents:read on the legs), the same secret `validate` uses.
