from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from .database import Base, engine, get_db
from .models import Blueprint, Question, GeneratedPaper, GeneratedQuestion, CompilationRecord
from .schemas import BlueprintIn, QuestionIn, CompileIn, GenerateIn
from .compiler import compile_source, generate_paper
from .pdf import render_pdf

app=FastAPI(title="ExamForge API",version="1.0.0",description="Question Paper Blueprint Compiler API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"https?://(?:localhost|127\.0\.0\.1|\[::1\])(?::\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SAMPLE='''EXAM "TOC Internal Assessment 2" {\n    SUBJECT "Theory of Computation";\n    COURSE_CODE "CS402";\n    DURATION 90 MINUTES;\n    TOTAL_MARKS 40;\n\n    SECTION A {\n        QUESTIONS 5;\n        MARKS 2;\n        TYPE SHORT;\n        DIFFICULTY EASY;\n        UNIT 1, 2, 3, 4, 5;\n        COMPULSORY;\n    }\n    SECTION B {\n        QUESTIONS 4;\n        MARKS 5;\n        TYPE DESCRIPTIVE;\n        DIFFICULTY MEDIUM;\n        UNIT 1, 2, 3, 4, 5;\n        COMPULSORY;\n    }\n    SECTION C {\n        QUESTIONS 2;\n        MARKS 5;\n        TYPE LONG;\n        DIFFICULTY HARD;\n        UNIT 1, 2, 3, 4, 5;\n        INTERNAL_CHOICE;\n    }\n}'''

SAMPLE_QUESTIONS=[
 ("Define a deterministic finite automaton and name its five components.",1,2,"EASY","SHORT",1,"DFA"),
 ("What is the purpose of an accepting state in a finite automaton?",1,2,"EASY","SHORT",1,"DFA"),
 ("State the difference between a string and a language over an alphabet.",1,2,"EASY","SHORT",1,"Formal languages"),
 ("What does the Kleene star of a language represent?",2,2,"EASY","SHORT",2,"Regular expressions"),
 ("Give one regular expression for binary strings ending in 01.",2,2,"EASY","SHORT",2,"Regular expressions"),
 ("State the closure property of regular languages under union.",2,2,"EASY","SHORT",2,"Regular languages"),
 ("Define a context-free grammar by listing its four components.",3,2,"EASY","SHORT",3,"CFG"),
 ("What is a sentential form in a context-free grammar?",3,2,"EASY","SHORT",3,"CFG"),
 ("Name the stack operations used by a pushdown automaton.",4,2,"EASY","SHORT",4,"PDA"),
 ("State the pumping lemma condition for a regular language.",4,2,"EASY","SHORT",4,"Pumping lemma"),
 ("Define a Turing machine configuration.",5,2,"EASY","SHORT",5,"Turing machines"),
 ("Distinguish a decider from a recognizer.",5,2,"EASY","SHORT",5,"Decidability"),
 ("Construct a DFA over {0,1} that accepts strings with an even number of 0s, explaining its states and transitions.",1,5,"MEDIUM","DESCRIPTIVE",1,"DFA construction"),
 ("Convert the regular expression (0|1)*01 into an NFA using Thompson construction and show the transitions.",2,5,"MEDIUM","DESCRIPTIVE",2,"Thompson construction"),
 ("For the grammar S → aSb | ε, describe the generated language and derive the string aabb.",3,5,"MEDIUM","DESCRIPTIVE",3,"CFG derivation"),
 ("Design a pushdown automaton for the language {aⁿbⁿ | n ≥ 0} and explain its stack behavior.",4,5,"MEDIUM","DESCRIPTIVE",4,"PDA design"),
 ("Apply the pumping lemma to show that {0ⁿ1ⁿ | n ≥ 0} is not regular.",4,5,"MEDIUM","DESCRIPTIVE",4,"Pumping lemma"),
 ("Minimize a DFA with states {A,B,C,D}, start A, final {D}, and transitions A:0→B,1→C; B:0→A,1→D; C:0→D,1→A; D:0→C,1→B. Show equivalent state classes.",1,5,"MEDIUM","DESCRIPTIVE",1,"DFA minimisation"),
 ("Build a DFA for binary strings whose numeric value is divisible by three and justify the transition function.",2,5,"MEDIUM","DESCRIPTIVE",2,"DFA construction"),
 ("Prove that regular languages are closed under complement using a complete DFA construction.",2,5,"MEDIUM","DESCRIPTIVE",2,"Regular languages"),
 ("Give a CFG for palindromes over {0,1} and explain why it generates exactly those strings.",3,5,"MEDIUM","DESCRIPTIVE",3,"CFG"),
 ("Prove that the language {aⁿbⁿ | n ≥ 0} is not regular using the pumping lemma.",1,5,"HARD","LONG",1,"Pumping lemma"),
 ("Construct a single-tape Turing machine that decides {0ⁿ1ⁿ | n ≥ 0}; explain its marking strategy and halting cases.",5,5,"HARD","LONG",5,"Turing machines"),
 ("Use the Myhill–Nerode theorem to prove that the language of binary strings with equally many 0s and 1s is not regular.",2,5,"HARD","LONG",2,"Myhill–Nerode"),
 ("Show that the halting problem is undecidable by a diagonalization argument.",5,5,"HARD","LONG",5,"Undecidability"),
 ("Design a PDA for balanced parentheses and justify acceptance by empty stack.",4,5,"HARD","LONG",4,"PDA design"),
 ("Show that context-free languages are not closed under intersection using a counterexample.",3,5,"HARD","LONG",3,"Context-free languages"),
]

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db=next(get_db())
    try:
        if db.query(Question).count()==0:
            for text,unit,marks,diff,typ,co,topic in SAMPLE_QUESTIONS:
                db.add(Question(question_text=text,subject="Theory of Computation",unit=unit,marks=marks,difficulty=diff,question_type=typ,course_outcome=co,topic=topic))
            db.commit()
        if db.query(Blueprint).count()==0:
            db.add(Blueprint(name="TOC Internal Assessment 2",source_code=SAMPLE,subject="Theory of Computation")); db.commit()
    finally: db.close()

@app.get("/api/health")
def health(): return {"status":"ok","service":"ExamForge API"}

@app.get("/")
def root():
    return {"service":"ExamForge API", "status":"ok", "docs":"/docs", "api_prefix":"/api"}

def blueprint_out(b): return {"id":b.id,"name":b.name,"source_code":b.source_code,"subject":b.subject,"created_at":b.created_at,"updated_at":b.updated_at}
def question_out(q): return {k:getattr(q,k) for k in ("id","question_text","subject","unit","marks","difficulty","question_type","course_outcome","topic","answer","explanation")}
def paper_out(p):
    return {"id":p.id,"title":p.title,"subject":p.blueprint.subject,"course_code":p.course_code,"blueprint_id":p.blueprint_id,"total_marks":p.total_marks,"duration_minutes":p.duration_minutes,"seed":p.random_seed,"created_at":p.created_at,"questions":[{"id":g.id,"question_id":g.question_id,"text":g.question.question_text,"section":g.section,"number":g.question_number,"marks":g.marks,"choice_group":g.choice_group,"choice_label":g.choice_label,"unit":g.question.unit,"difficulty":g.question.difficulty,"question_type":g.question.question_type} for g in p.questions]}

@app.get("/api/blueprints")
def list_blueprints(db:Session=Depends(get_db)): return [blueprint_out(x) for x in db.query(Blueprint).order_by(Blueprint.updated_at.desc()).all()]
@app.post("/api/blueprints",status_code=201)
def create_blueprint(data:BlueprintIn,db:Session=Depends(get_db)):
    result=compile_source(data.source_code); subject=(result.get("ir") or {}).get("subject","")
    b=Blueprint(name=data.name,source_code=data.source_code,subject=subject); db.add(b); db.commit(); db.refresh(b); return blueprint_out(b)
@app.get("/api/blueprints/{blueprint_id}")
def get_blueprint(blueprint_id:int,db:Session=Depends(get_db)):
    b=db.get(Blueprint,blueprint_id)
    if not b: raise HTTPException(404,"Blueprint not found")
    return blueprint_out(b)
@app.put("/api/blueprints/{blueprint_id}")
def update_blueprint(blueprint_id:int,data:BlueprintIn,db:Session=Depends(get_db)):
    b=db.get(Blueprint,blueprint_id)
    if not b: raise HTTPException(404,"Blueprint not found")
    b.name=data.name; b.source_code=data.source_code; b.subject=(compile_source(data.source_code).get("ir") or {}).get("subject",""); db.commit(); db.refresh(b); return blueprint_out(b)
@app.delete("/api/blueprints/{blueprint_id}",status_code=204)
def delete_blueprint(blueprint_id:int,db:Session=Depends(get_db)):
    b=db.get(Blueprint,blueprint_id)
    if not b: raise HTTPException(404,"Blueprint not found")
    if db.query(GeneratedPaper).filter_by(blueprint_id=b.id).first(): raise HTTPException(409,"Blueprint is referenced by a generated paper and cannot be deleted")
    db.delete(b); db.commit(); return Response(status_code=204)

@app.post("/api/compiler/compile")
def compile_blueprint(data:CompileIn,db:Session=Depends(get_db)):
    if data.blueprint_id and not db.get(Blueprint,data.blueprint_id): raise HTTPException(404,"Blueprint not found")
    result=compile_source(data.source_code); db.add(CompilationRecord(blueprint_id=data.blueprint_id,source_code=data.source_code,success=result["success"],diagnostics=result["diagnostics"])); db.commit(); return result
@app.post("/api/compiler/validate")
def validate_blueprint(data:CompileIn): return compile_source(data.source_code)
@app.get("/api/compilations")
def list_compilations(db:Session=Depends(get_db)):
    return [{"id":x.id,"blueprint_id":x.blueprint_id,"success":x.success,"created_at":x.created_at,"diagnostics":x.diagnostics} for x in db.query(CompilationRecord).order_by(CompilationRecord.created_at.desc()).limit(12).all()]
@app.post("/api/compiler/generate")
def generate(data:GenerateIn,db:Session=Depends(get_db)):
    result=compile_source(data.source_code)
    if not result["success"]: raise HTTPException(422,{"message":"Blueprint has compiler errors.","diagnostics":result["diagnostics"]})
    blueprint=db.get(Blueprint,data.blueprint_id) if data.blueprint_id else None
    if data.blueprint_id and blueprint is None: raise HTTPException(404,"Blueprint not found")
    if blueprint is None:
        title=result["ir"]["title"]; blueprint=db.query(Blueprint).filter(Blueprint.name==title).first()
        if blueprint is None: blueprint=Blueprint(name=title,source_code=data.source_code,subject=result["ir"]["subject"]); db.add(blueprint); db.flush()
    questions=db.query(Question).order_by(Question.id).all(); paper,error=generate_paper(result["ir"],questions,data.seed)
    if error: raise HTTPException(422,error)
    p=GeneratedPaper(title=paper["title"],course_code=paper["course_code"],blueprint_id=blueprint.id,total_marks=paper["total_marks"],duration_minutes=paper["duration_minutes"],random_seed=data.seed); db.add(p); db.flush()
    for item in paper["questions"]:
        db.add(GeneratedQuestion(paper_id=p.id,question_id=item["question_id"],section=item["section"],question_number=item["number"],marks=item["marks"],choice_group=item["choice_group"],choice_label=item["choice_label"]))
    db.commit(); p=db.query(GeneratedPaper).options(joinedload(GeneratedPaper.blueprint),joinedload(GeneratedPaper.questions).joinedload(GeneratedQuestion.question)).filter(GeneratedPaper.id==p.id).first(); return paper_out(p)

@app.get("/api/questions")
def list_questions(search:str|None=None,unit:int|None=None,difficulty:str|None=None,marks:int|None=None,question_type:str|None=None,course_outcome:int|None=None,db:Session=Depends(get_db)):
    q=db.query(Question)
    if search: q=q.filter(or_(Question.question_text.ilike(f"%{search}%"),Question.topic.ilike(f"%{search}%")))
    if unit: q=q.filter(Question.unit==unit)
    if difficulty: q=q.filter(Question.difficulty==difficulty.upper())
    if marks: q=q.filter(Question.marks==marks)
    if question_type: q=q.filter(Question.question_type==question_type.upper())
    if course_outcome: q=q.filter(Question.course_outcome==course_outcome)
    return [question_out(x) for x in q.order_by(Question.unit,Question.id).all()]
@app.post("/api/questions",status_code=201)
def create_question(data:QuestionIn,db:Session=Depends(get_db)):
    if data.difficulty.upper() not in {"EASY","MEDIUM","HARD"}: raise HTTPException(422,"Invalid difficulty")
    if data.question_type.upper() not in {"SHORT","DESCRIPTIVE","LONG","MCQ"}: raise HTTPException(422,"Invalid question type")
    values=data.model_dump(); values["difficulty"]=data.difficulty.upper(); values["question_type"]=data.question_type.upper()
    q=Question(**values); db.add(q); db.commit(); db.refresh(q); return question_out(q)
@app.get("/api/questions/{question_id}")
def get_question(question_id:int,db:Session=Depends(get_db)):
    q=db.get(Question,question_id)
    if not q: raise HTTPException(404,"Question not found")
    return question_out(q)
@app.put("/api/questions/{question_id}")
def update_question(question_id:int,data:QuestionIn,db:Session=Depends(get_db)):
    q=db.get(Question,question_id)
    if not q: raise HTTPException(404,"Question not found")
    if data.difficulty.upper() not in {"EASY","MEDIUM","HARD"}: raise HTTPException(422,"Invalid difficulty")
    if data.question_type.upper() not in {"SHORT","DESCRIPTIVE","LONG","MCQ"}: raise HTTPException(422,"Invalid question type")
    for k,v in data.model_dump().items(): setattr(q,k,v.upper() if k in ("difficulty","question_type") else v)
    db.commit(); db.refresh(q); return question_out(q)
@app.delete("/api/questions/{question_id}",status_code=204)
def delete_question(question_id:int,db:Session=Depends(get_db)):
    q=db.get(Question,question_id)
    if not q: raise HTTPException(404,"Question not found")
    if db.query(GeneratedQuestion).filter_by(question_id=q.id).first(): raise HTTPException(409,"Question is referenced by a generated paper and cannot be deleted")
    db.delete(q); db.commit(); return Response(status_code=204)

@app.get("/api/papers")
def list_papers(db:Session=Depends(get_db)):
    return [{"id":p.id,"title":p.title,"subject":p.blueprint.subject,"blueprint_id":p.blueprint_id,"total_marks":p.total_marks,"duration_minutes":p.duration_minutes,"seed":p.random_seed,"created_at":p.created_at} for p in db.query(GeneratedPaper).options(joinedload(GeneratedPaper.blueprint)).order_by(GeneratedPaper.created_at.desc()).all()]
@app.get("/api/papers/{paper_id}")
def get_paper(paper_id:int,db:Session=Depends(get_db)):
    p=db.query(GeneratedPaper).options(joinedload(GeneratedPaper.blueprint),joinedload(GeneratedPaper.questions).joinedload(GeneratedQuestion.question)).filter(GeneratedPaper.id==paper_id).first()
    if not p: raise HTTPException(404,"Paper not found")
    return paper_out(p)
@app.delete("/api/papers/{paper_id}",status_code=204)
def delete_paper(paper_id:int,db:Session=Depends(get_db)):
    p=db.get(GeneratedPaper,paper_id)
    if not p: raise HTTPException(404,"Paper not found")
    db.delete(p); db.commit(); return Response(status_code=204)
@app.get("/api/papers/{paper_id}/pdf")
def paper_pdf(paper_id:int,db:Session=Depends(get_db)):
    p=db.query(GeneratedPaper).options(joinedload(GeneratedPaper.blueprint),joinedload(GeneratedPaper.questions).joinedload(GeneratedQuestion.question)).filter(GeneratedPaper.id==paper_id).first()
    if not p: raise HTTPException(404,"Paper not found")
    return Response(render_pdf(p),media_type="application/pdf",headers={"Content-Disposition":f'attachment; filename="examforge-paper-{p.id}.pdf"'})
