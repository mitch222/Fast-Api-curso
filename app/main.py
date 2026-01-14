from typing import Annotated, Union
from datetime import datetime

from fastapi.security import HTTPBasic, HTTPBasicCredentials
from .routers.customers import router as customer_router
from .routers.transaction import router as transaction_router 
from .routers.plans import router as plans_router
from fastapi import Depends, FastAPI, HTTPException, Request, status
from models import Transaction, Invoice
from db import create_all_tables


app = FastAPI(lifespan=create_all_tables)
app.include_router(customer_router)
app.include_router(transaction_router)
app.include_router(plans_router)

@app.middleware("http")
async def log_request_time(request:Request, call_next):
    start_time = datetime.now()
    response = await call_next(request)
    process_time = (datetime.now() - start_time).total_seconds()
    response.headers["X-Process-Time"] = str(process_time)
    
    print(f"Request: {request.method} {request.url.path} completed in {process_time:.4f} seconds")
    
    return response
    
security = HTTPBasic()

@app.get("/")
def read_root(credentials: Annotated[HTTPBasicCredentials,Depends(security)]):
    if credentials.username == "admin" or credentials.password == "secret":
        return {"Hello": "World"}
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    

@app.get("/get_time")
async def get_time():
    time = datetime.now().isoformat()
    return time


@app.post("/invoices/")
async def create_invoice(invoice: Invoice):
    return invoice