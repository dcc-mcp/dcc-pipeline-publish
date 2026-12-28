# Template and asset lock contract

Template and asset locks are review records, not permission to download,
install, redistribute, or publish anything. The schemas in `assets/` are
examples and validation fixtures; they do not replace the existing
`pipeline-publish` manifest.

## Template lock

`template-lock.schema.json` binds a template ID and version to every archived
member's relative path, SHA-256, classification, and separate
`executable_review` record (`status` and `evidence_ref`). Archive paths must be
relative, use `/`, and contain no empty, `.` or `..` segment. A path escaping
the archive root is rejected. Classify code and data separately:

- `data` covers declarative project data and scenes;
- `script` covers executable scripts;
- `tool_script` covers scripts marked `@tool`;
- `autoload` covers configured global scripts/scenes;
- `extension` covers GDExtension or other native executable binaries;
- `asset` and `documentation` cover non-executable content.

The lock records the supported Godot version range and rejects a template when
the requested engine version is incompatible. A changed member hash, missing
license, or incompatible template version fails closed.

## Asset lock

`asset-lock.schema.json` records each asset file's hash, classification, and
separate `executable_review` record (`status` and `evidence_ref`), and keeps
three rights decisions separate: copyright/license permission, redistribution
permission, and website/API terms. A license is not a redistribution grant,
website/API terms are not either, and licensing is not executable-safety
evidence. Unreviewed fixtures remain representable with `not_reviewed` without
being treated as approved replacements. Unknown or missing values remain
unresolved and cannot be represented as verified production provenance. Modified
derivatives and their source locks remain distinct.

Both examples are synthetic and private. `asset-lock.example.json` hashes its
synthetic fixture bytes, whereas `template-lock.example.json` uses placeholder
digests (`a*64`, `b*64`, `c*64`); neither grants rights or proves an import.
Keep paths package-relative in handoffs and keep private source locations out
of public manifests.
