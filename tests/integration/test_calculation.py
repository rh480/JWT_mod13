import pytest
import uuid
from fastapi.testclient import TestClient
from app.main import app

from app.models.calculation import (
    Calculation,
    Addition,
    Subtraction,
    Multiplication,
    Division,
)

# Helper function to create a dummy user_id for testing.
def dummy_user_id():
    return uuid.uuid4()

def test_addition_get_result():
    """
    Test that Addition.get_result returns the correct sum.
    """
    inputs = [10, 5, 3.5]
    addition = Addition(user_id=dummy_user_id(), inputs=inputs)
    result = addition.get_result()
    assert result == sum(inputs), f"Expected {sum(inputs)}, got {result}"

def test_subtraction_get_result():
    """
    Test that Subtraction.get_result returns the correct difference.
    """
    inputs = [20, 5, 3]
    subtraction = Subtraction(user_id=dummy_user_id(), inputs=inputs)
    # Expected: 20 - 5 - 3 = 12
    result = subtraction.get_result()
    assert result == 12, f"Expected 12, got {result}"

def test_multiplication_get_result():
    """
    Test that Multiplication.get_result returns the correct product.
    """
    inputs = [2, 3, 4]
    multiplication = Multiplication(user_id=dummy_user_id(), inputs=inputs)
    result = multiplication.get_result()
    assert result == 24, f"Expected 24, got {result}"

def test_division_get_result():
    """
    Test that Division.get_result returns the correct quotient.
    """
    inputs = [100, 2, 5]
    division = Division(user_id=dummy_user_id(), inputs=inputs)
    # Expected: 100 / 2 / 5 = 10
    result = division.get_result()
    assert result == 10, f"Expected 10, got {result}"

def test_division_by_zero():
    """
    Test that Division.get_result raises ValueError when dividing by zero.
    """
    inputs = [50, 0, 5]
    division = Division(user_id=dummy_user_id(), inputs=inputs)
    with pytest.raises(ValueError, match="Cannot divide by zero."):
        division.get_result()

