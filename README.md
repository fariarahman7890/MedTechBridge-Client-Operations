# MedTechBridge — Global Partner Operations

A fictional medical-technology partner support and sales-engineering workspace. Built as an independent portfolio project inspired by Subrina Rahman Faria's Software & Sales Engineer internship experience. It is **not** code or data from Chengdu Anxin Zhichuang Medical Technology Co., Ltd.

## Capabilities

- 36 fictional organizations across six regions; 72 seeded support requests.
- Operational support queue: create, assign, filter and transition requests.
- Business-impact priority, demonstration service deadlines, version checks and event history.
- Requirements matching using hard constraints and feature coverage; fictional software catalog.
- FastAPI/OpenAPI, SQLite persistence, responsive dashboard, automated tests.

## Architecture

Browser → FastAPI → business workflow → SQLite tickets and event history.
FastAPI → requirement matcher → fictional catalog → ranked, explanatory result.

## Run locally

    python -m venv .venv
    # Activate the virtual environment
    pip install -r requirements.txt
    uvicorn app.api:app --reload
    python -m unittest discover -s tests -v
    python -m app --output output/demo.json

Open http://localhost:8000 and http://localhost:8000/docs. Seeded data appears on first launch. The report command uses a fixed reference time; an actual output is in examples/demo.json.

    docker build -t medtechbridge .
    docker run --rm -p 8000:8000 medtechbridge

## Scope and limitations

All partner names, requests, software features and prices are fictional. Priority and SLA rules relate to ordinary software service workflows, not clinical incidents or medical-device safety. Event history is a basic workflow trace, not immutable or certified; actor labels are illustrative, not authenticated. Do not expose this development demo publicly or enter patient, personal or confidential information. Real deployments need authentication, authorization, monitoring and privacy/safety review.

See [architecture notes](docs/ARCHITECTURE.md) and [provenance](docs/PROVENANCE.md). Portfolio owner: Subrina Rahman Faria. Newly developed with AI assistance, not an original internship deliverable.
