"""
GET /api/companies — List all available companies.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Company
from app.schemas import CompanyOut
from app.services.cache import cached

router = APIRouter(prefix="/api", tags=["Companies"])


@router.get("/companies", response_model=List[CompanyOut], summary="List all companies")
def list_companies(db: Session = Depends(get_db)):
    """
    Returns a list of all available companies with their symbol, name, and sector.
    """
    companies = _get_companies(db)
    return companies


@cached
def _get_companies(db: Session):
    return db.query(Company).order_by(Company.symbol).all()
