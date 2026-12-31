# Contributing

Bug reports, feature ideas, and questions are always welcome via [GitHub Issues](https://github.com/essel-dev/jewcal/issues). This project is open source but maintained solo, so external pull requests are not accepted.

## Local Development

### Install

#### Project code

```sh
cd && git clone # path-to-this-repository.git
cd # path-to-downloaded-repository
```

#### uv

Install [uv](https://docs.astral.sh/uv/).

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh

uv python install 3.11 3.12 3.13 3.14 3.15
uv sync --extra dev
uv sync --extra dev --upgrade
```

#### Pre-commit

```sh
uv run --extra dev pre-commit install
uv run --extra dev pre-commit autoupdate
uv run --extra dev pre-commit run --all-files
```

### Develop

#### Run CLI

Run the local CLI example from the working tree:

```sh
uv run jewcal
```

#### Tox

See [tox](pyproject.toml) for all test environments.

Tox all:

```sh
uvx --with tox-uv tox
```

Tox a specific environment:

```sh
uvx --with tox-uv tox -e py315
```

To generate documentation:

```sh
uvx --with tox-uv tox -e docs
```

The HTML pages are in docs/build/html.

#### Build

Build the package and validate its metadata and README before releasing:

```sh
uvx --with build python -m build
uvx twine check dist/*
```
