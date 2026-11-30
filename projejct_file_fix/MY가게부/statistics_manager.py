class FilteredData:
    # 월별 필터를 거친 내역을 StatisticsManager에 전달하는 클래스

    def __init__(self, records):
        self._records = records

    def get_records(self):
        return self._records

class StatisticsManager:

    def __init__(self, data_manager):
        # 기존 DataManager 객체를 전달받아 저장
        self.data_manager = data_manager

    # 1. 전체 수입 합계 구하기
    def get_total_income(self):

        records = self.data_manager.get_records()

        total_income = 0

        for record in records:

            if record.record_type == "수입":
                total_income += record.amount

        return total_income

    # 2. 전체 지출 합계 구하기
    def get_total_expense(self):

        records = self.data_manager.get_records()

        total_expense = 0

        for record in records:

            if record.record_type == "지출":
                total_expense += record.amount

        return total_expense

    # 3. 카테고리별 지출 합계 구하기
    def get_category_expenses(self):

        records = self.data_manager.get_records()

        category_expenses = {}

        for record in records:

            if record.record_type == "지출":

                category = record.category
                amount = record.amount

                # 해당 카테고리가 딕셔너리에 있는지 확인
                if category not in category_expenses:
                    category_expenses[category] = 0

                # 기존 금액에 새로운 지출 금액 더하기
                category_expenses[category] += amount

        return category_expenses

    # 4. 미사용 금액 구하기
    def get_remaining_amount(self):

        total_income = self.get_total_income()
        total_expense = self.get_total_expense()

        remaining_amount = total_income - total_expense

        return remaining_amount

    # 5. 카테고리별 수입 대비 지출 비율 구하기
    def get_expense_rates(self):

        total_income = self.get_total_income()

        category_expenses = self.get_category_expenses()

        expense_rates = {}

        # 전체 수입이 0원이면 비율을 계산할 수 없음
        if total_income == 0:
            for category in category_expenses:
                expense_rates[category] = 0

            return expense_rates

        # 각 카테고리의 지출 비율 계산
        for category in category_expenses:

            expense_amount = category_expenses[category]

            expense_rate = (expense_amount / total_income) * 100

            expense_rates[category] = round(expense_rate, 2)

        return expense_rates

    # 6. 전체 지출 비율 구하기
    def get_total_expense_rate(self):

        total_income = self.get_total_income()
        total_expense = self.get_total_expense()

        if total_income == 0:
            return 0

        expense_rate = (total_expense / total_income) * 100

        return round(expense_rate, 2)

    # 7. 미사용 금액 비율 구하기
    def get_remaining_rate(self):

        total_income = self.get_total_income()
        remaining_amount = self.get_remaining_amount()

        if total_income == 0 or remaining_amount <= 0:
            return 0

        remaining_rate = (remaining_amount / total_income) * 100

        return round(remaining_rate, 2)

    # 8. 전체 통계 데이터 가져오기
    def get_statistics(self):

        # 전체 수입과 지출 계산
        total_income = self.get_total_income()
        total_expense = self.get_total_expense()

        # 미사용 금액 계산
        remaining_amount = self.get_remaining_amount()

        # 카테고리별 지출 금액과 비율 계산
        category_expenses = self.get_category_expenses()
        expense_rates = self.get_expense_rates()

        # 수입보다 지출이 많으면 원형 그래프를 만들 수 없음
        if total_income > 0 and total_expense <= total_income:

            # 카테고리별 지출 금액을 그래프 데이터로 사용
            pie_data = {}

            for category in category_expenses:
                pie_data[category] = category_expenses[category]

            # 미사용 금액도 그래프에 추가
            if remaining_amount > 0:
                pie_data["미사용 금액"] = remaining_amount

        else:
            pie_data = None

        # 지출이 수입보다 많은 경우 초과 금액 계산
        overspent_amount = total_expense - total_income

        if overspent_amount < 0:
            overspent_amount = 0

        # 모든 통계 결과를 딕셔너리로 반환
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "remaining_amount": remaining_amount,
            "category_expenses": category_expenses,
            "expense_rates": expense_rates,
            "total_expense_rate": self.get_total_expense_rate(),
            "remaining_rate": self.get_remaining_rate(),
            "overspent_amount": overspent_amount,
            "pie_data": pie_data
        }