def test_calculation_factory_addition():
    """
    Test the Calculation.create factory method for addition.
    """
    inputs = [1, 2, 3]
    calc = Calculation.create(
        calculation_type='addition',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Check that the returned instance is an Addition.
    assert isinstance(calc, Addition), "Factory did not return an Addition instance."
    assert calc.get_result() == sum(inputs), "Incorrect addition result."

def test_calculation_factory_subtraction():
    """
    Test the Calculation.create factory method for subtraction.
    """
    inputs = [10, 4]
    calc = Calculation.create(
        calculation_type='subtraction',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 10 - 4 = 6
    assert isinstance(calc, Subtraction), "Factory did not return a Subtraction instance."
    assert calc.get_result() == 6, "Incorrect subtraction result."

def test_calculation_factory_multiplication():
    """
    Test the Calculation.create factory method for multiplication.
    """
    inputs = [3, 4, 2]
    calc = Calculation.create(
        calculation_type='multiplication',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 3 * 4 * 2 = 24
    assert isinstance(calc, Multiplication), "Factory did not return a Multiplication instance."
    assert calc.get_result() == 24, "Incorrect multiplication result."

def test_calculation_factory_division():
    """
    Test the Calculation.create factory method for division.
    """
    inputs = [100, 2, 5]
    calc = Calculation.create(
        calculation_type='division',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 100 / 2 / 5 = 10
    assert isinstance(calc, Division), "Factory did not return a Division instance."
    assert calc.get_result() == 10, "Incorrect division result."

def test_calculation_factory_invalid_type():
    """
    Test that Calculation.create raises a ValueError for an unsupported calculation type.
    """
    with pytest.raises(ValueError, match="Unsupported calculation type"):
        Calculation.create(
            calculation_type='modulus',  # unsupported type
            user_id=dummy_user_id(),
            inputs=[10, 3],
        )

def test_invalid_inputs_for_addition():
    """
    Test that providing non-list inputs to Addition.get_result raises a ValueError.
    """
    addition = Addition(user_id=dummy_user_id(), inputs="not-a-list")
    with pytest.raises(ValueError, match="Inputs must be a list of numbers."):
        addition.get_result()

def test_invalid_inputs_for_subtraction():
    """
    Test that providing fewer than two numbers to Subtraction.get_result raises a ValueError.
    """
    subtraction = Subtraction(user_id=dummy_user_id(), inputs=[10])
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        subtraction.get_result()

def test_invalid_inputs_for_division():
    """
    Test that providing fewer than two numbers to Division.get_result raises a ValueError.
    """
    division = Division(user_id=dummy_user_id(), inputs=[10])
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        division.get_result()

# ---------------------------------------------------------------------------
# API Route Tests (in-process so app/main.py is included in coverage)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client

def make_user_data(prefix: str = "api") -> dict:
    return {
        "first_name": "Api",
        "last_name": "User",
        "email": f"{prefix}.{uuid.uuid4()}@example.com",
        "username": f"{prefix}_{uuid.uuid4()}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }

def auth_headers(client: TestClient) -> dict:
    """Registers a new user, logs in, and returns the bearer token header."""
    user_data = make_user_data()
    assert client.post("/auth/register", json=user_data).status_code == 201
    login = client.post("/auth/login", json={
        "username": user_data["username"],
        "password": user_data["password"]
    })
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}

# Test that every page route returns HTML
@pytest.mark.parametrize("path", ["/", "/login", "/register", "/dashboard"])
def test_api_pages_return_html(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

# Test the health endpoint
def test_api_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

# Test registering the same user twice is rejected
def test_api_register_duplicate_returns_400(client):
    user_data = make_user_data()
    assert client.post("/auth/register", json=user_data).status_code == 201
    assert client.post("/auth/register", json=user_data).status_code == 400

# Test registering with a weak password is rejected
def test_api_register_weak_password_returns_422(client):
    user_data = make_user_data()
    user_data["password"] = user_data["confirm_password"] = "weakpass"
    assert client.post("/auth/register", json=user_data).status_code == 422

# Test login with the JSON endpoint
def test_api_login_returns_tokens(client):
    user_data = make_user_data()
    client.post("/auth/register", json=user_data)
    response = client.post("/auth/login", json={
        "username": user_data["username"],
        "password": user_data["password"]
    })
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"] and body["refresh_token"]

# Test login with a wrong password
def test_api_login_wrong_password_returns_401(client):
    user_data = make_user_data()
    client.post("/auth/register", json=user_data)
    response = client.post("/auth/login", json={
        "username": user_data["username"],
        "password": "WrongPass123!"
    })
    assert response.status_code == 401

# Test the form-based token endpoint used by Swagger UI
def test_api_token_endpoint(client):
    user_data = make_user_data()
    client.post("/auth/register", json=user_data)
    good = client.post("/auth/token", data={
        "username": user_data["username"],
        "password": user_data["password"]
    })
    assert good.status_code == 200
    assert good.json()["token_type"] == "bearer"
    bad = client.post("/auth/token", data={
        "username": user_data["username"],
        "password": "WrongPass123!"
    })
    assert bad.status_code == 401

# Test that calculation endpoints require a token
def test_api_calculations_require_token(client):
    assert client.get("/calculations").status_code == 401

# Test browse, read, edit, and delete for a calculation
def test_api_calculation_bread(client):
    headers = auth_headers(client)
    
    # Create
    created = client.post(
        "/calculations",
        json={"type": "multiplication", "inputs": [3, 4], "user_id": "ignored"},
        headers=headers
    )
    assert created.status_code == 201
    calc_id = created.json()["id"]
    assert created.json()["result"] == 12
    
    # Browse
    listed = client.get("/calculations", headers=headers)
    assert listed.status_code == 200
    assert any(c["id"] == calc_id for c in listed.json())
    
    # Read
    assert client.get(f"/calculations/{calc_id}", headers=headers).status_code == 200
    
    # Edit
    updated = client.put(f"/calculations/{calc_id}", json={"inputs": [5, 6]}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["result"] == 30
    
    # Delete
    assert client.delete(f"/calculations/{calc_id}", headers=headers).status_code == 204
    assert client.get(f"/calculations/{calc_id}", headers=headers).status_code == 404

# Test that a malformed or unknown calculation id is handled
def test_api_calculation_invalid_and_unknown_ids(client):
    headers = auth_headers(client)
    
    # Malformed id
    assert client.get("/calculations/not-a-uuid", headers=headers).status_code == 400
    assert client.put("/calculations/not-a-uuid", json={"inputs": [1, 2]}, headers=headers).status_code == 400
    assert client.delete("/calculations/not-a-uuid", headers=headers).status_code == 400
    
    # Unknown id
    unknown = str(uuid.uuid4())
    assert client.get(f"/calculations/{unknown}", headers=headers).status_code == 404
    assert client.put(f"/calculations/{unknown}", json={"inputs": [1, 2]}, headers=headers).status_code == 404
    assert client.delete(f"/calculations/{unknown}", headers=headers).status_code == 404