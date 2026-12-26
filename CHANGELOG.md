# Changelog

All notable changes to archsmith are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). Each release tag `vX.Y.Z` publishes the matching
section below as its GitHub release notes and the matching npm version; see
[docs/RELEASING.md](docs/RELEASING.md).

## [Unreleased]

### Changed

- In skill mode, archsmith says its plan before it starts and gives brief progress updates, so long builds are not silent. Agent mode still returns only its report.

## [0.2.2] - 2026-12-13

The first tagged release of archsmith. Versions up to 0.2.0 shipped from `main` without tags;
from now on each release is tagged `vX.Y.Z`, the marketplace installs that tag, and npm gets
the same version.

### Added

- `argument-hint` and `metadata` (version, role, lifecycle) in the skill frontmatter, so
  `/archsmith:archsmith` shows its arguments and marketplaces such as Clan can group it.
- A skill README (`skills/archsmith/README.md`) with the commands, inputs, outputs and files.
- An eval suite under `evals/`: an EKS architecture from Terraform, a CI/CD pipeline diagram,
  a network diagram with slide tabs, and a routing check that the skill stays out of unrelated
  requests.
- Release tooling modeled on gaugeloom: `tools/release.py` (version, bump, check, notes), a
  CHANGELOG, release notes taken from it, a source archive with a SHA-256 checksum and a build
  provenance attestation on every GitHub release.
- OpenSSF Scorecard, pre-commit hooks, issue and pull request templates, and harden-runner on
  every workflow job.

### Changed

- The marketplace pins the plugin to the release tag (`ref: vX.Y.Z`) instead of tracking `main`.
- npm pre-releases publish under the `next` dist-tag, so `latest` only ever gets a stable version.
- CI runs on `main` and pull requests only; `main` always equals the latest release.

### Fixed

- A broken rule in `SKILL.md` ("Never use image URLs, clip art or.") now says what it bans:
  embedded images (data URIs).
