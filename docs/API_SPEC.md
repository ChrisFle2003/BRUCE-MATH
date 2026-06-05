# API_SPEC

## Phase 1

Phase 1 benoetigt keine HTTP-API.
Ein CLI-Entry-Point oder einfacher Python-Entry-Point ist ausreichend.

## Begruendung

- Fokus liegt auf deterministischer Kernlogik und Tracebarkeit.
- Transport-Layer ist aktuell nachrangig.
- Kleine, testbare Schritte reduzieren Risiko.

## Option fuer spaeteren Transport-Adapter

FastAPI kann spaeter als Adapter ergaenzt werden.
Diese Endpunkte sind nur als Zukunftsoption zu verstehen:

- `POST /v1/query`
- `GET /v1/traces/{trace_id}`
- `GET /v1/modules`
- `GET /v1/modules/{module_id}`

## Nicht in Scope (Phase 1)

- Auth-Design
- Rate Limiting
- Multi-Tenant-Faehigkeit
- Produktions-Deploy-Topologien
