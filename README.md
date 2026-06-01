# EnvGuard

Validate environment variables before application startup. Catch misconfigurations early.

## Features
- Type validation: url, email, port, path, uuid, integer, boolean, semver
- Required/optional enforcement
- Generate .env.example from rules
- JSON output for automated checks
- Zero dependencies

## Quick Start
```bash
python envguard.py examples/rules.env
DATABASE_URL=postgres://... python envguard.py examples/rules.env
python envguard.py rules.env --export .env.example
```

## Use Cases
- CI/CD: fail fast on missing config before deployment
- Docker entrypoint: validate env before starting service
- Microservices: ensure all required env vars are set across services
