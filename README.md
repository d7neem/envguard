# envguard

A lightweight, zero-dependency Python CLI to validate `.env` files against `.env.example` and catch common configuration issues before deployment.

## Features

- Detects **missing keys** required by `.env.example`
- Detects **duplicate keys** in `.env`
- Flags **empty values** (with optional `--strict` mode)
- Lists **extra keys** not documented in `.env.example`
- Zero external dependencies (Python 3.9+ standard library only)

## Installation

```bash
pip install -e .
```

## Usage

```bash
envguard
envguard --env .env.local --example .env.example --strict
envguard --no-example
```

## Running Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## License

MIT
