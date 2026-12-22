from sqlalchemy import select, update
from fastapi import HTTPException
from .models import Account, Transaction

def account_for(db, user_id):
    account = db.scalar(select(Account).where(Account.owner_id == user_id))
    if account is None:
        raise HTTPException(404, "Account not found")
    return account

def transact(db, sender, kind, amount, recipient_number=None):
    cents = int(amount * 100)
    recipient = None
    if kind == "TRANSFER_OUT":
        recipient = db.scalar(select(Account).where(Account.account_number == recipient_number))
        if recipient is None:
            raise HTTPException(404, "Recipient not found")
        if recipient.id == sender.id:
            raise HTTPException(400, "Cannot transfer to the same account")
    if kind == "DEPOSIT":
        db.execute(update(Account).where(Account.id == sender.id).values(balance=Account.balance + cents))
    else:
        result = db.execute(update(Account).where(Account.id == sender.id, Account.balance >= cents).values(balance=Account.balance - cents))
        if result.rowcount != 1:
            raise HTTPException(400, "Insufficient funds")
    db.add(Transaction(account_id=sender.id, kind=kind, amount=cents, related_account=recipient_number))
    if recipient:
        db.execute(update(Account).where(Account.id == recipient.id).values(balance=Account.balance + cents))
        db.add(Transaction(account_id=recipient.id, kind="TRANSFER_IN", amount=cents, related_account=sender.account_number))
    db.commit()
    db.refresh(sender)
    return {"message": "Transaction successful", "balance": f"{sender.balance / 100:.2f}"}
