# Contributing to archsmith

Thanks for helping. Bug reports and feature requests go through the issue forms; security
reports go through private reporting (see [SECURITY.md](SECURITY.md)).

## Setup

You need Node 20 or newer and Python 3.8 or newer. There are no dependencies to install for the
plugin itself.

```bash
npm run check                                   # versions in step, installer tests
python3 -m unittest discover -s test/python     # skill script and release tests
python3 tools/release.py check                  # versions, marketplace pin, CHANGELOG
python3 tools/check_evals.py                    # eval suite layout
shellcheck skills/archsmith/scripts/*.sh
```

To try your branch as a plugin, run `claude --plugin-dir .` from the repo root.

## Pre-commit hooks

The hooks run the same checks as CI before each commit, and the full tests before each push.

```bash
pip install pre-commit            # or: pipx install pre-commit
pre-commit install --install-hooks --hook-type pre-commit --hook-type pre-push
pre-commit run --all-files        # once, to check everything
```

## Pull requests

- Branch from `main` (`feature/...` or `fix/...`). `main` only changes at release time; see
  [docs/RELEASING.md](docs/RELEASING.md).
- Add a line under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
- Never edit a version by hand. `python3 tools/release.py bump X.Y.Z` owns every version field
  and the marketplace pin, and only the release branch runs it.
- If you change what the skill does or when it triggers, add or update a case under `evals/`.
  Run it with `claude plugin eval . --case <name>` (this calls the model and costs tokens).
- Shapes must be official `mxgraph.aws4.*` names from `skills/archsmith/scripts/aws4_shapes.txt`.
- Keep fixtures, evals and docs free of account IDs, ARNs, hostnames and secrets.
