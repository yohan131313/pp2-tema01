import csv
import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA_FILE = os.path.join(BASE_DIR, "data.txt")
TYPES = ("수입", "지출")
DEFAULT_CATEGORIES = ["식비", "교통", "쇼핑", "문화/여가", "주거/통신", "용돈/급여", "기타"]


# ==========================================
# 1. 백엔드 클래스 (통합 구성)
# ==========================================
class Transaction:
    def __init__(self, date, record_type, category, amount, memo):
        self.date = date
        self.record_type = record_type
        self.category = category
        self.amount = int(amount)
        self.memo = memo

    def to_list(self):
        return [self.date, self.record_type, self.category, self.amount, self.memo]


class DataManager:
    def __init__(self, data_file=DATA_FILE):
        self.records = []
        self.data_file = data_file

    def _is_valid(self, record_type, amount):
        if record_type not in TYPES:
            return False
        if not str(amount).isdigit() or int(amount) <= 0:
            return False
        return True

    def _has(self, index):
        return 0 <= index < len(self.records)

    def add_record(self, date, record_type, category, amount, memo):
        if not self._is_valid(record_type, amount):
            return False
        self.records.append(Transaction(date, record_type, category, int(amount), memo))
        return True

    def update_record(self, index, date, record_type, category, amount, memo):
        if not self._has(index) or not self._is_valid(record_type, amount):
            return False
        self.records[index] = Transaction(date, record_type, category, int(amount), memo)
        return True

    def delete_record(self, index):
        if not self._has(index):
            return False
        del self.records[index]
        return True

    def get_records(self):
        return self.records

    def get_category_records(self, category):
        return [r for r in self.records if r.category == category]

    def save_data(self):
        try:
            with open(self.data_file, "w", encoding="utf-8", newline="") as f:
                csv.writer(f, delimiter="|").writerows(r.to_list() for r in self.records)
            return True
        except OSError:
            return False

    def load_data(self):
        try:
            with open(self.data_file, encoding="utf-8", newline="") as f:
                rows = [
                    r for r in csv.reader(f, delimiter="|")
                    if len(r) == 5 and r[1] in TYPES and r[3].isdigit() and int(r[3]) > 0
                ]
            self.records = [Transaction(d, t, c, int(a), m) for d, t, c, a, m in rows]
            return True
        except (FileNotFoundError, OSError, csv.Error):
            self.records = []
            return False


class FixedExpense:
    def __init__(self, name, category, amount):
        self.name = name
        self.category = category
        self.amount = int(amount)

    def __str__(self):
        return f"{self.name} ({self.category}) : {self.amount:,}원"


class FixedExpenseManager:
    def __init__(self):
        self.fixed_expenses = []

    def add_expense(self, name, category, amount):
        if amount < 0:
            raise ValueError("금액은 음수일 수 없습니다.")
        self.fixed_expenses.append(FixedExpense(name, category, int(amount)))

    def remove_expense(self, name):
        for expense in self.fixed_expenses:
            if expense.name == name:
                self.fixed_expenses.remove(expense)
                return True
        return False

    def update_expense(self, name, new_amount):
        if new_amount < 0:
            raise ValueError("금액은 음수일 수 없습니다.")
        for expense in self.fixed_expenses:
            if expense.name == name:
                expense.amount = int(new_amount)
                return True
        return False

    def get_total_expense(self):
        return sum(expense.amount for expense in self.fixed_expenses)


class BudgetWarningManager:
    def check_warning(self, usage_rate):
        if usage_rate > 100:
            return "예산 초과! 지출을 줄여주세요."
        elif usage_rate >= 90:
            return "경고! 예산의 90% 이상 사용했습니다."
        elif usage_rate >= 75:
            return "주의! 예산의 75% 이상 사용했습니다."
        else:
            return "정상! 예산 범위 내입니다."


