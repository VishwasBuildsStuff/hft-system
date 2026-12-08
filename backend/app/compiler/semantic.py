from .diagnostics import Diagnostic

def analyze(ast):
    diagnostics=[]
    if ast is None: return None, diagnostics
    if not ast.title.strip(): diagnostics.append(Diagnostic("E104","ERROR","Exam title cannot be empty.",ast.line,ast.column,"Add a title inside the EXAM string."))
    meta={}
    for d in ast.declarations:
        if d.name in meta: diagnostics.append(Diagnostic("E001","ERROR",f"Duplicate {d.name} declaration.",d.line,d.column))
        meta[d.name]=d.value
    for key in ("SUBJECT","TOTAL_MARKS","DURATION"):
        if key not in meta: diagnostics.append(Diagnostic("E101","ERROR",f"Missing required {key} declaration.",ast.line,ast.column,f"Add {key} to the exam body."))
    for key in ("TOTAL_MARKS","DURATION"):
        if key in meta and int(meta[key]) <= 0: diagnostics.append(Diagnostic("E102","ERROR",f"{key} must be positive.",ast.line,ast.column))
    if not ast.sections: diagnostics.append(Diagnostic("E103","ERROR","Exam must contain at least one section.",ast.line,ast.column))
    names=set(); sections=[]; total=0; difficulties=set()
    for sec in ast.sections:
        if sec.name.casefold() in names: diagnostics.append(Diagnostic("E201","ERROR",f"Duplicate section name {sec.name}.",sec.line,sec.column))
        names.add(sec.name.casefold()); fields={}
        for d in sec.declarations:
            if d.name in fields: diagnostics.append(Diagnostic("E202","ERROR",f"Duplicate {d.name} declaration in section {sec.name}.",d.line,d.column))
            fields[d.name]=d
        for key in ("QUESTIONS","MARKS","TYPE","DIFFICULTY"):
            if key not in fields: diagnostics.append(Diagnostic("E203","ERROR",f"Section {sec.name} is missing {key}.",sec.line,sec.column))
        q=int(fields["QUESTIONS"].value) if "QUESTIONS" in fields else 0
        marks=int(fields["MARKS"].value) if "MARKS" in fields else 0
        if q <= 0: diagnostics.append(Diagnostic("E204","ERROR",f"Section {sec.name} question count must be positive.",sec.line,sec.column))
        if marks <= 0: diagnostics.append(Diagnostic("E205","ERROR",f"Section {sec.name} marks must be positive.",sec.line,sec.column))
        typ=str(fields.get("TYPE").value if fields.get("TYPE") else "").upper()
        diff=str(fields.get("DIFFICULTY").value if fields.get("DIFFICULTY") else "").upper()
        if typ not in {"SHORT","DESCRIPTIVE","LONG","MCQ"}: diagnostics.append(Diagnostic("E206","ERROR",f"Invalid question type {typ!r} in section {sec.name}.",sec.line,sec.column))
        if diff not in {"EASY","MEDIUM","HARD"}: diagnostics.append(Diagnostic("E207","ERROR",f"Invalid difficulty {diff!r} in section {sec.name}.",sec.line,sec.column))
        difficulties.add(diff)
        units=[int(x) for x in fields.get("UNIT").value] if fields.get("UNIT") else []
        cos=[int(x) for x in fields.get("CO").value] if fields.get("CO") else []
        if any(u < 1 or u > 20 for u in units): diagnostics.append(Diagnostic("E208","ERROR",f"Section {sec.name} has invalid unit; units must be 1–20.",sec.line,sec.column))
        if any(co < 1 or co > 20 for co in cos): diagnostics.append(Diagnostic("E209","ERROR",f"Section {sec.name} has invalid course outcome; COs must be 1–20.",sec.line,sec.column))
        internal="INTERNAL_CHOICE" in fields
        if internal and q < 1: diagnostics.append(Diagnostic("E210","ERROR","Internal choice requires at least one question slot.",sec.line,sec.column))
        if "COMPULSORY" in fields and "OPTIONAL" in fields: diagnostics.append(Diagnostic("E210","ERROR",f"Section {sec.name} cannot be both COMPULSORY and OPTIONAL.",sec.line,sec.column))
        total += q*marks
        compulsory="COMPULSORY" in fields
        sections.append({"name":sec.name,"question_count":q,"marks_per_question":marks,"question_type":typ,"difficulty":diff,"units":units,"course_outcomes":cos,"compulsory":compulsory,"optional":"OPTIONAL" in fields,"internal_choice":internal,"question_slots":[{"slot":i+1,"marks":marks,"difficulty":diff,"question_type":typ,"units":units,"course_outcomes":cos,"compulsory":compulsory,"internal_choice":internal} for i in range(max(0,q))],"theoretical_marks":q*marks})
    if "TOTAL_MARKS" in meta and total != int(meta["TOTAL_MARKS"]): diagnostics.append(Diagnostic("E211","ERROR",f"Section totals add up to {total}, but TOTAL_MARKS is {meta['TOTAL_MARKS']}.",ast.line,ast.column,"Adjust section counts or marks to match the exam total."))
    if "HARD" not in difficulties: diagnostics.append(Diagnostic("W101","WARNING","Blueprint contains no HARD difficulty questions.",ast.line,ast.column))
    ir={"title":ast.title,"subject":meta.get("SUBJECT",""),"course_code":meta.get("COURSE_CODE",""),"duration_minutes":int(meta.get("DURATION",0)),"total_marks":int(meta.get("TOTAL_MARKS",0)),"sections":sections,"expected_total_marks":total}
    return ir,diagnostics
