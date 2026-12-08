from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

def now(): return datetime.now(timezone.utc)

class Blueprint(Base):
    __tablename__="blueprints"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(200))
    source_code: Mapped[str]=mapped_column(Text)
    subject: Mapped[str]=mapped_column(String(200),default="")
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    updated_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now,onupdate=now)
    papers: Mapped[list["GeneratedPaper"]]=relationship(back_populates="blueprint")

class Question(Base):
    __tablename__="questions"
    id: Mapped[int]=mapped_column(primary_key=True)
    question_text: Mapped[str]=mapped_column(Text)
    subject: Mapped[str]=mapped_column(String(200),index=True)
    unit: Mapped[int]=mapped_column(Integer,index=True)
    marks: Mapped[int]=mapped_column(Integer,index=True)
    difficulty: Mapped[str]=mapped_column(String(20),index=True)
    question_type: Mapped[str]=mapped_column(String(30),index=True)
    course_outcome: Mapped[int]=mapped_column(Integer,index=True)
    topic: Mapped[str]=mapped_column(String(200),default="")
    answer: Mapped[str]=mapped_column(Text,default="")
    explanation: Mapped[str]=mapped_column(Text,default="")

class GeneratedPaper(Base):
    __tablename__="generated_papers"
    id: Mapped[int]=mapped_column(primary_key=True)
    title: Mapped[str]=mapped_column(String(200))
    course_code: Mapped[str]=mapped_column(String(40),default="")
    blueprint_id: Mapped[int]=mapped_column(ForeignKey("blueprints.id"))
    total_marks: Mapped[int]=mapped_column(Integer)
    duration_minutes: Mapped[int]=mapped_column(Integer)
    random_seed: Mapped[int]=mapped_column(Integer)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    blueprint: Mapped[Blueprint]=relationship(back_populates="papers")
    questions: Mapped[list["GeneratedQuestion"]]=relationship(back_populates="paper",cascade="all, delete-orphan",order_by="GeneratedQuestion.id")

class GeneratedQuestion(Base):
    __tablename__="generated_questions"
    id: Mapped[int]=mapped_column(primary_key=True)
    paper_id: Mapped[int]=mapped_column(ForeignKey("generated_papers.id"))
    question_id: Mapped[int]=mapped_column(ForeignKey("questions.id"))
    section: Mapped[str]=mapped_column(String(100))
    question_number: Mapped[int]=mapped_column(Integer)
    marks: Mapped[int]=mapped_column(Integer)
    choice_group: Mapped[str]=mapped_column(String(100),nullable=True)
    choice_label: Mapped[str]=mapped_column(String(20),nullable=True)
    question: Mapped[Question]=relationship()
    paper: Mapped[GeneratedPaper]=relationship(back_populates="questions")

class CompilationRecord(Base):
    __tablename__="compilation_records"
    id: Mapped[int]=mapped_column(primary_key=True)
    blueprint_id: Mapped[int]=mapped_column(ForeignKey("blueprints.id"),nullable=True)
    source_code: Mapped[str]=mapped_column(Text)
    success: Mapped[bool]=mapped_column(Boolean)
    diagnostics: Mapped[list]=mapped_column(JSON,default=list)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