class BudgetManager:
    def __init__(self, total_budget, fixed_manager):
        self.total_budget = int(total_budget)
        self.fixed_manager = fixed_manager
        self.category_budgets = {}
        self.warning_manager = BudgetWarningManager()

    def set_category_budget(self, category, amount):
        if amount < 0:
            raise ValueError("예산은 음수일 수 없습니다.")
        self.category_budgets[category] = int(amount)

    def get_available_budget(self):
        return self.total_budget - self.fixed_manager.get_total_expense()

    def get_total_used(self, expenses):
        return sum(e.amount for e in expenses)

    def get_category_used(self, expenses, category):
        return sum(e.amount for e in expenses if e.category == category)

    def get_remaining_budget(self, expenses):
        return self.get_available_budget() - self.get_total_used(expenses)

    def get_category_remaining(self, expenses, category):
        budget = self.category_budgets.get(category, 0)
        used = self.get_category_used(expenses, category)
        return budget - used

    def get_total_usage_rate(self, expenses):
        available = self.get_available_budget()
        if available <= 0:
            return 100.0 if self.get_total_used(expenses) > 0 else 0.0
        return (self.get_total_used(expenses) / available) * 100

    def get_category_usage_rate(self, expenses, category):
        budget = self.category_budgets.get(category, 0)
        if budget <= 0:
            return 0.0
        used = self.get_category_used(expenses, category)
        return (used / budget) * 100

    def get_total_warning(self, expenses):
        rate = self.get_total_usage_rate(expenses)
        return self.warning_manager.check_warning(rate)

    def get_category_warning(self, expenses, category):
        rate = self.get_category_usage_rate(expenses, category)
        return self.warning_manager.check_warning(rate)


# ==========================================
# 2. 설정 창 (상단 '설정' 버튼용)
# ==========================================
class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("가계부 설정")
        self.geometry("420x320")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="환경 및 데이터 설정", font=ctk.CTkFont(size=18, weight="bold")).pack(
            anchor="w", padx=20, pady=(18, 10)
        )

        # 화면 테마 설정
        theme_frame = ctk.CTkFrame(self)
        theme_frame.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(theme_frame, text="화면 테마", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 4)
        )
        self.theme_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["Dark", "Light", "System"],
            command=self._change_theme,
        )
        self.theme_menu.set(self.app.current_theme)
        self.theme_menu.pack(fill="x", padx=14, pady=(0, 12))

        # 데이터 파일 관리
        data_frame = ctk.CTkFrame(self)
        data_frame.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(data_frame, text="데이터 파일 관리", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=14, pady=(10, 4)
        )
        ctk.CTkLabel(
            data_frame,
            text=f"저장 경로: {self.app.dm.data_file}",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            wraplength=350,
            justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 8))

        btn_row = ctk.CTkFrame(data_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkButton(btn_row, text="지금 저장", width=110, command=self._manual_save).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_row, text="파일 다시 불러오기", width=130, fg_color="#3B5998", command=self._manual_reload).pack(
            side="left"
        )

        ctk.CTkButton(self, text="닫기", width=90, command=self.destroy).pack(anchor="e", padx=20, pady=(10, 16))

    def _change_theme(self, mode):
        self.app.current_theme = mode
        ctk.set_appearance_mode(mode)

    def _manual_save(self):
        if self.app.dm.save_data():
            messagebox.showinfo("저장 완료", "가계부 내역이 저장되었습니다.")
        else:
            messagebox.showerror("저장 오류", "데이터 저장 중 문제가 발생했습니다.")

    def _manual_reload(self):
        self.app.dm.load_data()
        self.app.refresh_all()
        messagebox.showinfo("불러오기 완료", "저장된 데이터를 다시 불러왔습니다.")


# ==========================================
# 3. 화면 페이지들 (내역 / 고정지출 / 예산)
# ==========================================
class BasePage(ctk.CTkFrame):
    TITLE = ""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.build()

    def build(self):
        pass

    def refresh(self):
        pass


