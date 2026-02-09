from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_movies_unauthorized():
    # Make sure we don't have cookies from previous runs
    client.cookies.clear()
    response = client.get("/movies")
    assert response.status_code == 401
    print("Test 1 Passed: Unauthorized access correctly denied (No Cookie).")

def test_login_and_read_movies_cookie():
    # 1. Login
    response = client.post(
        "/token",
        data={"username": "admin", "password": "1234"}
    )
    assert response.status_code == 200
    assert "access_token" in response.cookies
    print("Test 2 Passed: Login successful, cookie set.")

    # 2. Access protected route
    # TestClient automatically persists cookies across requests
    response = client.get("/movies")
    assert response.status_code == 200
    movies = response.json()
    assert isinstance(movies, list)
    print(f"Test 3 Passed: Protected route accessed with cookie. Found {len(movies)} movies.")
    
    # 3. Logout
    response = client.post("/logout")
    assert response.status_code == 200
    # Cookie should be expired/empty (implementation detail dependent, usually value is empty string)
    assert 'access_token' not in client.cookies or client.cookies['access_token'] == ""
    print("Test 4 Passed: Logout successful.")

if __name__ == "__main__":
    try:
        test_read_movies_unauthorized()
        test_login_and_read_movies_cookie()
        print("\nAll tests passed successfully!")
    except AssertionError as e:
        print(f"\nTest failed: {e}")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
