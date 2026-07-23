# Contributing

## Development setup

```bash
make dev
make check
```

Dependencies are managed with Pipenv and locked in `Pipfile.lock`. The
application uses a `src` layout. Keep UI and drawing behavior in
`src/pixel_pop_drawer/app.py`, and add tests under `tests/`.

## Quality checks

Before submitting a change:

```bash
make format
make check
```

New prompt interpretation or geometry behavior should include a deterministic
unit test. Avoid adding runtime dependencies unless the feature cannot be
implemented with the Python standard library.

## Commit scope

Keep commits focused, do not commit generated PostScript artwork, virtual
environments, caches, or local environment files.
