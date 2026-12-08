from app.compiler.compiler import compile_source
from app.compiler.generator import generate_paper

VALID='''EXAM "TOC Assessment" {
SUBJECT "Theory of Computation";
COURSE_CODE "CS402";
DURATION 90 MINUTES;
TOTAL_MARKS 4;
SECTION A { QUESTIONS 2; MARKS 2; TYPE SHORT; DIFFICULTY EASY; UNIT 1; COMPULSORY; }
}'''

def test_valid_blueprint_has_tokens_ast_and_ir():
    result=compile_source(VALID)
    assert result["success"]
    assert result["ast"]["node"]=="Exam"
    assert result["ir"]["expected_total_marks"]==4
    assert result["tokens"]

def test_invalid_character_reports_lexical_diagnostic():
    result=compile_source(VALID.replace("SUBJECT", "SUBJECT @"))
    assert not result["success"]
    assert any(d["code"]=="L001" for d in result["diagnostics"])

def test_missing_semicolon_reports_syntax_diagnostic():
    result=compile_source(VALID.replace('SUBJECT "Theory of Computation";', 'SUBJECT "Theory of Computation"'))
    assert not result["success"]
    assert any(d["code"]=="S006" for d in result["diagnostics"])

def test_missing_brace_reports_syntax_diagnostic():
    result=compile_source(VALID[:-1])
    assert not result["success"]
    assert any(d["code"]=="S001" for d in result["diagnostics"])

def test_missing_required_declaration_is_semantic_error():
    result=compile_source(VALID.replace('SUBJECT "Theory of Computation";\n',''))
    assert any(d["code"]=="E101" and "SUBJECT" in d["message"] for d in result["diagnostics"])

def test_total_mismatch_and_duplicate_section_are_reported():
    source=VALID.replace('TOTAL_MARKS 4','TOTAL_MARKS 6')+ '\n'
    source=source[:-2]+' SECTION A { QUESTIONS 1; MARKS 1; TYPE SHORT; DIFFICULTY EASY; } }'
    result=compile_source(source)
    codes={d["code"] for d in result["diagnostics"]}
    assert "E201" in codes and "E211" in codes

def test_invalid_difficulty_and_unit_are_reported():
    result=compile_source(VALID.replace('DIFFICULTY EASY','DIFFICULTY EXPERT').replace('UNIT 1','UNIT 0'))
    codes={d["code"] for d in result["diagnostics"]}
    assert "E207" in codes and "E208" in codes

def test_negative_marks_are_semantic_error():
    result=compile_source(VALID.replace('MARKS 2','MARKS -2'))
    assert any(d["code"]=="E205" for d in result["diagnostics"])

def test_empty_section_and_conflicting_choice_flags_are_errors():
    source=VALID.replace('QUESTIONS 2; MARKS 2;', 'QUESTIONS 0; MARKS 0; OPTIONAL; COMPULSORY; INTERNAL_CHOICE;')
    result=compile_source(source)
    assert not result["success"]
    assert any(d["code"] in ("E204","E205") for d in result["diagnostics"])

class Q:
    def __init__(self,i,unit=1):
        self.id=i;self.subject="Theory of Computation";self.marks=2;self.question_type="SHORT";self.difficulty="EASY";self.unit=unit;self.course_outcome=1;self.question_text=f"Question {i}"

def test_generation_respects_constraints_and_seed():
    ir=compile_source(VALID)["ir"]; bank=[Q(i) for i in range(1,8)]
    first,error=generate_paper(ir,bank,7); second,_=generate_paper(ir,bank,7)
    assert error is None
    assert [q["question_id"] for q in first["questions"]]==[q["question_id"] for q in second["questions"]]
    assert len({q["question_id"] for q in first["questions"]})==2

def test_generation_fails_with_unit_specific_shortage():
    ir=compile_source(VALID.replace('UNIT 1','UNIT 2'))["ir"]
    paper,error=generate_paper(ir,[Q(1,unit=1)],1)
    assert paper is None and error["shortages"][0]["units"]==[2]

def test_internal_choice_requires_two_distinct_questions_per_slot():
    source=VALID.replace('UNIT 1; COMPULSORY;', 'UNIT 1; INTERNAL_CHOICE;')
    ir=compile_source(source)["ir"]
    paper,error=generate_paper(ir,[Q(i) for i in range(1,5)],4)
    assert error is None
    assert len(paper["questions"])==4
    assert len({item["question_id"] for item in paper["questions"]})==4
    assert len({item["choice_group"] for item in paper["questions"]})==2
    short,error=generate_paper(ir,[Q(i) for i in range(1,4)],4)
    assert short is None and error["shortages"][0]["required"]==4
