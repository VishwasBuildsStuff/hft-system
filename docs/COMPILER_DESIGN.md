# Compiler design and TOC mapping

ExamForge implements a small language-processing pipeline:

```text
EBL source → lexer → recursive-descent parser → AST → semantic analyzer → IR → question selector → paper
```

- **Lexical analysis:** `compiler/lexer.py` recognizes keyword, identifier, integer, string and punctuation tokens, each with source coordinates. Invalid characters and unterminated strings become diagnostics.
- **Syntax analysis:** `compiler/parser.py` has explicit productions for exams, metadata, sections and declarations. It builds typed `Exam`, `Section`, and `Declaration` nodes. It is a hand-written recursive-descent parser, not a regex-based parser.
- **Semantic analysis:** `compiler/semantic.py` checks required fields, duplicate declarations and sections, positive values, allowed difficulty/type, unit/CO range, and calculated marks. It returns errors and a non-blocking warning when no HARD section exists.
- **Intermediate representation:** a JSON-compatible structure describes exam metadata and section slots without depending on source spelling. Generation only receives this IR after successful compilation.
- **Paper generation:** deterministic seeded selection filters by subject, marks, type, difficulty, units and course outcomes. It prevents reusing a question. Internal choice requires two distinct candidates for each slot. A shortage returns section-specific information and does not save an invalid paper.
- **PDF generation:** ReportLab renders the persisted paper record and its ordered question references, with repeating page numbers.

EBL is a formal language because it has a defined vocabulary and grammar. Its grammar is context-free and is recognized by a recursive-descent parser. The semantic phase applies constraints that are not captured by syntax alone, such as matching section totals against `TOTAL_MARKS`.

## Diagnostics

Lexer: `L001` invalid character, `L002` unterminated string. Syntax: `S001` expected token, `S002` missing EXAM start, `S003` unexpected exam-body item, `S004` trailing input, `S005` unexpected section item, `S006` missing semicolon. Semantic: `E001` duplicate exam metadata, `E101` required metadata, `E102` positive metadata, `E103` empty exam, `E104` empty exam title, `E201` duplicate section, `E202` duplicate section declaration, `E203` missing section field, `E204` question count, `E205` marks, `E206` type, `E207` difficulty, `E208` unit, `E209` course outcome, `E210` choice setup, `E211` total mismatch. `W101` warns when no HARD section exists.

## Deliberate scope limits

The first version treats one difficulty and one question type per section. Course outcome and unit lists are eligibility filters, not exact distribution quotas. Question banks are local SQLite data and do not support user accounts or shared deployments. A graphical blueprint authoring form and answer-key export can be added later without changing the compiler IR boundary.
