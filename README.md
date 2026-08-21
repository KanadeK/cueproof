# CueProof

**Compile a backstage move plan before tech week discovers the impossible parts.**

CueProof is a local-first command-line compiler for theatre props and scene shifts. It reads a
human-editable YAML plan, simulates item locations and crew travel through every transition, and
either produces crew-specific run sheets or stops with a precise conflict.

The first release is intentionally narrow. It is not inventory software, a digital prompt book, or
a collaboration service. The value is the proof: can the named crew actually move every named item
from its current location to its required location, in dependency order, before the transition ends?

## Planned v0.1 command

```console
$ cueproof check examples/feasible-show.yaml
PASS  Moonlight Cafe: 8 tasks across 3 transitions are feasible.

$ cueproof compile examples/feasible-show.yaml --out build/show
Wrote proof.json, master-run-sheet.csv, preset.md, timeline.svg, and 2 crew run sheets.
```

The executable acceptance commands and repair paths live in
[`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md) and
[`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md). Until the implementation lands, this README
describes the frozen contract rather than claiming completion.

## Why this is different

Existing open-source theatre tools focus on inventory, scripts, shared cueing, or clocks. CueProof
does one different job: deterministic feasibility analysis of physical backstage work, followed by
generation of the sheets used to run that work. The evidence and competitor scan are recorded in
[`docs/RESEARCH.md`](docs/RESEARCH.md).

## License

MIT
