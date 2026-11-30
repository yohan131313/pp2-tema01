
class BudgetWarningManager:
    """예산 사용률에 따른 경고 관리자"""

    def check_warning(self, usage_rate):
        if usage_rate > 100:
            return "예산 초과! 지출을 줄여주세요."
        elif usage_rate >= 90:
            return "경고! 예산의 90% 이상 사용했습니다."
        elif usage_rate >= 75:
            return "경고! 예산의 75% 이상 사용했습니다."
        else:
            return "정상! 예산 범위 내입니다."


class BudgetManager:
    """전체 예산 및 카테고리별 예산 관리"""

    def __init__(self, total_budget, fixed_manager):
        self.total_budget = int(total_budget)
        self.fixed_manager = fixed_manager
        self.category_budgets = {}
        self.warning_manager = BudgetWarningManager()

    def set_category_budget(self, category, amount):
        amount = int(amount)
        if amount < 0:
            raise ValueError("예산은 음수일 수 없습니다.")
        self.category_budgets[category] = amount

    def get_available_budget(self):
        available = self.total_budget - self.fixed_manager.get_total_expense()
        if available < 0:
            raise ValueError("고정지출이 전체 예산을 초과했습니다.")
        return available

    def get_total_used(self, expenses):
        return sum(e.amount for e in expenses)

    def get_category_used(self, expenses, category):
        return sum(e.amount for e in expenses if e.category == category)

    def get_remaining_budget(self, expenses):
        return self.get_available_budget() - self.get_total_used(expenses)

    def get_category_remaining(self, expenses, category):
        budget = self.category_budgets.get(category, 0)
        return budget - self.get_category_used(expenses, category)

    def get_total_usage_rate(self, expenses):
        available = self.get_available_budget()
        if available == 0:
            return 0
        return self.get_total_used(expenses) / available * 100

    def get_category_usage_rate(self, expenses, category):
        budget = self.category_budgets.get(category, 0)
        if budget == 0:
            return 0
        return self.get_category_used(expenses, category) / budget * 100

    def get_total_warning(self, expenses):
        return self.warning_manager.check_warning(self.get_total_usage_rate(expenses))

    def get_category_warning(self, expenses, category):
        return self.warning_manager.check_warning(self.get_category_usage_rate(expenses, category))
