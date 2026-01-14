from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import select

from models import Customer, Transaction, TransactionCreate

from db import SessionDep

router = APIRouter(tags = ['transactions'])

@router.post("/transactions/", status_code=status.HTTP_201_CREATED , response_model=Transaction)
async def create_transaction(transaction: TransactionCreate,session: SessionDep):
    
    transaction_data_dict = transaction.model_dump()
    customer = session.get(Customer, transaction_data_dict['customer_id'])
    
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    transaction = Transaction.model_validate(transaction_data_dict)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    
    return transaction

@router.get("/transactions/")
async def list_transactions(session: SessionDep, skip: int = Query(0, description="Registros a omitir"), limit: int = Query(10, description="Número máximo de registros a retornar")):
    query = select(Transaction).offset(skip).limit(limit)
    transactions = session.exec(query).all()
    return transactions