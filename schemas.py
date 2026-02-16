from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import date
from typing import Optional

class ExpenseCreate(BaseModel):
    amount: Decimal = Field(..., gt=0)
    category: str = Field(..., max_length=50)
    description: Optional[str] = Field(None, max_length=255)
    expense_date: date = Field(default_factory=date.today)

class ExpenseResponse(ExpenseCreate):
    id: int
    
    class Config:
        from_attributes = True # This tells Pydantic to read data from SQLAlchemy models