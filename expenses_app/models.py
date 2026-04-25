from dataclasses import dataclass
from enum import Enum


class ExpenseType(str, Enum):
    TRAVEL = "travel"
    FOOD = "food"
    OTHER = "other"


@dataclass
class Expense:
    """Represents a single expense entry."""

    id: int | None
    date: str
    cost_gbp: float
    description: str
    expense_type: ExpenseType

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date,
            "cost_gbp": self.cost_gbp,
            "description": self.description,
            "expense_type": self.expense_type.value,
        }

    @classmethod
    def from_row(cls, row) -> "Expense":
        return cls(
            id=row["id"],
            date=row["date"],
            cost_gbp=row["cost_gbp"],
            description=row["description"],
            expense_type=ExpenseType(row["expense_type"]),
        )
