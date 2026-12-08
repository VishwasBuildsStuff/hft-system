# ExamForge Blueprint Language (EBL)

EBL keywords and enum values are case-insensitive. Whitespace and `//` line comments are ignored. Strings use double quotes; supported escapes are `\\`, `\"`, `\n`, and `\t`. Every declaration ends in a semicolon. Sections may appear among exam metadata declarations.

```ebnf
exam          = "EXAM", string, "{", { exam_item }, "}" ;
exam_item     = metadata | section ;
metadata      = "SUBJECT", string, ";"
              | "COURSE_CODE", string, ";"
              | "DURATION", integer, "MINUTES", ";"
              | "TOTAL_MARKS", integer, ";" ;
section       = "SECTION", identifier, "{", { section_item }, "}" ;
section_item  = "QUESTIONS", integer, ";"
              | "MARKS", integer, ";"
              | "TYPE", type, ";"
              | "DIFFICULTY", difficulty, ";"
              | ("UNIT" | "CO"), integer, { ",", integer }, ";"
              | ("COMPULSORY" | "OPTIONAL" | "INTERNAL_CHOICE"), ";" ;
type          = "SHORT" | "DESCRIPTIVE" | "LONG" | "MCQ" ;
difficulty    = "EASY" | "MEDIUM" | "HARD" ;
string        = '"', { character }, '"' ;
integer       = [ "-" ], digit, { digit } ;
identifier    = letter, { letter | digit | "_" } ;
```

The grammar permits declarations in any order, while semantic analysis requires `SUBJECT`, `TOTAL_MARKS`, and `DURATION`, and requires each section to specify question count, marks, type, and difficulty. `CO` denotes a course outcome number. Internal choice creates two printed alternatives for each counted slot; the student chooses one, so it does not increase the theoretical maximum marks.
