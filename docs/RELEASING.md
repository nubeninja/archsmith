# Release plan

archsmith ships through two channels from this repository: the Claude Code plugin marketplace
and the npm package `archsmith` (the portable skill for Claude Code, Codex, Cursor and others).
A release is a git tag; GitHub Actions does the rest. This page is the plan for how versions
are numbered and the steps to cut one.

## Branches: main is the latest release

`main` always equals the latest release. All work happens on branches (`feature/...`,
`fix/...`) that merge into a release branch, or straight into `main` only as part of a
release. Nothing merges into `main` between releases, so the README, the marketplace file and
the code a visitor sees on `main` all describe what users actually install. There is no
`develop` branch.

## How users get a release

**Plugin.** Users install from the repo's marketplace (`nubeninja`). Claude Code reads
`.claude-plugin/marketplace.json` from `main`, and that file pins the plugin to the release
tag:

```json
"source": { "source": "github", "repo": "nubeninja/archsmith", "ref": "v0.2.2" }
```

So an install or update fetches the tagged commit, never whatever happens to be on a branch.
Claude Code compares the `version` in `.claude-plugin/plugin.json` to decide whether an
installed plugin is out of date, so **a release must change that version**. The marketplace
entry carries no `version` of its own (plugin.json wins anyway).

**npm.** The release workflow publishes the same version to npm with provenance. Pre-releases
go to the `next` dist-tag, so `npx archsmith` keeps resolving to the latest stable version.

**Clan.** The [Clan](https://github.com/nubeninja/clan) marketplace lists archsmith by GitHub
source at a release tag and holds no copy. A release here reaches Clan through Clan's daily
sync job, which opens a pull request that moves the pin to the new tag. Users install from one
marketplace or the other, never both.

The tag, plugin.json, package.json, the SKILL.md `metadata.version`, the skill README's
**Version:** line and the marketplace ref always carry the same version.
`python3 tools/release.py bump X.Y.Z` sets them all; CI, the pre-commit hooks and the release
workflow refuse a mismatch.

Third-party marketplaces do not auto-update by default, so release notes always repeat the
update commands (`/plugin marketplace update nubeninja`, then `/reload-plugins`).

## Version numbers

[Semantic Versioning](https://semver.org/), tag `vMAJOR.MINOR.PATCH`, pre-releases as
`-alpha.N`, `-beta.N` or `-rc.N`. While the major is 0:

| Change | Bump | Example |
|---|---|---|
| Fix, shape correction, doc change | PATCH | 0.2.2 to 0.2.3 |
| New diagram type, input format, command, option or installer target | MINOR | 0.2.3 to 0.3.0 |
| Change to `.archsmith.json`, a command's arguments or the installer CLI that breaks old use | MINOR, called out under **Breaking** | 0.3.0 to 0.4.0 |
| Stable interface promise | 1.0.0 | |

Public interface: the slash commands and their arguments, `.archsmith.json`, the
`npx archsmith` command line, and the skill scripts' command lines (`validate.py`,
`tf_summary.py`, `preview_url.py`, `render.sh`). Diagram layout may change between minors
(better layouts are the point), and the CHANGELOG says how.

Tags with a hyphen publish as GitHub pre-releases, are not marked latest, and go to npm's
`next` dist-tag.

## Steps to cut a release

```bash
git switch -c release/v0.3.0 <work-branch>  # the branch holding everything for this release
python3 tools/release.py bump 0.3.0         # plugin.json, package.json, SKILL.md, skill README, marketplace ref, CHANGELOG
$EDITOR CHANGELOG.md                         # tidy the new section
npm run check && python3 -m unittest discover -s test/python && python3 tools/check_evals.py
git commit -am "release: v0.3.0"
git push -u origin release/v0.3.0            # open a pull request into main, wait for CI and Security
# merge the pull request, then tag main straight away:
git switch main && git pull
git tag -s v0.3.0 -m "v0.3.0"                # -s signs the tag; use -a if you have no signing key
git push origin v0.3.0
```

Tag right after the merge. Between the merge and the tag, `main`'s marketplace file names a tag
that does not exist yet, so a fresh plugin install in that window fails. The release workflow
refuses a tag that is not the head of `main`, so tag before anything else merges.

The `Release` workflow then:

1. checks the tag against every version and the marketplace ref, that CHANGELOG.md has the
   section, and that the tag is the head of `main`
2. runs the installer tests, the script and release tests, shellcheck, the eval layout check,
   `npm pack --dry-run` and `claude plugin validate`, then the eval suite when the
   `ANTHROPIC_API_KEY` secret is set (one run, threshold 0.8, capped at 5 USD)
3. waits for approval on the `npm` environment
4. builds `archsmith-vX.Y.Z.tar.gz` with a SHA-256 file and a signed build provenance
   attestation (`gh attestation verify archsmith-vX.Y.Z.tar.gz --repo nubeninja/archsmith`)
5. publishes to npm through trusted publishing with provenance (skipped if that version is
   already on npm, so a re-run after a later failure is safe)
6. publishes the GitHub release: the CHANGELOG section, install and update commands, the eval
   result, then GitHub's generated list of merged pull requests grouped by label
   (`.github/release.yml`)

If the workflow fails before publishing, fix on a branch and merge it into main, delete the
tag locally and on GitHub (only the tag; nothing was published), and tag the new head of main.
Never move a tag that has a release, and never reuse an npm version.

A fix that must reach users between planned releases is a patch release: branch from `main`,
fix, `bump X.Y.Z+1`, merge, tag. There is no other way onto `main`.

## One-time setup

1. **npm package.** npm trusted publishing can only be configured for a package that exists.
   For the very first release, publish by hand from the release commit before you push the tag:
   ```
   npm login                      # account with 2FA
   npm publish --access public
   ```
   The workflow then sees that version on npm and skips its own publish; every later release
   publishes from the workflow.
2. **Trusted publisher.** npmjs.com > package `archsmith` > Settings > Trusted Publisher >
   GitHub Actions: owner `nubeninja`, repo `archsmith`, workflow `release.yml`, environment
   `npm`. Then set "Require two-factor authentication and disallow tokens" so only the
   workflow can publish.
3. **Environment.** Settings > Environments > `npm`: add yourself as a required reviewer and
   restrict deployments to tags `v*`.
4. **Branch ruleset on `main`:** require pull requests, the `ci ok` check and the Security
   checks (`CodeQL`, `Zizmor`, `actionlint`, `Dependency review`); block force pushes and
   deletion.
5. **Tag ruleset on `v*`:** only maintainers create them; block update and deletion (the
   marketplace points users at these tags, so a moved tag changes what they install).
6. **Code security:** secret scanning with push protection, Dependabot alerts, private
   vulnerability reporting (SECURITY.md points to it), CodeQL default setup off (the workflow
   runs it).
7. **Actions:** "Require actions to be pinned to a full-length commit SHA", and workflow
   permissions read-only by default.
8. **Optional:** an `ANTHROPIC_API_KEY` repository secret, so each release runs the eval suite
   and prints its score in the release notes.

## Rollback

- npm: within 72 hours a version can be unpublished; otherwise
  `npm deprecate archsmith@<bad> "use <good>"` and release a fixed patch version.
- Plugin: users get the tag the marketplace pins, so release the fixed patch version; that
  moves the pin. Never move or delete a tag that has a release.
