from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_movies_unauthorized():
    response = client.get("/movies")
    assert response.status_code == 401
    print("Test 1 Passed: Unauthorized access correctly denied.")

def test_login_and_read_movies():
    # 1. Login
    response = client.post(
        "/token",
        data={"username": "admin", "password": "1234"}
    )
    assert response.status_code == 200
    token = response.json().get("access_token")
    assert token is not None
    print("Test 2 Passed: Login successful, token received.")

    # 2. Access protected route
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/movies", headers=headers)
    assert response.status_code == 200
    movies = response.json()
    assert isinstance(movies, list)
    print(f"Test 3 Passed: Protected route accessed. Found {len(movies)} movies.")
    print("Movies:", movies)

if __name__ == "__main__":
    try:
        test_read_movies_unauthorized()
        test_login_and_read_movies()
        print("\nAll tests passed successfully!")
    except AssertionError as e:
        print(f"\nTest failed: {e}")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
