from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from .database import Base, engine, get_db
from .models import User, Account, Transaction
from .schemas import Register, Login, Amount, Transfer
from .security import passwords, create_token, read_token
from .services import account_for, transact

Base.metadata.create_all(engine)
app = FastAPI(title="Banking Management System API")
bearer = HTTPBearer(auto_error=False)

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer), db=Depends(get_db)):
    user_id = read_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(401, "Invalid or expired token")
    return user

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/auth/register", status_code=201)
def register(data: Register, db=Depends(get_db)):
    user = User(full_name=data.full_name, email=data.email.lower(), password_hash=passwords.hash(data.password))
    try:
        db.add(user)
        db.flush()
        db.add(Account(owner_id=user.id, account_number=f"10{user.id:010d}", balance=0))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")
    return {"id": user.id, "full_name": user.full_name, "email": user.email}

@app.post("/api/auth/login")
def login(data: Login, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not passwords.verify(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer"}

@app.get("/api/auth/me")
def me(user=Depends(current_user)):
    return {"id": user.id, "full_name": user.full_name, "email": user.email}

@app.get("/api/accounts/me")
def accounts(user=Depends(current_user), db=Depends(get_db)):
    a = account_for(db, user.id)
    return [{"account_number": a.account_number, "balance": f"{a.balance / 100:.2f}", "currency": "INR"}]

@app.post("/api/transactions/deposit", status_code=201)
def deposit(data: Amount, user=Depends(current_user), db=Depends(get_db)):
    return transact(db, account_for(db, user.id), "DEPOSIT", data.amount)

@app.post("/api/transactions/withdraw", status_code=201)
def withdraw(data: Amount, user=Depends(current_user), db=Depends(get_db)):
    return transact(db, account_for(db, user.id), "WITHDRAWAL", data.amount)

@app.post("/api/transactions/transfer", status_code=201)
def transfer(data: Transfer, user=Depends(current_user), db=Depends(get_db)):
    return transact(db, account_for(db, user.id), "TRANSFER_OUT", data.amount, data.recipient_account_number)

@app.get("/api/transactions/history")
def history(user=Depends(current_user), db=Depends(get_db)):
    a = account_for(db, user.id)
    rows = db.scalars(select(Transaction).where(Transaction.account_id == a.id).order_by(Transaction.id.desc()).limit(100))
    return [{"transaction_type": t.kind, "amount": f"{t.amount / 100:.2f}", "related_account": t.related_account, "created_at": t.created_at} for t in rows]

app.mount("/", StaticFiles(directory=Path(__file__).resolve().parents[2] / "frontend", html=True), name="frontend")
