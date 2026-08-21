# Security policy

## Supported versions

Security fixes are provided for the latest released `0.1.x` version.

## Reporting a vulnerability

Please use a private [GitHub security advisory](https://github.com/KanadeK/cueproof/security/advisories/new).
Include the affected command, a minimal YAML input, impact, and reproduction steps. Do not open a
public issue for an exploitable vulnerability.

## Security model

CueProof is an offline CLI: it has no authentication, network client, telemetry, database, or code
execution feature. YAML and filesystem paths are trust boundaries. The project safe-loads and
strictly validates YAML, prevents authored IDs from becoming path traversal, rejects non-finite
durations, escapes SVG text, neutralizes spreadsheet formulas in CSV text, and refuses to mix output
with an existing directory.

Generated documents still contain human-authored show content. Review a plan from an untrusted
source before distributing its run sheets.