class TransactionPage(BasePage):
    TITLE = "내역"

    def build(self):
        # 입력 카드
        input_card = ctk.CTkFrame(self)
        input_card.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(input_card, text="수입 / 지출 입력", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, columnspan=6, sticky="w", padx=14, pady=(10, 6)
        )

        self.date_entry = ctk.CTkEntry(input_card, width=125, placeholder_text="YYYY-MM-DD")
        self.date_entry.insert(0, "2026-11-24")
        self.date_entry.grid(row=1, column=0, padx=(14, 6), pady=(0, 12))

        self.type_combo = ctk.CTkComboBox(input_card, width=95, values=list(TYPES))
        self.type_combo.set("지출")
        self.type_combo.grid(row=1, column=1, padx=6, pady=(0, 12))

        self.cat_combo = ctk.CTkComboBox(input_card, width=130, values=DEFAULT_CATEGORIES)
        self.cat_combo.set("식비")
        self.cat_combo.grid(row=1, column=2, padx=6, pady=(0, 12))

        self.amount_entry = ctk.CTkEntry(input_card, width=130, placeholder_text="금액 (원)")
        self.amount_entry.grid(row=1, column=3, padx=6, pady=(0, 12))

        self.memo_entry = ctk.CTkEntry(input_card, placeholder_text="메모 입력")
        self.memo_entry.grid(row=1, column=4, padx=6, pady=(0, 12), sticky="ew")
        input_card.grid_columnconfigure(4, weight=1)

        ctk.CTkButton(input_card, text="추가", width=85, command=self._add_transaction).grid(
            row=1, column=5, padx=(6, 14), pady=(0, 12)
        )

        # 필터 & 요약 바
        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.pack(fill="x", padx=16, pady=(4, 6))

        ctk.CTkLabel(filter_bar, text="구분 필터:", font=ctk.CTkFont(size=13, weight="bold")).pack(
            side="left", padx=(0, 8)
        )
        self.filter_var = ctk.StringVar(value="전체")
        for label in ("전체", "수입", "지출"):
            ctk.CTkRadioButton(
                filter_bar,
                text=label,
                variable=self.filter_var,
                value=label,
                command=self.refresh,
            ).pack(side="left", padx=6)

        self.count_label = ctk.CTkLabel(filter_bar, text="총 0건", font=ctk.CTkFont(size=13), text_color="gray")
        self.count_label.pack(side="right", padx=6)

        # 테이블 헤더
        header = ctk.CTkFrame(self)
        header.pack(fill="x", padx=16, pady=(2, 0))
        cols = [("날짜", 115), ("종류", 75), ("카테고리", 120), ("금액", 125), ("메모", 0), ("관리", 80)]
        for idx, (text, width) in enumerate(cols):
            kwargs = {"width": width} if width > 0 else {}
            lbl = ctk.CTkLabel(header, text=text, font=ctk.CTkFont(size=12, weight="bold"), anchor="w", **kwargs)
            if width > 0:
                lbl.grid(row=0, column=idx, padx=10, pady=8, sticky="w")
            else:
                lbl.grid(row=0, column=idx, padx=10, pady=8, sticky="ew")
                header.grid_columnconfigure(idx, weight=1)

        # 스크롤 내역 리스트
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=16, pady=(4, 14))

    def _add_transaction(self):
        date = self.date_entry.get().strip()
        record_type = self.type_combo.get().strip()
        category = self.cat_combo.get().strip() or "기타"
        amount_str = self.amount_entry.get().strip().replace(",", "")
        memo = self.memo_entry.get().strip()

        if not date:
            messagebox.showwarning("입력 확인", "날짜를 입력해주세요.")
            return
        if not amount_str.isdigit() or int(amount_str) <= 0:
            messagebox.showwarning("입력 확인", "금액은 0보다 큰 숫자로 입력해주세요.")
            return

        if self.app.dm.add_record(date, record_type, category, int(amount_str), memo):
            self.amount_entry.delete(0, tk.END)
            self.memo_entry.delete(0, tk.END)
            self.app.dm.save_data()
            self.app.refresh_all()

    def _delete_transaction(self, real_index):
        if self.app.dm.delete_record(real_index):
            self.app.dm.save_data()
            self.app.refresh_all()

    def refresh(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        selected_filter = self.filter_var.get()
        all_records = self.app.dm.get_records()
        filtered = [
            (idx, rec) for idx, rec in enumerate(all_records)
            if selected_filter == "전체" or rec.record_type == selected_filter
        ]

        self.count_label.configure(text=f"총 {len(filtered)}건")

        if not filtered:
            ctk.CTkLabel(self.list_frame, text="표시할 내역이 없습니다.", text_color="gray").pack(pady=30)
            return

        for real_idx, rec in reversed(filtered):
            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=3)

            amount_color = "#FF6B6B" if rec.record_type == "지출" else "#4ECDC4"
            sign = "-" if rec.record_type == "지출" else "+"

            ctk.CTkLabel(row, text=rec.date, width=115, anchor="w").grid(row=0, column=0, padx=10, pady=8, sticky="w")
            ctk.CTkLabel(row, text=rec.record_type, width=75, anchor="w", text_color=amount_color).grid(
                row=0, column=1, padx=10, pady=8, sticky="w"
            )
            ctk.CTkLabel(row, text=rec.category, width=120, anchor="w").grid(row=0, column=2, padx=10, pady=8, sticky="w")
            ctk.CTkLabel(
                row,
                text=f"{sign}{rec.amount:,}원",
                width=125,
                anchor="w",
                text_color=amount_color,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=3, padx=10, pady=8, sticky="w")
            ctk.CTkLabel(row, text=rec.memo or "-", anchor="w").grid(
                row=0, column=4, padx=10, pady=8, sticky="ew"
            )
            row.grid_columnconfigure(4, weight=1)

            ctk.CTkButton(
                row,
                text="삭제",
                width=64,
                height=28,
                fg_color="#8B2635",
                hover_color="#A83244",
                command=lambda i=real_idx: self._delete_transaction(i),
            ).grid(row=0, column=5, padx=10, pady=6)


