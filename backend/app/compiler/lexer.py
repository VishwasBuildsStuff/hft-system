from dataclasses import dataclass
from .diagnostics import Diagnostic

KEYWORDS = {"EXAM", "SUBJECT", "COURSE_CODE", "DURATION", "MINUTES", "TOTAL_MARKS", "SECTION", "QUESTIONS", "MARKS", "TYPE", "DIFFICULTY", "UNIT", "CO", "COMPULSORY", "OPTIONAL", "INTERNAL_CHOICE", "EASY", "MEDIUM", "HARD", "SHORT", "DESCRIPTIVE", "LONG", "MCQ"}

@dataclass
class Token:
    kind: str
    value: str
    line: int
    column: int

def lex(source: str):
    tokens, diagnostics = [], []
    i, line, col = 0, 1, 1
    while i < len(source):
        c = source[i]
        if c in " \t\r": i += 1; col += 1; continue
        if c == "\n": i += 1; line += 1; col = 1; continue
        if source.startswith("//", i):
            while i < len(source) and source[i] != "\n": i += 1; col += 1
            continue
        start_line, start_col = line, col
        if c == '"':
            i += 1; col += 1; chars = []
            while i < len(source) and source[i] != '"' and source[i] != "\n":
                if source[i] == "\\" and i + 1 < len(source):
                    i += 1; col += 1
                    chars.append({"n":"\n", "t":"\t", '"':'"', "\\":"\\"}.get(source[i], source[i]))
                else: chars.append(source[i])
                i += 1; col += 1
            if i >= len(source) or source[i] != '"':
                diagnostics.append(Diagnostic("L002", "ERROR", "Unterminated string literal.", start_line, start_col, "Close the string with a double quote."))
            else:
                i += 1; col += 1
                tokens.append(Token("STRING", "".join(chars), start_line, start_col))
            continue
        if c.isdigit() or (c == "-" and i + 1 < len(source) and source[i + 1].isdigit()):
            j = i
            if c == "-": i += 1; col += 1
            while i < len(source) and source[i].isdigit(): i += 1; col += 1
            tokens.append(Token("INTEGER", source[j:i], start_line, start_col)); continue
        if c.isalpha() or c == "_":
            j = i
            while i < len(source) and (source[i].isalnum() or source[i] == "_"): i += 1; col += 1
            word = source[j:i]; upper = word.upper()
            tokens.append(Token(upper if upper in KEYWORDS else "IDENTIFIER", word, start_line, start_col)); continue
        kinds = {"{":"LBRACE", "}":"RBRACE", ",":"COMMA", ";":"SEMICOLON"}
        if c in kinds: tokens.append(Token(kinds[c], c, line, col)); i += 1; col += 1; continue
        diagnostics.append(Diagnostic("L001", "ERROR", f"Invalid character {c!r}.", line, col, "Remove this character or quote it as text.")); i += 1; col += 1
    tokens.append(Token("EOF", "", line, col))
    return tokens, diagnostics
