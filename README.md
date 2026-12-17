# mynews

Tiny local web app that shows a brief of the latest TLDR AI newsletters. Training project.

- Backend: FastAPI. Frontend: one static HTML page. No database (in-memory cache, 15 min TTL).
- Endpoints: `/` (UI), `/api/news`, `/health`, `/version`.

## Run
```
python -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
scripts/run-dev.sh        # http://127.0.0.1:8000
```

## Test (against a running app)
```
export BASE_URL=http://127.0.0.1:8000
.venv/bin/python -m pytest
```

## Package for deployment
```
.venv/bin/python scripts/package.py   # -> dist/mynews-<version>.zip
```

## CI
[tests.yml](.github/workflows/tests.yml) runs all tests on every pull request and push to `main`, against made-up sample data (`ci/sample`) so it does not depend on the live site. The same locally: `MYNEWS_OFFLINE=1 .venv/bin/python scripts/test_local.py`. CI therefore does not notice a change in the real feed's format.