class FixedExpensePage(BasePage):
    TITLE = "고정지출"

    def build(self):
        top_card = ctk.CTkFrame(self)
        top_card.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(top_card, text="고정지출 등록 / 수정", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, columnspan=5, sticky="w", padx=14, pady=(10, 6)
        )

        self.name_entry = ctk.CTkEntry(top_card, width=180, placeholder_text="항목명 (예: 월세, 통신비)")
        self.name_entry.grid(row=1, column=0, padx=(14, 6), pady=(0, 12))

        self.cat_combo = ctk.CTkComboBox(top_card, width=140, values=DEFAULT_CATEGORIES)
        self.cat_combo.set("주거/통신")
        self.cat_combo.grid(row=1, column=1, padx=6, pady=(0, 12))

        self.amount_entry = ctk.CTkEntry(top_card, width=150, placeholder_text="월 금액 (원)")
        self.amount_entry.grid(row=1, column=2, padx=6, pady=(0, 12))

        ctk.CTkButton(top_card, text="추가 / 수정", width=105, command=self._save_fixed).grid(
            row=1, column=3, padx=(6, 14), pady=(0, 12)
        )

        summary_bar = ctk.CTkFrame(self)
        summary_bar.pack(fill="x", padx=16, pady=4)
        self.total_label = ctk.CTkLabel(
            summary_bar,
            text="고정지출 총합: 0원",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.total_label.pack(anchor="w", padx=14, pady=10)

        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=16, pady=(6, 14))

    def _save_fixed(self):
        name = self.name_entry.get().strip()
        category = self.cat_combo.get().strip() or "기타"
        amount_str = self.amount_entry.get().strip().replace(",", "")

        if not name:
            messagebox.showwarning("입력 확인", "고정지출 이름을 입력해주세요.")
            return
        if not amount_str.isdigit() or int(amount_str) < 0:
            messagebox.showwarning("입력 확인", "금액은 0 이상의 숫자로 입력해주세요.")
            return

        amount = int(amount_str)
        if not self.app.fm.update_expense(name, amount):
            self.app.fm.add_expense(name, category, amount)

        self.name_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.app.refresh_all()

    def _delete_fixed(self, name):
        if self.app.fm.remove_expense(name):
            self.app.refresh_all()

    def refresh(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        total = self.app.fm.get_total_expense()
        self.total_label.configure(text=f"고정지출 총합: {total:,}원")

        items = self.app.fm.fixed_expenses
        if not items:
            ctk.CTkLabel(self.list_frame, text="등록된 고정지출이 없습니다.", text_color="gray").pack(pady=30)
            return

        for exp in items:
            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=exp.name, font=ctk.CTkFont(weight="bold"), anchor="w").grid(
                row=0, column=0, padx=14, pady=10, sticky="w"
            )
            ctk.CTkLabel(row, text=exp.category, width=130, anchor="w", text_color="gray").grid(
                row=0, column=1, padx=10, pady=10, sticky="w"
            )
            ctk.CTkLabel(row, text=f"{exp.amount:,}원", width=140, anchor="e", font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=2, padx=10, pady=10, sticky="e"
            )
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkButton(
                row,
                text="삭제",
                width=64,
                height=28,
                fg_color="#8B2635",
                hover_color="#A83244",
                command=lambda n=exp.name: self._delete_fixed(n),
            ).grid(row=0, column=3, padx=(6, 14), pady=8)


