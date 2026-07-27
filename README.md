# Pixel Pop Drawer

Pixel Pop Drawer is an animated, prompt-driven sticker generator built with
Python and Tkinter. Enter an idea such as `purple space rocket`, `red cat`, or
`sharp gaming robot`; the application interprets the subject, color, and style,
then traces a deterministic sticker design with an animated pen.

Offline mode runs entirely locally and has no runtime Python dependencies. Online
mode can ask a model hosted by Groq to turn any prompt into validated vector geometry.

## Features

- Animated pen and live outline tracing
- Open-ended prompt-based procedural generation
- Subject-aware icons for animals, space, nature, food, music, technology,
  vehicles, and love
- Color and style keyword interpretation
- Special Pikachu and Assassin's Creed designs
- Repeatable designs for repeatable prompts
- Pause, speed, regenerate, and PostScript export controls
- Local and Docker workflows
- Offline/online mode switch with LLM-designed shapes

## Requirements

- Python 3.10 or newer with Tkinter support
- Tkinter
- Pipenv
- GNU Make (optional)
- Docker and an X11 display server (optional container workflow)

Tkinter is included with most Python installations. On Debian or Ubuntu:

```bash
sudo apt-get install python3-tk
```

Install Pipenv if it is not already available:

```bash
python3 -m pip install --user pipenv
```

## Quick start

Using Make:

```bash
make setup
make run
```

Without Make:

```bash
PIPENV_VENV_IN_PROJECT=1 pipenv sync
PYTHONPATH=src pipenv run start
```

For development tools:

```bash
make dev
make check
```

## Controls

| Control | Action |
| --- | --- |
| Enter / Draw It | Generate the typed prompt |
| Pause / Resume | Pause or resume the moving pen |
| New Sticker | Start a random sticker |
| Save | Export the canvas as color PostScript |
| Speed | Cycle through Chill, Breezy, and Turbo |
| Mode | Switch between the local generator and online AI drawing |

## Online mode

Set a Groq API key before starting the app:

```bash
cp .env.example .env
# Add your GROQ_API_KEY to .env, then load it:
set -a
source .env
set +a
make run
```

Click `MODE: OFFLINE` to change it to `MODE: ONLINE`, enter a drawing request,
and click `DRAW IT`. The Groq-hosted model calculates normalized vector geometry;
the app validates it before drawing. The default model is
`openai/gpt-oss-20b`. You can override it with `PIXEL_POP_GROQ_MODEL`, or point
at another compatible Groq Chat Completions endpoint with
`PIXEL_POP_GROQ_API_URL`.

For Docker Compose, pass the key into the container:

```bash
GROQ_API_KEY="your-api-key" make docker-up
```

## Docker

This is a desktop GUI, so the container must connect to an X11 display server
on the host. The Make targets prepare scoped X11 access automatically.

Build the image:

```bash
make docker-build
```

### Linux

Start the application:

```bash
make docker-up
```

Revoke access when finished:

```bash
make docker-xhost-revoke
```

To run without Compose:

```bash
make docker-run
```

### macOS

Install [XQuartz](https://www.xquartz.org/), then run:

```bash
make docker-up
```

The command enables XQuartz TCP connections, starts XQuartz when necessary,
authorizes localhost, and then starts Compose. Revoke the access rule with
`make docker-xhost-revoke`.

The host `exports/` directory is mounted at `/app/exports` by Compose for saved
artwork.

### Windows

Start an X server such as VcXsrv, allow local connections, set `DISPLAY` to the
host address exposed to Docker, and run `docker compose up --build`.

## Project structure

```text
.
├── .github/workflows/ci.yml   # Automated lint and tests
├── src/pixel_pop_drawer/
│   ├── __init__.py            # Public package API
│   ├── __main__.py            # python -m entry point
│   ├── app.py                 # Launch-only entry point
│   ├── common/
│   │   ├── controller.py      # Tkinter controller and animation lifecycle
│   │   ├── geometry.py        # Shape math and path interpolation
│   │   ├── models.py          # Shared immutable domain models
│   │   ├── renderer.py        # Object-oriented canvas sticker renderer
│   │   └── theme.py           # Palettes and visual constants
│   ├── offline/
│   │   ├── designs.py         # Procedural design factory
│   │   └── prompts.py         # Offline prompt interpretation
│   └── online/
│       └── client.py          # Groq client and vector-plan validation
├── tests/test_shapes.py       # Unit tests
├── Dockerfile                 # Reproducible non-root image
├── compose.yaml               # X11 and export-volume configuration
├── Makefile                   # Development commands
├── Pipfile                    # Pipenv dependencies and scripts
└── Pipfile.lock               # Reproducible dependency lock
```

## Useful commands

```bash
make help          # List commands
make run           # Launch locally
make test          # Run standard-library tests
make dev           # Install test and lint tools
make check         # Test and lint
make docker-build  # Build the image
make docker-up     # Launch with Compose
make clean         # Remove generated development files
```

## License

Licensed under the [Apache License 2.0](LICENSE).
