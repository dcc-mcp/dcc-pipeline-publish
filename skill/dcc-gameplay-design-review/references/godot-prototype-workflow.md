# Godot-first prototype workflow

This is a thin orchestration brief. The Godot adapter owns project creation,
scene editing, input mapping, export, and runtime state. Existing
`game-runtime-acceptance`, `game-pv-capture`, `game-release-package`, and
`pipeline-publish` Skills own their respective downstream gates. This brief
does not install Godot, download assets, publish, or claim a native playtest.

## Handoff sequence

1. **Staged brief**: record the experience goal, loop, Godot version, target
   Windows build, four-switch baseline reference, lock versions, and the
   cheapest acceptance check. Treat missing values as unresolved assumptions.
2. **Primitive starter**: ask the Godot adapter to materialize a minimal scene
   from built-in primitives and original project data. The starter must be
   playable without an external asset and must keep the four switches as a
   reference to [the canonical contract](game-feel-four-switches.md).
3. **Optional asset replacement**: inspect an explicitly supplied asset source
   and its lock record. A replacement is allowed only after license,
   redistribution, website/API terms, hash, and import checks are recorded.
   Executable members (`script`, `tool_script`, `autoload`, `extension`) require
   a separate executable-content review record independent of CC0/MIT licensing
   or other checks; if that review is missing or fails, retain the primitive
   starter. The engine adapter owns archive extraction bounds (maximum expanded
   size and member count). Stop before import when expanded size or member
   count exceeds that owner's limit, when no owner defines a limit, or when any
   member path is unsafe (absolute, drive-letter, backslash, empty segment, `.`,
   or `..`). If the source is unavailable, denied, or fails any gate, retain
   the primitive starter and record the failure; never silently substitute
   another source.
4. **Acceptance**: hand the exact Windows build and structured log to
   `game-runtime-acceptance`. Record evidence as static, fixture, native, or
   manual-input. Static and fixture results validate declarations and data;
   native results require the actual Godot build; manual-input results require
   a human trace or notes.
5. **Release handoff**: if acceptance passes, pass its exact build to
   `game-pv-capture` and/or `game-release-package` according to the requested
   destination. Keep the primitive or replaced asset lock, acceptance report,
   and publish manifest together. These steps remain separate authorization
   and publication gates.

## Failure and evidence rules

The primitive starter is the durable fallback for network, provider, license,
import, or hash failures. The handoff records `asset_fallback=primitive` and a
failure reason. It does not claim that an optional asset was used or that a
native run succeeded.

Use exactly one evidence class per record:

| Class | Meaning |
| --- | --- |
| `static` | Documentation or schema inspection; no engine execution. |
| `fixture` | Deterministic test data or fake-clock/model result. |
| `native` | Observation from the exact Godot Windows build and its log. |
| `manual-input` | Human input, notes, or playtest observations. |

The current four-switch contract declares Godot native and human playtest
status `not_run`. Windows runtime and PV support are explicit constraints of
the downstream Skills; they do not imply cross-platform support or real-device
acceptance. A static or fixture pass never upgrades those statuses.