class BudgetPage(BasePage):
    TITLE = "예산"

    def build(self):
        # 전체 예산 설정
        top_card = ctk.CTkFrame(self)
        top_card.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(top_card, text="전체 예산 설정", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, columnspan=3, sticky="w", padx=14, pady=(10, 6)
        )
        self.total_budget_entry = ctk.CTkEntry(top_card, width=200, placeholder_text="전체 예산 (원)")
        self.total_budget_entry.grid(row=1, column=0, padx=(14, 8), pady=(0, 12))
        ctk.CTkButton(top_card, text="전체 예산 적용", width=120, command=self._set_total_budget).grid(
            row=1, column=1, padx=6, pady=(0, 12)
        )

        # 현황 & 경고 카드
        status_card = ctk.CTkFrame(self)
        status_card.pack(fill="x", padx=16, pady=6)

        self.summary_label = ctk.CTkLabel(
            status_card,
            text="전체 예산: 0원 | 고정지출: 0원 | 사용 가능 예산: 0원 | 현재 소비: 0원 | 남은 예산: 0원",
            font=ctk.CTkFont(size=13),
            wraplength=900,
            justify="left",
        )
        self.summary_label.pack(anchor="w", padx=14, pady=(12, 6))

        self.progress = ctk.CTkProgressBar(status_card)
        self.progress.pack(fill="x", padx=14, pady=(2, 6))
        self.progress.set(0)

        self.warning_label = ctk.CTkLabel(
            status_card,
            text="정상! 예산 범위 내입니다.",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.warning_label.pack(anchor="w", padx=14, pady=(0, 12))

        # 카테고리별 예산 설정 & 현황
        cat_card = ctk.CTkFrame(self)
        cat_card.pack(fill="both", expand=True, padx=16, pady=(6, 14))

        ctk.CTkLabel(cat_card, text="카테고리별 예산", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, columnspan=4, sticky="w", padx=14, pady=(10, 6)
        )

        self.cat_combo = ctk.CTkComboBox(cat_card, width=140, values=DEFAULT_CATEGORIES)
        self.cat_combo.set("식비")
        self.cat_combo.grid(row=1, column=0, padx=(14, 6), pady=(0, 10))

        self.cat_budget_entry = ctk.CTkEntry(cat_card, width=160, placeholder_text="카테고리 예산 (원)")
        self.cat_budget_entry.grid(row=1, column=1, padx=6, pady=(0, 10))

        ctk.CTkButton(cat_card, text="카테고리 예산 저장", width=140, command=self._set_category_budget).grid(
            row=1, column=2, padx=6, pady=(0, 10)
        )

        self.cat_list = ctk.CTkScrollableFrame(cat_card)
        self.cat_list.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=14, pady=(0, 12))
        cat_card.grid_rowconfigure(2, weight=1)
        cat_card.grid_columnconfigure(3, weight=1)

    def _set_total_budget(self):
        val = self.total_budget_entry.get().strip().replace(",", "")
        if not val.isdigit() or int(val) < 0:
            messagebox.showwarning("입력 확인", "전체 예산은 0 이상의 숫자로 입력해주세요.")
            return
        self.app.bm.total_budget = int(val)
        self.total_budget_entry.delete(0, tk.END)
        self.app.refresh_all()

    def _set_category_budget(self):
        category = self.cat_combo.get().strip()
        val = self.cat_budget_entry.get().strip().replace(",", "")
        if not category:
            return
        if not val.isdigit() or int(val) < 0:
            messagebox.showwarning("입력 확인", "카테고리 예산은 0 이상의 숫자로 입력해주세요.")
            return
        self.app.bm.set_category_budget(category, int(val))
        self.cat_budget_entry.delete(0, tk.END)
        self.app.refresh_all()

    def refresh(self):
        expenses = [r for r in self.app.dm.get_records() if r.record_type == "지출"]
        bm = self.app.bm

        total_budget = bm.total_budget
        fixed_total = bm.fixed_manager.get_total_expense()
        available = bm.get_available_budget()
        used = bm.get_total_used(expenses)
        remaining = bm.get_remaining_budget(expenses)
        rate = bm.get_total_usage_rate(expenses)
        warning_text = bm.get_total_warning(expenses)

        self.summary_label.configure(
            text=(
                f"전체 예산: {total_budget:,}원  |  "
                f"고정지출: {fixed_total:,}원  |  "
                f"사용 가능 예산: {available:,}원  |  "
                f"현재 소비: {used:,}원  |  "
                f"남은 예산: {remaining:,}원 ({rate:.1f}%)"
            )
        )
        self.progress.set(min(max(rate / 100.0, 0.0), 1.0))

        warn_color = "#FF6B6B" if rate >= 90 else ("#FFD166" if rate >= 75 else "#4ECDC4")
        self.warning_label.configure(text=warning_text, text_color=warn_color)

        for w in self.cat_list.winfo_children():
            w.destroy()

        if not bm.category_budgets:
            ctk.CTkLabel(self.cat_list, text="설정된 카테고리 예산이 없습니다.", text_color="gray").pack(pady=20)
            return

        for cat, budget in bm.category_budgets.items():
            c_used = bm.get_category_used(expenses, cat)
            c_rem = bm.get_category_remaining(expenses, cat)
            c_rate = bm.get_category_usage_rate(expenses, cat)
            c_warn = bm.get_category_warning(expenses, cat)

            row = ctk.CTkFrame(self.cat_list)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=f"[{cat}]", width=110, anchor="w", font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=0, padx=10, pady=8, sticky="w"
            )
            ctk.CTkLabel(row, text=f"예산 {budget:,}원 / 소비 {c_used:,}원 / 잔액 {c_rem:,}원", anchor="w").grid(
                row=0, column=1, padx=10, pady=8, sticky="ew"
            )
            row.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(row, text=f"{c_rate:.1f}% · {c_warn}", anchor="e").grid(
                row=0, column=2, padx=10, pady=8, sticky="e"
            )


