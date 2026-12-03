# dcc-pipeline-publish

Portable release and publish skills for DCC-MCP production workflows.

The repository currently owns six engine-neutral contracts:

- `dcc-gameplay-design-review` prepares a bounded gameplay and numerical review
  with explicit evidence limits and optional private asset sidecars. It is a
  local instruction-only slice, not yet registered in the marketplace.
- `game-web-release-preflight` prepares a local browser-release handoff and
  distinguishes Web from mini-game platform exports. This experimental guidance
  is not marketplace-registered and does not upload or publish anything.
- `pipeline-publish` records verified DCC exports for downstream production systems.
- `game-release-package` turns an already exported Windows game into an installer,
  SteamPipe preview configuration, or WeGame submission preflight.
- `game-runtime-acceptance` launches or validates a prebuilt game against
  structured milestones, performance thresholds, and hash-bearing evidence.
- `game-pv-capture` plans and preserves exact-window, hash-verified gameplay
  shots before HyperFrames editing.

![DCC exports validated, rendered on a farm, and recorded as published versions](docs/images/dcc-pipeline-publish-showcase.webp)

## Why a manifest

The skill does not reimplement ShotGrid, OpenUSD, or Deadline. It records file
paths and hashes, entity identity, version, and an optional farm job in one JSON
handoff that existing adapters can consume. Hashes allow later validation to
detect changes; the manifest does not make the files or itself immutable.

`create_publish_manifest` overwrites an existing `output_path`, even if it is
one of the input files. Choose a new output path distinct from every input and
back up existing data. Its current `destructive_hint: false` annotation does not
reflect this behavior.

```mermaid
flowchart LR
    D[DCC export] --> P[Publish manifest]
    P --> U[OpenUSD validation]
    P --> R[Deadline or Flamenco]
    U --> S[ShotGrid PublishedFile]
    R --> V[ShotGrid Version]
```

See [`references/WORKFLOW.md`](skill/pipeline-publish/references/WORKFLOW.md)
for the agent orchestration recipe.

## Agent workflow

AI agents should use installed package skills through the shared gateway. IDE
users may continue to use the MCP endpoint.

### Install or update the CLI

`dccmcp` is the preferred control path for shell-capable agents; `dcc-mcp-cli`
remains a compatibility entry point. If `dccmcp` is missing, ask the user
before installing the latest official release:

```bash
# Linux/macOS
curl -fsSL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-core/main/scripts/install-cli.sh | sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-core/main/scripts/install-cli.ps1 | iex"
```

Keep an official build current through the release manifest:

On Linux, standalone CLI 0.23.0 and 0.23.1 installations should first rerun
the official installer with the existing `--install-dir`; their updater can
remove executable permission. Use the update command below for other versions.

```bash
dccmcp update check
dccmcp update
```

`update` checks, downloads and stages the latest CLI. A later ordinary command
such as `dccmcp list` applies it unless `--no-update-maintenance` is set. Help,
version, `update inspect`, and `update discover` leave it pending. It does not
update a running `dcc-mcp-server`; update that server in its own environment.

```bash
dccmcp dcc-types
dccmcp list
dccmcp search --query "<task>" --dcc-type <host>
# Follow the returned next_step before calling the selected tool.
dccmcp call <tool-slug> --require-gateway --agent-session-id <task-id> --json '{"key":"value"}'
```

If the package skill is not active, call
`dccmcp load-skill <skill-name> --dcc-type <host>`. After the task,
query `dccmcp stats --range 24h --session-id <task-id>` and pass only
bounded evidence to the `review_skill_improvement` prompt from
`dcc-mcp-skills-creator`. Check `stats_coverage`; a zero count is not proof
that no calls ran.

## Game releases

Game engines remain responsible for building playable content. After Unreal,
Unity, or Godot exports a complete Windows directory, `game-release-package`
handles the distribution-specific handoff without importing an engine SDK. It
also requires an explicit original-only or third-party-notices declaration and
emits hash-bound license provenance for the handoff.

See the [game release workflow](skill/game-release-package/references/WORKFLOW.md)
for prerequisites, profile behavior, and safety boundaries.

Runtime acceptance remains a separate gate. See the
[game runtime workflow](skill/game-runtime-acceptance/references/WORKFLOW.md) for
bounded launch behavior, structured event rules, and evidence ownership.

Gameplay capture remains separate from runtime acceptance and editing. See the
[game PV capture workflow](skill/game-pv-capture/references/WORKFLOW.md) for
multi-instance routing, exact-window recording, and frame evidence rules.

## PyPI status: not published

This repository is an **agent skill pack**, not a distributable Python package.
It contains no importable module under `src/` — the deliverable is the set of
markdown skill definitions under `skill/`, which agents load from the repository
or the skill marketplace rather than via `pip install`.

It is therefore intentionally **not published to PyPI**, and no release
workflow exists for that purpose. Tracked in [PIP-3630][pip3630].

[pip3630]: https://monica.woa.com/issues/01a0d880-e0c8-7ee2-8f7c-ccc783e279dc
