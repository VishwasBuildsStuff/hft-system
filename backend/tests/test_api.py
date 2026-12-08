from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import database, main
from app.main import app

@pytest.fixture
def client(tmp_path,monkeypatch):
    test_engine=create_engine(f"sqlite:///{tmp_path / 'test.db'}",connect_args={"check_same_thread":False})
    TestSession=sessionmaker(bind=test_engine,autoflush=False,autocommit=False)
    monkeypatch.setattr(main,"engine",test_engine)
    monkeypatch.setattr(database,"SessionLocal",TestSession)
    with TestClient(app) as test_client:
        yield test_client
    test_engine.dispose()

def test_health_and_seeded_crud_and_paper_export(client):
        assert client.get('/').json()["service"]=="ExamForge API"
        assert client.get('/api/health').status_code==200
        preflight=client.options('/api/compiler/compile',headers={"Origin":"http://localhost:5174","Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type"})
        assert preflight.status_code==200
        assert preflight.headers["access-control-allow-origin"]=="http://localhost:5174"
        blocked=client.options('/api/compiler/compile',headers={"Origin":"https://example.com","Access-Control-Request-Method":"POST"})
        assert blocked.status_code==400
        bank=client.get('/api/questions').json()
        assert len(bank)>=20
        blueprints=client.get('/api/blueprints').json()
        blueprint=blueprints[0]
        fetched=client.get('/api/blueprints/'+str(blueprint["id"]))
        assert fetched.status_code==200
        saved=client.post('/api/blueprints',json={"name":"API CRUD blueprint","source_code":blueprint["source_code"]})
        assert saved.status_code==201
        api_blueprint=saved.json()
        assert client.put('/api/blueprints/'+str(api_blueprint["id"]),json={"name":"API CRUD updated","source_code":blueprint["source_code"]}).status_code==200
        assert client.delete('/api/blueprints/'+str(api_blueprint["id"])).status_code==204
        created=client.post('/api/compiler/generate',json={"source_code":blueprint["source_code"],"blueprint_id":blueprint["id"],"seed":13})
        assert client.get('/api/compilations').status_code==200
        assert created.status_code==200,created.text
        paper=created.json(); assert paper["total_marks"]==40 and len(paper["questions"])==13
        assert client.get('/api/papers/'+str(paper["id"])).status_code==200
        pdf=client.get('/api/papers/'+str(paper["id"])+"/pdf")
        assert pdf.status_code==200 and pdf.headers["content-type"]=="application/pdf"
        question=client.post('/api/questions',json={"question_text":"Explain a finite automaton.","subject":"Theory of Computation","unit":1,"marks":2,"difficulty":"EASY","question_type":"SHORT","course_outcome":1})
        assert question.status_code==201
        assert client.put('/api/questions/'+str(question.json()["id"]),json={**question.json(),"topic":"automata"}).status_code==200
        assert client.delete('/api/questions/'+str(question.json()["id"])).status_code==204
