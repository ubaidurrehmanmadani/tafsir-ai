# Tafsir AI
Private Arabic and Urdu manuscript transcription with line-level human review.

Phase 1 CPU processing is available. See [local instructions](services/page-processing/README.md). Layout review remains pending.
Read [requirements](docs/PROJECT_REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md),
[database](docs/DATABASE_DESIGN.md), [data contract](docs/DATASET_SPECIFICATION.md)
and [training](docs/AI_TRAINING.md). See [environment](docs/ENVIRONMENT.md),
[research](docs/RESEARCH.md), [decisions](docs/DECISIONS.md), [roadmap](docs/DEVELOPMENT_ROADMAP.md),
[testing](docs/TESTING.md) and [status](docs/PROGRESS.md).

Keep the root and datasets Apache guards in place. Never run a static server here.
Existing scans remain directly in datasets/. Empty workspace directories are local and will
need recreation after cloning. Review git status -uall before staging specific files.

## Repository map

| Location | Responsibility |
| --- | --- |
| [apps/laravel-api](apps/laravel-api/README.md) | Laravel API, permissions, database and workflow |
| [apps/vue-workspace](apps/vue-workspace/README.md) | Vue review screens and future RTL editor |
| [services/page-processing](services/page-processing/README.md) | Python image processing, page layout and line crops |
| [services/handwriting-recognition](services/handwriting-recognition/README.md) | Python transcription and model evaluation |
| docs/ | Specifications, decisions and progress |
| scripts/ | Repository-wide development utilities |
| tests/ | Cross-component tests with synthetic fixtures |
| datasets/, models/, experiments/, storage/ | Private local work areas excluded from Git except the dataset access guard |

Each component owns its dependencies and tests. Keep both Python environments separate.
The browser talks only to Laravel. Laravel coordinates page processing and recognition
with opaque artifact IDs. Reviewers approve transcriptions in the Vue workspace.

Run ./start.sh from the repository root and visit http://127.0.0.1:8173/ for API status and offline review instructions. Stop with Ctrl+C.
