# CueProof v0.1.0 tasks

- [ ] Models and loader
  - Acceptance: valid YAML becomes typed data; invalid boundary input exits 1 with a field path.
  - Verify: `uv run pytest tests/test_loader.py`
  - Files: `src/cueproof/model.py`, `src/cueproof/loader.py`, `tests/test_loader.py`
- [ ] Scheduler and proof
  - Acceptance: shortest travel, stable dependencies, continuity, and deadlines match fixtures.
  - Verify: `uv run pytest tests/test_scheduler.py`
  - Files: `src/cueproof/scheduler.py`, `tests/test_scheduler.py`
- [ ] CLI and renderers
  - Acceptance: check/compile/demo honor exit codes and generate the documented artifact set.
  - Verify: `uv run pytest tests/test_cli.py tests/test_render.py`
  - Files: `src/cueproof/cli.py`, `src/cueproof/render.py`, integration tests
- [ ] Examples and release surface
  - Acceptance: copy-paste acceptance commands, CI, build, and clean-wheel demo all pass.
  - Verify: `docs/ACCEPTANCE.md`
  - Files: examples, docs, workflow, package metadata
