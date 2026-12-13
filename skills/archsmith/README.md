# archsmith skill

Builds and refreshes draw.io (`.drawio`) AWS architecture and CI/CD diagrams from the infrastructure code in your repository, using the official AWS shapes.

- **Plugin:** [archsmith](../../README.md) · **Role:** architect · **Version:** 0.2.2
- **Install:** `/plugin install archsmith@nubeninja` (after `/plugin marketplace add nubeninja/archsmith`), or `archsmith@clan` from the [Clan](https://github.com/nubeninja/clan) marketplace

## When it triggers

Claude loads this skill on its own when you ask for an architecture, network, EKS, security or CI/CD diagram, a draw.io file, slide tabs for presenting, or an update to an existing draw.io diagram. For example: "Use archsmith to draw the architecture of this repository."

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/archsmith:archsmith` | `[what to draw, e.g. architecture, network, eks, cicd] [path to IaC or workflows]` | Run the skill directly |
| `/archsmith:setup` | `[mode=skill\|agent] [dir=diagram] [slides=true\|false]` | Choose inline skill or isolated agent mode, the output folder, and slide tabs. Writes `.archsmith.json` |
| `/archsmith:diagram` | `[what to draw] [output path]` | Build a new diagram from the repository's IaC |
| `/archsmith:refresh` | `[path to .drawio]` | Update a diagram to match the code, keeping hand-made cells |
| `/archsmith:slides` | `[path to .drawio] [topics]` | Add 1920x1080 slide tabs, one topic per tab |

## Inputs and outputs

- **Reads:** Terraform (or `terraform show -json`), CloudFormation, CDK, Helm values, CI workflow files, and `.archsmith.json` if present.
- **Writes:** one `.drawio` file in `diagram/` (or the path you give), with overview tabs and optional slide tabs. Saves `<name>.drawio.bak` before editing an existing file. PNG or JPEG only when you ask.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Instructions Claude follows |
| `references/` | Style guide, AWS shapes, layout rules, tabs and slides |
| `scripts/drawio_lib.py` | Builds pages, layers, icons, edges, badges and legends |
| `scripts/validate.py` | Checks XML, text size, label length, canvas size and overlaps (`--strict` for CI) |
| `scripts/tf_summary.py` | Summarises Terraform so the model reads less |
| `scripts/preview_url.py` | Prints a draw.io web preview link |
| `scripts/render.sh` | Exports PNG, JPEG, SVG or PDF with the draw.io desktop CLI |

## Requirements

Python 3.8+ (standard library only). Optional: draw.io desktop CLI for rendering, a draw.io MCP server for shape lookup.

## Works well with

- [archwyn](../../../archwyn/skills/archwyn/README.md) hands its draw.io diagrams to archsmith.

## Limits

Draws only what the repository defines; it does not read live AWS accounts. Review the layout in draw.io before you share it. It never deletes files without asking and never runs git commands.
