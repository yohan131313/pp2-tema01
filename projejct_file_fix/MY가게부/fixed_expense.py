class FixedExpense:
    def __init__(self, name, category, amount):
        self.name = name
        self.category = category
        self.amount = int(amount)

    def __str__(self):
        return f"{self.name} ({self.category}) : {self.amount:,}원"
