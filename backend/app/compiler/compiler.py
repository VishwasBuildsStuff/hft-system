from .lexer import lex
from .parser import parse
from .semantic import analyze

def compile_source(source: str):
    tokens, lexical = lex(source)
    ast, syntax = parse(tokens)
    ir, semantic = analyze(ast) if not lexical and not syntax else (None, [])
    diagnostics=lexical+syntax+semantic
    return {"success":not any(d.severity=="ERROR" for d in diagnostics),"tokens":[{"type":t.kind,"value":t.value,"line":t.line,"column":t.column} for t in tokens if t.kind!="EOF"],"ast":ast.to_dict() if ast else None,"ir":ir,"diagnostics":[d.to_dict() for d in diagnostics]}
