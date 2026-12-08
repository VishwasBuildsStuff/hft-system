from .ast_nodes import Declaration, Exam, Section
from .diagnostics import Diagnostic

class Parser:
    def __init__(self, tokens): self.tokens, self.i, self.diagnostics = tokens, 0, []
    @property
    def current(self): return self.tokens[min(self.i, len(self.tokens)-1)]
    def take(self, kind=None):
        t = self.current
        if kind and t.kind != kind:
            self.diagnostics.append(Diagnostic("S001", "ERROR", f"Expected {kind}, found {t.kind}.", t.line, t.column, f"Add {kind.lower()} here."))
            if t.kind != "EOF": self.i += 1
            return t
        self.i += 1; return t
    def parse(self):
        if self.current.kind != "EXAM":
            self.diagnostics.append(Diagnostic("S002", "ERROR", "Blueprint must begin with EXAM.", self.current.line, self.current.column)); return None
        start = self.take("EXAM"); title = self.take("STRING").value; self.take("LBRACE")
        exam = Exam(title, line=start.line, column=start.column)
        while self.current.kind not in ("RBRACE", "EOF"):
            if self.current.kind == "SECTION": exam.sections.append(self.section())
            elif self.current.kind in ("SUBJECT", "COURSE_CODE", "DURATION", "TOTAL_MARKS"):
                exam.declarations.append(self.declaration())
            else:
                t=self.current; self.diagnostics.append(Diagnostic("S003", "ERROR", f"Unexpected {t.value or t.kind} in exam body.", t.line, t.column)); self.i += 1
        self.take("RBRACE")
        if self.current.kind != "EOF": self.diagnostics.append(Diagnostic("S004", "ERROR", "Unexpected content after exam declaration.", self.current.line, self.current.column))
        return exam
    def section(self):
        st=self.take("SECTION"); name=self.take("IDENTIFIER").value; self.take("LBRACE"); sec=Section(name, line=st.line, column=st.column)
        allowed=("QUESTIONS","MARKS","TYPE","DIFFICULTY","UNIT","CO","COMPULSORY","OPTIONAL","INTERNAL_CHOICE")
        while self.current.kind not in ("RBRACE","EOF"):
            if self.current.kind in allowed: sec.declarations.append(self.declaration())
            else:
                t=self.current; self.diagnostics.append(Diagnostic("S005","ERROR",f"Unexpected {t.value or t.kind} in section {name}.",t.line,t.column)); self.i += 1
        self.take("RBRACE"); return sec
    def declaration(self):
        key=self.take(); value=True
        if key.kind in ("SUBJECT","COURSE_CODE"): value=self.take("STRING").value
        elif key.kind == "DURATION": value=self.take("INTEGER").value; self.take("MINUTES")
        elif key.kind in ("TOTAL_MARKS","QUESTIONS","MARKS"): value=self.take("INTEGER").value
        elif key.kind in ("TYPE","DIFFICULTY"): value=self.take().value.upper()
        elif key.kind in ("UNIT","CO"):
            value=[]
            while True:
                value.append(self.take("INTEGER").value)
                if self.current.kind != "COMMA": break
                self.take("COMMA")
        if self.current.kind == "SEMICOLON": self.take()
        else: self.diagnostics.append(Diagnostic("S006","ERROR","Missing semicolon.",self.current.line,self.current.column,"End this declaration with a semicolon."))
        return Declaration(key.kind, value, key.line, key.column)

def parse(tokens):
    p=Parser(tokens); ast=p.parse(); return ast,p.diagnostics