# ==========================================
# 4. 메인 앱 (상단 가로줄 + 목차 + 설정 + 하단 가계부)
# ==========================================
class LedgerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("개인 소비 관리 가계부")
        self.geometry("1040x660")
        self.minsize(860, 540)

        self.current_theme = "Dark"
        ctk.set_appearance_mode(self.current_theme)
        ctk.set_default_color_theme("blue")

        # 백엔드 초기화
        self.dm = DataManager()
        self.fm = FixedExpenseManager()
        self.bm = BudgetManager(0, self.fm)
        self.dm.load_data()

        # ----- 맨 위 가로줄 (목차 탭 + 우측 요약 & 설정 버튼) -----
        top_bar = ctk.CTkFrame(self, height=52, corner_radius=0)
        top_bar.pack(fill="x", side="top")

        # 좌측 목차(메뉴) 버튼들
        self.nav_buttons = {}
        nav_left = ctk.CTkFrame(top_bar, fg_color="transparent")
        nav_left.pack(side="left", padx=12, pady=8)

        # 중앙/우측 실시간 요약 + 설정 버튼
        nav_right = ctk.CTkFrame(top_bar, fg_color="transparent")
        nav_right.pack(side="right", padx=12, pady=8)

        self.top_summary_label = ctk.CTkLabel(
            nav_right,
            text="수입 0원 | 지출 0원 | 잔액 0원",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.top_summary_label.pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            nav_right,
            text="⚙ 설정",
            width=82,
            height=32,
            fg_color="#3A3F4B",
            hover_color="#4B5262",
            command=self.open_settings,
        ).pack(side="left")

        # ----- 아래쪽 가계부 본문 영역 -----
        container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.pages = {}
        for page_class in (TransactionPage, FixedExpensePage, BudgetPage):
            name = page_class.TITLE
            page = page_class(container, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

            btn = ctk.CTkButton(
                nav_left,
                text=name,
                width=92,
                height=34,
                command=lambda n=name: self.show_page(n),
            )
            btn.pack(side="left", padx=4)
            self.nav_buttons[name] = btn

        self.show_page("내역")
        self.refresh_all()

    def open_settings(self):
        SettingsWindow(self)

    def show_page(self, name):
        self.pages[name].refresh()
        self.pages[name].tkraise()

        for tab_name, btn in self.nav_buttons.items():
            if tab_name == name:
                btn.configure(fg_color=("#1F6AA5", "#1F6AA5"))
            else:
                btn.configure(fg_color=("gray75", "#2B2D31"))

    def update_top_summary(self):
        records = self.dm.get_records()
        income = sum(r.amount for r in records if r.record_type == "수입")
        expense = sum(r.amount for r in records if r.record_type == "지출")
        balance = income - expense
        self.top_summary_label.configure(
            text=f"수입 +{income:,}원  |  지출 -{expense:,}원  |  차액 {balance:+,}원"
        )

    def refresh_all(self):
        self.update_top_summary()
        for page in self.pages.values():
            page.refresh()


if __name__ == "__main__":
    LedgerApp().mainloop()