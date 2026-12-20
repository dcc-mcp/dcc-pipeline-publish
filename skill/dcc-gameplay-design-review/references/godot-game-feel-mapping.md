# Godot game-feel mapping

This file is a parameter mapping only. The single source of truth for the
four switches, ownership, timing domains, and verification limits is
[game-feel-four-switches.md](game-feel-four-switches.md). Do not add a second
Godot-specific copy of those rules or tune values here.

| Contract owner | Godot-facing boundary | Mapping rule |
| --- | --- | --- |
| `response` | input action sampling and dispatch | Map `dispatch` to the project's input tick or simulation tick; preserve the contract's deadzone units. |
| `rhythm` | action state machine and simulation clock | Map startup, active, recovery, combo window, and simulation hitstop to simulation seconds. |
| `feedback` | presentation event listener | Map presentation freeze, audio, VFX, shake, and flash to presentation-only systems. |
| `forgiveness` | input buffer and legal grace checks | Map buffer, grace, and combo extension to the declared input-expiry clock; consume once. |

The Godot adapter must reject unsupported clock conversions and must preserve
the authoritative hit event ID between rhythm and feedback. `@tool` scripts,
autoloads, and GDExtension binaries are executable project code and require
the code classification in [the lock contract](template-and-asset-locks.md).
They are never treated as inert data merely because they are stored beside
assets.
