
import os
import json
from datetime import date, datetime

import customtkinter as ctk

from data_manager import DataManager
from statistics_manager import StatisticsManager, FilteredData
from budget_manager import BudgetManager
from fixed_expense_manager import FixedExpenseManager
from user_manager import user_file, DATA_DIR

from gui_common import (
    BG,
    SIDEBAR,
    SIDEBAR_DEEP,
    SIDEBAR_HOVER,
    PRIMARY,
    SURFACE,
    TEXT,
    MUTED,
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    ALL_MONTHS,
    label,
    font,
    style_treeview,
    parse_amount,
    FormDialog
)

from screen.home_page import HomePage
from screen.record_page import RecordPage
from screen.budget_page import BudgetPage
from screen.statistics_page import StatsPage
from screen.fixed_page import FixedPage


class MainScreen(ctk.CTkFrame):

    PAGES = [
        ("home", "⌂  대시보드", "대시보드"),
        ("record", "▤  수입 · 지출 관리", "수입 · 지출 관리"),
        ("budget", "₩  예산 관리", "예산 관리"),
        ("statistics", "▥  소비 통계", "소비 통계"),
        ("fixed", "▣  고정지출 관리", "고정지출 관리"),
    ]

    def __init__(self, app, username):
        super().__init__(app, corner_radius=0, fg_color=BG)

        self.app = app
        self.username = username

        # 데이터 계층
        self.dm = DataManager(user_file(username, "data", "txt"))
        self.dm.load_data()

        self.fixed = FixedExpenseManager()
        self.budget = BudgetManager(0, self.fixed)

        self.settings_path = user_file(username, "settings", "json")
        self.load_settings()

        self.month = self.default_month()
        self.current = "home"
        self.nav_buttons = {}

        self._build_layout()
        self.show_page("home")

    # 설정 저장 / 불러오기
    def load_settings(self):
        try:
            with open(self.settings_path, encoding="utf-8") as f:
                data = json.load(f)

            self.budget.total_budget = int(
                data.get("total_budget", 0)
            )

            self.budget.category_budgets = {
                k: int(v)
                for k, v in data.get("category_budgets", {}).items()
            }

            for item in data.get("fixed", []):
                self.fixed.add_expense(
                    item["name"],
                    item["category"],
                    item["amount"]
                )

        except (OSError, ValueError, KeyError, TypeError):
            pass

    def save_settings(self):
        data = {
            "total_budget": self.budget.total_budget,
            "category_budgets": self.budget.category_budgets,
            "fixed": [
                {
                    "name": e.name,
                    "category": e.category,
                    "amount": e.amount
                }
                for e in self.fixed.fixed_expenses
            ],
        }

        os.makedirs(DATA_DIR, exist_ok=True)

        with open(self.settings_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    # 월 선택
    def months(self):
        return sorted(
            {r.date[:7] for r in self.dm.get_records()},
            reverse=True
        )

    def default_month(self):
        months = self.months()

        return (
            months[0]
            if months
            else date.today().strftime("%Y-%m")
        )

    def budget_month(self):
        """예산은 월 단위이므로 전체일 때 가장 최근 월 사용"""
        return (
            self.default_month()
            if self.month == ALL_MONTHS
            else self.month
        )

    def month_records(self):
        return [
            r for r in self.dm.get_records()
            if self.month == ALL_MONTHS
            or r.date.startswith(self.month)
        ]

    def stats(self):
        return StatisticsManager(
            FilteredData(self.month_records())
        )

    def budget_snapshot(self):
        month = self.budget_month()

        expenses = [
            r for r in self.dm.get_records()
            if r.record_type == "지출"
            and r.date.startswith(month)
        ]

        snap = {
            "month": month,
            "expenses": expenses,
            "error": None,
            "unset": self.budget.total_budget <= 0
        }

        try:
            snap["available"] = self.budget.get_available_budget()
            snap["used"] = self.budget.get_total_used(expenses)
            snap["remaining"] = self.budget.get_remaining_budget(expenses)
            snap["rate"] = self.budget.get_total_usage_rate(expenses)
            snap["warning"] = self.budget.get_total_warning(expenses)

        except ValueError as e:
            snap["error"] = str(e)

        return snap

    # 레이아웃
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(
            self,
            width=232,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        label(
            sidebar,
            "💰 MY 가계부",
            23,
            True,
            "white"
        ).pack(pady=(34, 36))

        for key, text, _title in self.PAGES:
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                height=46,
                corner_radius=8,
                anchor="w",
                fg_color="transparent",
                hover_color=SIDEBAR_HOVER,
                text_color="white",
                font=font(15),
                command=lambda k=key: self.show_page(k)
            )

            btn.pack(fill="x", padx=12, pady=4)
            self.nav_buttons[key] = btn

        # 하단: 로그아웃
        ctk.CTkButton(
            sidebar,
            text="로그아웃",
            height=40,
            fg_color=SIDEBAR_DEEP,
            hover_color="#123B60",
            font=font(14),
            command=self.app.show_login
        ).pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=(10, 22)
        )

        # 테마 전환
        mode = ctk.CTkSegmentedButton(
            sidebar,
            values=["Light", "Dark"],
            font=font(12),
            selected_color=SIDEBAR_HOVER,
            selected_hover_color=SIDEBAR_HOVER,
            unselected_color=SIDEBAR_DEEP,
            unselected_hover_color="#1D5A8E",
            text_color="white",
            command=self._on_theme
        )

        mode.set(ctk.get_appearance_mode())

        mode.pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=(0, 10)
        )

        label(
            sidebar,
            f"👤  {self.username} 님",
            13,
            color="#DCEBFA"
        ).pack(
            side="bottom",
            anchor="w",
            padx=18,
            pady=(0, 12)
        )

        # 오른쪽 콘텐츠 영역
        content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=BG
        )

        content.grid(row=0, column=1, sticky="nsew")

        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)

        # 상단 헤더
        header = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=32,
            pady=(26, 8)
        )

        self.title_lbl = label(header, "", 28, True)
        self.title_lbl.pack(side="left")

        self.month_menu = ctk.CTkOptionMenu(
            header,
            values=[ALL_MONTHS],
            width=130,
            height=36,
            font=font(13),
            dropdown_font=font(13),
            fg_color=SURFACE,
            text_color=TEXT,
            button_color=PRIMARY,
            button_hover_color=SIDEBAR_HOVER,
            command=self._on_month
        )

        self.month_menu.pack(side="right")

        label(
            header,
            "기간",
            13,
            color=MUTED
        ).pack(side="right", padx=(0, 10))

        # 페이지 표시 영역
        self.body = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        self.body.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=32,
            pady=(6, 24)
        )

    # 테마 변경
    def _on_theme(self, mode):
        ctk.set_appearance_mode(mode)

        self.after(
            60,
            lambda: self.show_page(self.current)
        )

    # 월 변경
    def _on_month(self, value):
        self.month = value
        self.show_page(self.current)

    def _refresh_month_menu(self):
        months = self.months()

        if self.month != ALL_MONTHS and self.month not in months:
            months = sorted(
                set(months) | {self.month},
                reverse=True
            )

        self.month_menu.configure(
            values=[ALL_MONTHS] + months
        )

        self.month_menu.set(self.month)

    # 화면 전환
    def show_page(self, key):
        self.current = key

        for w in self.body.winfo_children():
            w.destroy()

        titles = {
            k: t for k, _, t in self.PAGES
        }

        self.title_lbl.configure(text=titles[key])

        self._refresh_month_menu()

        for k, btn in self.nav_buttons.items():
            btn.configure(
                fg_color=(
                    SIDEBAR_HOVER
                    if k == key
                    else "transparent"
                )
            )

        style_treeview()

        page = {
            "home": HomePage,
            "record": RecordPage,
            "budget": BudgetPage,
            "statistics": StatsPage,
            "fixed": FixedPage
        }[key](self.body, self)

        page.pack(fill="both", expand=True)

    # 내역 추가 / 수정 대화상자
    def open_record_dialog(self, index=None):
        editing = index is not None

        r = (
            self.dm.get_records()[index]
            if editing
            else None
        )

        categories = {}

        for t, defaults in (
            ("지출", EXPENSE_CATEGORIES),
            ("수입", INCOME_CATEGORIES)
        ):
            extra = sorted({
                x.category
                for x in self.dm.get_records()
                if x.record_type == t
                and x.category not in defaults
            })

            categories[t] = defaults + extra

        fields = [
            {
                "key": "type",
                "label": "종류",
                "kind": "segment",
                "values": ["지출", "수입"],
                "default": r.record_type if r else "지출"
            },
            {
                "key": "date",
                "label": "날짜 (YYYY-MM-DD)",
                "default": (
                    r.date
                    if r
                    else date.today().isoformat()
                )
            },
            {
                "key": "category",
                "label": "카테고리 (직접 입력도 가능)",
                "kind": "combo",
                "values_by": ("type", categories),
                "default": r.category if r else None
            },
            {
                "key": "amount",
                "label": "금액 (원)",
                "default": str(r.amount) if r else "",
                "placeholder": "예: 12000"
            },
            {
                "key": "memo",
                "label": "메모 (선택)",
                "default": r.memo if r else "",
                "placeholder": "예: 점심 식사"
            },
        ]

        def submit(v):
            try:
                day = datetime.strptime(
                    v["date"].strip(),
                    "%Y-%m-%d"
                ).strftime("%Y-%m-%d")

            except ValueError:
                return "날짜는 2026-11-16 형식으로 입력해 주세요."

            category = v["category"].strip()

            if not category:
                return "카테고리를 입력해 주세요."

            amount = parse_amount(v["amount"])

            if amount is None:
                return "금액은 0보다 큰 숫자로 입력해 주세요."

            memo = v["memo"].strip()

            if editing:
                ok = self.dm.update_record(
                    index,
                    day,
                    v["type"],
                    category,
                    amount,
                    memo
                )

            else:
                ok = self.dm.add_record(
                    day,
                    v["type"],
                    category,
                    amount,
                    memo
                )

            if not ok:
                return "입력값을 확인해 주세요."

            self.dm.save_data()

            if self.month != ALL_MONTHS:
                self.month = day[:7]

            self.show_page(self.current)

            return None

        FormDialog(
            self.winfo_toplevel(),
            "내역 수정" if editing else "내역 추가",
            fields,
            submit,
            subtitle="수입과 지출을 간단히 기록해 보세요."
        )
