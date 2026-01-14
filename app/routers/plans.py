from db import SessionDep
from fastapi import APIRouter, HTTPException, status
from models import Plan

router = APIRouter(tags=['plans'])

@router.post("/plans")
async def create_plan(plan_data: Plan, session: SessionDep):
    plan = Plan.model_validate(plan_data.model_dump())
    session.add(plan)
    session.commit()
    session.refresh(plan)
    return plan

@router.get("/plans", response_model=list[Plan])
def list_plans(session: SessionDep):
    plans = session.query(Plan).all()
    return plans