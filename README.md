# ExamForge — Question Paper Blueprint Compiler

ExamForge is a local academic application for compiling a small examination-blueprint language into a validated, question-bank-backed paper and printable PDF. It demonstrates lexical analysis, recursive-descent parsing, AST construction, semantic validation, intermediate representation, deterministic selection, persistence, and document generation.

## Features

- EBL source editor with saved blueprints and real backend compilation.
- Located tokens, typed AST, semantic IR, and source diagnostics.
- SQLite-backed blueprint, question, paper, generated-question, and compilation records.
- CRUD/search/filter question bank with seeded Theory of Computation questions.
- Seeded deterministic question selection with unit, marks, difficulty, type, CO, uniqueness and choice constraints.
- Persisted paper preview and ReportLab PDF download.
- TOC/compiler-design explainer and EBNF grammar in the UI and `docs/`.

## Architecture

```text
frontend/          React + TypeScript + Vite interface
backend/app/api    FastAPI routes (currently assembled in main.py)
backend/app/compiler lexer, recursive-descent parser, AST, semantic analysis, IR and generation
backend/app/models SQLAlchemy SQLite models
backend/app/pdf    ReportLab PDF rendering
backend/tests      Pytest compiler, generation and API coverage
docs/              EBNF, compiler mapping and API notes
```

The full DSL is documented in [docs/EBL_GRAMMAR.md](docs/EBL_GRAMMAR.md); design details and diagnostic codes are in [docs/COMPILER_DESIGN.md](docs/COMPILER_DESIGN.md).

## Requirements

- Python 3.10 or newer (3.11 recommended)
- Node.js 20 or newer and npm

## Run on Windows PowerShell

Open two PowerShell terminals from the project root.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API initializes the schema and sample TOC content on first start. Open `http://localhost:8000/docs` to inspect the API. SQLite is stored as `backend/examforge.db` when run from the backend directory. Set `EXAMFORGE_DATABASE_URL` to change it.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite (normally `http://localhost:5173`). The local API origin is configured in `frontend/src/App.tsx` as `http://localhost:8000/api`.

## Demonstration

1. Start both services and open the Blueprint editor.
2. Compile the seeded 40-mark TOC internal assessment. Inspect the AST-derived structure and diagnostics.
3. Change `TOTAL_MARKS 40` to `TOTAL_MARKS 41` and compile to show semantic total validation; restore it afterward.
4. Generate the paper. It uses a reproducible seed, and Section C's internal choice produces two distinct alternatives for each slot.
5. Inspect the preview, download the PDF, and reopen the saved paper under Generated papers.
6. Add, edit, filter, and delete a question in Question bank.

## Tests

From `backend/`, activate the virtual environment and run:

```powershell
python -m pytest
```

From `frontend/`, run:

```powershell
npm test
npm run build
```

## API

See [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) or the interactive FastAPI `/docs` endpoint. Main route groups cover blueprints, compiler operations, questions, and papers/PDF.

## TOC relevance

The blueprint is a formal language with a context-free grammar. Its lexer maps characters to tokens; recursive descent derives the syntax tree; semantic analysis checks constraints beyond grammar; and IR separates source notation from paper generation. The stage mapping and limits are described in [docs/COMPILER_DESIGN.md](docs/COMPILER_DESIGN.md).

## Current limitations

Difficulty and question type are fixed per section. Unit and CO lists are inclusion filters, not weighted quotas. `OPTIONAL` is recorded as section metadata; the current printed format presents all section slots. Diagnostics report source line and column, but do not yet draw inline editor highlights. Authentication, multi-user access, a visual blueprint builder, and answer-key PDF export are outside this local CCA-2 build. For the full database schema and grammar notes, see the docs directory.
