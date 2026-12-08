import random

def generate_paper(ir, questions, seed=42):
    rng=random.Random(seed); chosen=[]; used=set(); shortages=[]; qnum=1
    subject=ir["subject"].casefold()
    for section in ir["sections"]:
        def eligible(q):
            return (q.id not in used and q.subject.casefold()==subject and q.marks==section["marks_per_question"] and q.question_type.upper()==section["question_type"] and q.difficulty.upper()==section["difficulty"] and (not section["units"] or q.unit in section["units"]) and (not section["course_outcomes"] or q.course_outcome in section["course_outcomes"]))
        pool=[q for q in questions if eligible(q)]; rng.shuffle(pool)
        required=section["question_count"]*(2 if section["internal_choice"] else 1)
        if len(pool)<required:
            shortages.append({"section":section["name"],"required":required,"available":len(pool),"marks":section["marks_per_question"],"difficulty":section["difficulty"],"units":section["units"],"reason":"internal choice alternatives" if section["internal_choice"] else "question slots"})
            continue
        for slot in range(section["question_count"]):
            group=f"{section['name']}-{slot+1}" if section["internal_choice"] else None
            count=2 if section["internal_choice"] else 1
            for choice in range(count):
                q=pool.pop(); used.add(q.id)
                chosen.append({"question_id":q.id,"text":q.question_text,"section":section["name"],"number":qnum,"marks":section["marks_per_question"],"choice_group":group,"choice_label":"OR" if choice else None,"unit":q.unit,"difficulty":q.difficulty,"question_type":q.question_type})
            qnum+=1
    if shortages: return None,{"message":"Question bank does not satisfy the blueprint constraints.","shortages":shortages}
    return {"title":ir["title"],"subject":ir["subject"],"course_code":ir["course_code"],"duration_minutes":ir["duration_minutes"],"total_marks":ir["total_marks"],"seed":seed,"questions":chosen},None
