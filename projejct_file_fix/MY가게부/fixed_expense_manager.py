
from fixed_expense import FixedExpense


class FixedExpenseManager:
    """고정지출 전체 관리"""

    def __init__(self):
        self.fixed_expenses = []

    def add_expense(self, name, category, amount):
        amount = int(amount)
        if amount < 0:
            raise ValueError("금액은 음수일 수 없습니다.")
        self.fixed_expenses.append(FixedExpense(name, category, amount))

    def remove_expense(self, name):
        for expense in self.fixed_expenses:
            if expense.name == name:
                self.fixed_expenses.remove(expense)
                return True
        return False

    def update_expense(self, name, new_amount):
        new_amount = int(new_amount)
        if new_amount < 0:
            raise ValueError("금액은 음수일 수 없습니다.")
        for expense in self.fixed_expenses:
            if expense.name == name:
                expense.amount = new_amount
                return True
        return False

    def show_expenses(self):
        for expense in self.fixed_expenses:
            print(expense)

    def get_total_expense(self):
        return sum(expense.amount for expense in self.fixed_expenses)
