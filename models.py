from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Numeric, Date
from datetime import date
from decimal import Decimal
from database import Base  

class Expense(Base):
    __tablename__ = "expenses"

    # 1. The unique ID (Required for every table)
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # 2. The data columns (Matching your schema logic)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2)) 
    category: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    expense_date: Mapped[date] = mapped_column(Date, default=date.today)

    