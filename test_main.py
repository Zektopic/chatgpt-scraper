import pytest
from fastapi.testclient import TestClient
from main import app, session_store

client = TestClient(app)

@pytest.fixture(autouse=True)
def run_around_tests():
    # Clear session store before each test
    session_store.clear()
    yield
    # Clear session store after each test
    session_store.clear()

def test_signin():
    response = client.post("/signin")
    assert response.status_code == 200
    assert response.json() == {"status": "success", "message": "User signed in successfully."}
    assert 'user_session' in session_store

def test_chat_not_signed_in():
    response = client.post("/chat?query=hello")
    assert response.status_code == 401
    assert response.json() == {"detail": "User not signed in."}

def test_chat_success():
    # Sign in first
    client.post("/signin")

    response = client.post("/chat?query=hello")
    assert response.status_code == 200
    assert response.json() == {"query": "hello", "response": "Response for query 'hello'"}

def test_chat_query_too_long():
    # Sign in first
    client.post("/signin")

    # Create a query longer than 2000 characters
    long_query = "a" * 2001

    response = client.post(f"/chat?query={long_query}")

    # FastAPI's Query validation failure results in a 422 Unprocessable Entity
    assert response.status_code == 422
    error_detail = response.json()["detail"][0]
    assert error_detail["type"] == "string_too_long"
    assert error_detail["loc"] == ["query", "query"]
