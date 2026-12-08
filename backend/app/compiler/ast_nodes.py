from dataclasses import dataclass, field

@dataclass
class Declaration:
    name: str
    value: object
    line: int
    column: int

@dataclass
class Section:
    name: str
    declarations: list[Declaration] = field(default_factory=list)
    line: int = 1
    column: int = 1

@dataclass
class Exam:
    title: str
    declarations: list[Declaration] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)
    line: int = 1
    column: int = 1

    def to_dict(self):
        return {"node":"Exam", "title":self.title, "declarations":[{"node":d.name.title().replace("_", ""), "value":d.value} for d in self.declarations], "sections":[{"node":"Section", "name":s.name, "declarations":[{"node":d.name.title().replace("_", ""), "value":d.value} for d in s.declarations]} for s in self.sections]}
