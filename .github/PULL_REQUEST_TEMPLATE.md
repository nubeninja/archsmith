## What and why

<!-- One or two sentences. Link the issue: Closes #123 -->

## Checklist

- [ ] Tests added or updated; `npm run check` and `python3 -m unittest discover -s test/python` pass
- [ ] `python3 tools/release.py check` and `python3 tools/check_evals.py` pass
- [ ] New shapes are official `mxgraph.aws4.*` names listed in `skills/archsmith/scripts/aws4_shapes.txt`
- [ ] An eval case added or updated if the skill's behaviour or triggers changed
- [ ] A line under `## [Unreleased]` in CHANGELOG.md
- [ ] No account IDs, ARNs, hostnames or secrets in fixtures, evals or docs
