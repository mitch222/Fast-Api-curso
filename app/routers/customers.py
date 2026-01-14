from fastapi import APIRouter, HTTPException, status, Query

from models import Customer, CustomerCreate, CustomerPlan, CustomerUpdate, Plan, StatusEnum
from db import SessionDep

router = APIRouter(tags = ['customers'])

@router.post("/customers/", response_model=Customer, status_code=status.HTTP_201_CREATED)
async def create_customer(customerData: CustomerCreate, session: SessionDep):
    customer = Customer.model_validate(customerData.model_dump())
    session.add(customer)
    session.commit()
    session.refresh(customer)
    return customer

@router.get("/customers/{customer_id}", response_model=Customer)
async def get_customer(customer_id: int, session: SessionDep):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return customer

@router.patch("/customers/{customer_id}", response_model=Customer, status_code=status.HTTP_201_CREATED )
async def upd_customer(customer_id: int, customerData:CustomerUpdate, session: SessionDep):
    customer = session.get(Customer, customer_id)
    
    new_data = customerData.model_dump(exclude_unset=True)
    
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    customer.sqlmodel_update(new_data)
    session.add(customer)
    session.commit()
    session.refresh(customer)
    
    return {"detail": "Customer updated successfully"}

@router.delete("/customers/{customer_id}")
async def del_customer(customer_id: int, session: SessionDep):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    session.delete(customer)
    session.commit()
    
    return {"detail": "Customer deleted successfully"}



@router.get("/customers/")
async def get_customers(session: SessionDep):
    customers = session.query(Customer).all()
    return customers

@router.post("/customers/{customer_id}/plans/{plan_id}", status_code=status.HTTP_201_CREATED)
async def assign_plan_to_customer(customer_id: int, plan_id: int, session: SessionDep, plan_status: StatusEnum = Query()):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    plan = session.get(Plan, plan_id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
    
    customer_plan_data = CustomerPlan(customer_id=customer_id, plan_id=plan_id, status=plan_status)
    session.add(customer_plan_data)
    session.commit()
    session.refresh(customer_plan_data)
    
    return {"detail": "Plan assigned to customer successfully {customer_plan_data}"}

@router.get("/customers/{customer_id}/plans", response_model=list[Plan])
async def get_customer_plans(customer_id: int, session: SessionDep):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    return customer.plans

@router.get("/customers/{customer_id}/plans_activated", response_model=list[Plan])
async def get_customer_by_status(customer_id: int, session: SessionDep, status: StatusEnum = Query()):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    query = session.query(CustomerPlan).filter(CustomerPlan.customer_id == customer_id, CustomerPlan.status == status)
    customer_plans = [session.get(Plan, cp.plan_id) for cp in query.all()]

    return customer_plans