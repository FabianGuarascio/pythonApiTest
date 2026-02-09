from fastapi import Depends, FastAPI, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta

import models, schemas, auth
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # Angular default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    if not token:
        raise credentials_exception
    try:
        payload = auth.jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except auth.JWTError:
        raise credentials_exception
    return token_data

@app.post("/token")
async def login_for_access_token(response: Response, user_login: schemas.UserLogin):
    # Mock user verification
    if user_login.username != "admin" or user_login.password != "1234":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user_login.username}, expires_delta=access_token_expires
    )
    
    # Set HttpOnly cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        # secure=True, # Should be True in production (HTTPS)
        samesite="lax",
        max_age=auth.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return {"message": "Login successful"}

@app.get("/users/me", response_model=schemas.TokenData)
async def read_users_me(current_user: schemas.TokenData = Depends(get_current_user)):
    return current_user

@app.post("/logout")
async def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logout successful"}

@app.get("/movies", response_model=List[schemas.Movie])
async def read_movies(current_user: schemas.TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    # Mock data for demonstration if DB is empty
    movies = db.query(models.Movie).all()
    if not movies:
        # Seed some data
        movie1 = models.Movie(title="Inception", director="Christopher Nolan", year=2010)
        movie2 = models.Movie(title="The Matrix", director="Lana Wachowski", year=1999)
        db.add(movie1)
        db.add(movie2)
        db.commit()
        movies = db.query(models.Movie).all()
    return movies
