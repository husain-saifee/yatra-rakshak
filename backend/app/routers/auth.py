import os
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from .. import crud, models, schemas, security
from ..database import get_db

router = APIRouter()

DEFAULT_AUTHORITY_USERNAME = os.getenv("DEMO_AUTHORITY_USERNAME", "police")
DEFAULT_AUTHORITY_PASSWORD = os.getenv("DEMO_AUTHORITY_PASSWORD", "100")


@router.post("/token", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
):
    """Authenticate a tourist with email and password and return a signed JWT."""
    user = crud.authenticate_tourist(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = security.create_access_token(
        {"sub": user.email, "sub_id": user.id, "role": "tourist"}
    )
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        role="tourist",
        user_id=user.id,
        name=user.name,
    )


@router.post("/authorities/token", response_model=schemas.Token)
def login_for_authority_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
):
    """Authenticate an authority officer against DB or demo default credentials."""
    officer = crud.authenticate_authority(
        db, username=form_data.username, password=form_data.password
    )
    is_default_demo = (
        form_data.username == DEFAULT_AUTHORITY_USERNAME
        and form_data.password == DEFAULT_AUTHORITY_PASSWORD
    )
    if not officer and not is_default_demo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password for authority access",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username = officer.username if officer else DEFAULT_AUTHORITY_USERNAME
    token = security.create_access_token({"sub": username, "role": "authority"})
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        role="authority",
        user_id="authority",
        name=username,
    )


@router.post("/demo-login", response_model=schemas.Token)
def demo_login(request: schemas.DemoLoginRequest, db=Depends(get_db)):
    """Issue a real signed JWT for 1-click demo exploration as tourist or authority."""
    if request.role == "authority":
        token = security.create_access_token({"sub": DEFAULT_AUTHORITY_USERNAME, "role": "authority"})
        return schemas.Token(
            access_token=token,
            token_type="bearer",
            role="authority",
            user_id="authority",
            name="Control Room Officer",
        )

    tourist = None
    if request.email:
        tourist = crud.get_tourist_by_email(db, email=request.email)
    if not tourist:
        tourist = (
            crud.get_tourist_by_email(db, email="priya.sharma@example.com")
            or models.Tourist.select().order_by(models.Tourist.id.asc()).first()
        )
    if not tourist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No demo tourist found. Run backend seed_db.py first.",
        )

    token = security.create_access_token(
        {"sub": tourist.email, "sub_id": tourist.id, "role": "tourist"}
    )
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        role="tourist",
        user_id=tourist.id,
        name=tourist.name,
    )
