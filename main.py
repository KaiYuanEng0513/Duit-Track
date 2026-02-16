from fastapi import FastAPI, Depends, HTTPException
from contextlib import asynccontextmanager
import models
from database import engine, Base, get_db
import schemas
from typing import List
from sqlalchemy import select, func
from datetime import date


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup Logic ---
    async with engine.begin() as conn:
        # This creates the tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
    yield
    # --- Shutdown Logic (if needed) ---


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Duit Track API is Live and Tables are Created!"}


@app.post("/expenses", response_model=schemas.ExpenseResponse)
async def create_expense(
    expense: schemas.ExpenseCreate, db: AsyncSession = Depends(get_db)
):
    # 1. Convert Pydantic data into SQLAlchemy Model
    new_expense = models.Expense(
        amount=expense.amount,
        category=expense.category,
        description=expense.description,
        expense_date=expense.expense_date,
    )

    # 2. Add to database session
    db.add(new_expense)

    # 3. Commit the changes
    await db.commit()

    # 4. Refresh to get the generated ID
    await db.refresh(new_expense)

    return new_expense


@app.get("/expenses/search", response_model=List[schemas.ExpenseResponse])
async def search_expenses(category: str, db: AsyncSession = Depends(get_db)):
    # 1. Start the query
    query = select(models.Expense).where(models.Expense.category == category)

    # 2. Execute
    result = await db.execute(query)

    # 3. Return results
    return result.scalars().all()


@app.get("/expenses/total")
async def get_total_spending(db: AsyncSession = Depends(get_db)):
    # 1. Logic: Create a sum query
    query = select(func.sum(models.Expense.amount))

    # 2. Execute
    result = await db.execute(query)

    # 3. Get the first (and only) result
    total = result.scalar()

    # 4. Handle case where database is empty (None -> 0)
    return {"total_spending": total or 0}


@app.delete("/expenses/{expense_id}")
async def delete_expense(expense_id: int, db: AsyncSession = Depends(get_db)):
    # 1. Logic: Find the expense first
    query = select(models.Expense).where(models.Expense.id == expense_id)
    result = await db.execute(query)
    db_expense = result.scalar_one_or_none()

    # 2. Logic: If it's not there, raise an error
    if db_expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    # 3. Logic: If it is there, delete it
    await db.delete(db_expense)
    await db.commit()

    return {"message": f"Expense {expense_id} deleted successfully"}


@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseResponse)
async def update_expense(
    expense_id: int,
    updated_data: schemas.ExpenseCreate,
    db: AsyncSession = Depends(get_db),
):
    # 1. Find the expense
    query = select(models.Expense).where(models.Expense.id == expense_id)
    result = await db.execute(query)
    db_expense = result.scalar_one_or_none()

    # 2. If it doesn't exist, exit
    if db_expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    # 3. Update the fields
    db_expense.amount = updated_data.amount
    db_expense.category = updated_data.category
    db_expense.description = updated_data.description
    db_expense.expense_date = updated_data.expense_date

    # 4. Save and refresh
    await db.commit()
    await db.refresh(db_expense)

    return db_expense


@app.get("/expenses/range", response_model=List[schemas.ExpenseResponse])
async def get_expenses_by_date(
    start: date, end: date, db: AsyncSession = Depends(get_db)
):
    # 1. Logic: Filter the query using .between()
    query = (
        select(models.Expense)
        .where(models.Expense.expense_date.between(start, end))
        .order_by(models.Expense.expense_date.desc())
    )  # Order by newest first

    # 2. Execute
    result = await db.execute(query)

    # 3. Return results
    return result.scalars().all()
