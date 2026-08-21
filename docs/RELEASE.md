# Release and rollback

## Release gate

Run every command in [ACCEPTANCE.md](ACCEPTANCE.md), review the dependency audit, and confirm the
working tree and intended author metadata. Push `main` and wait for CI before creating an annotated
semantic-version tag.

Pushing `v*` runs the release workflow. It repeats lint, formatting, typing, tests, build, and a
clean-wheel demo before `gh release create --verify-tag` publishes the wheel and source archive.

## Rollback

CueProof has no service, database, migration, or remote state. A user rollback is therefore:

```console
uv tool uninstall cueproof
uv tool install https://github.com/KanadeK/cueproof/releases/download/v0.1.0/cueproof-0.1.0-py3-none-any.whl
```

If a released version is defective, mark that GitHub Release as a prerelease, fix the defect with a
regression test, and publish the next patch version. Never move or reuse a public tag. Generated
artifacts are ordinary files; preserve the source YAML and recompile them with the selected version.
