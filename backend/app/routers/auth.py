from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from .. import crud, schemas
from ..database import get_db


router = APIRouter()


@router.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db = Depends(get_db),
):
    # Simplified demo authentication - just check if user exists by email
    user = crud.get_tourist_for_demo(db, email=form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tourist not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Return a simple demo token
    return {"access_token": f"demo_token_{user.id}", "token_type": "bearer", "user_id": user.id}


@router.post("/authorities/token")
def login_for_authority_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    # Simplified demo authentication for authorities
    is_correct_username = form_data.username == "police"
    is_correct_password = form_data.password == "100"

    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password for authority access",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Return a simple demo token
    return {"access_token": "demo_authority_token", "token_type": "bearer"}


