
import tkinter.messagebox as messagebox

import customtkinter as ctk

from gui_common import (
    ScrollPage,
    card,
    label,
    font,
    primary_button,
    ghost_button,
    section_title,
    empty_state,
    stat_card,
    progress_bar,
    usage_color,
    won,
    parse_amount,
    FormDialog,
    EXPENSE_CATEGORIES,
    EXPENSE,
    INCOME,
    PRIMARY,
    TEXT,
    MUTED,
    SOFT
)


class BudgetPage(ScrollPage):

    def __init__(self, parent, ctx):
        super().__init__(parent, ctx)

        self.snap = snap = ctx.budget_snapshot()
        bm = ctx.budget

        # 전체 예산
        top = card(self)
        top.pack(fill="x", pady=(2, 0))

        head = ctk.CTkFrame(top, fg_color="transparent")
        head.pack(fill="x", padx=22, pady=(18, 4))

        label(head, f"{snap['month']} 전체 예산", 17, True).pack(side="left")

        primary_button(
            head, "저장", self.save_total, width=70
        ).pack(side="right")

        self.total_entry = ctk.CTkEntry(
            head,
            width=170,
            height=38,
            font=font(13),
            justify="right",
            placeholder_text="총 예산 (원)"
        )
        self.total_entry.pack(side="right", padx=(0, 8))

        if bm.total_budget:
            self.total_entry.insert(0, f"{bm.total_budget:,}")

        self.total_entry.bind(
            "<Return>",
            lambda e: self.save_total()
        )

        self.msg = label(top, "", 12, color=EXPENSE)
        self.msg.pack(anchor="e", padx=22)

        if snap["error"]:
            label(
                top,
                "⚠  " + snap["error"] + " 고정지출 또는 총 예산을 조정해 주세요.",
                13, True, EXPENSE
            ).pack(anchor="w", padx=22, pady=(6, 20))

        elif snap["unset"]:
            label(
                top,
                "총 예산을 입력하고 저장하면 사용률과 경고가 표시돼요.",
                13,
                color=MUTED
            ).pack(anchor="w", padx=22, pady=(6, 20))

        else:
            grid = ctk.CTkFrame(top, fg_color="transparent")
            grid.pack(fill="x", padx=22, pady=(8, 8))
            grid.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="b")

            items = [
                ("전체 예산", won(bm.total_budget), TEXT),
                ("고정지출", "-" + won(ctx.fixed.get_total_expense()), EXPENSE),
                ("사용 가능 예산", won(snap["available"]), PRIMARY),
                (
                    "남은 예산",
                    won(snap["remaining"]),
                    INCOME if snap["remaining"] >= 0 else EXPENSE
                )
            ]

            for c, (t, v, col) in enumerate(items):
                box = ctk.CTkFrame(
                    grid,
                    fg_color=SOFT,
                    corner_radius=10
                )
                box.grid(row=0, column=c, sticky="ew", padx=4)

                label(
                    box, t, 12, color=MUTED
                ).pack(anchor="w", padx=14, pady=(10, 0))

                label(
                    box, v, 16, True, col
                ).pack(anchor="w", padx=14, pady=(2, 10))

            rate = snap["rate"]

            row = ctk.CTkFrame(top, fg_color="transparent")
            row.pack(fill="x", padx=22, pady=(10, 6))

            label(
                row, f"현재 소비 {won(snap['used'])}", 14, True
            ).pack(side="left")

            label(
                row, f"{rate:.1f}%", 14, True, usage_color(rate)
            ).pack(side="right")

            progress_bar(top, rate).pack(fill="x", padx=22)

            label(
                top,
                snap["warning"],
                13,
                True,
                usage_color(rate)
            ).pack(anchor="w", padx=22, pady=(10, 20))

        # 카테고리별 예산
        cc = card(self)
        cc.pack(fill="x", pady=(16, 8))

        section_title(
            cc,
            "카테고리별 예산",
            lambda p: primary_button(
                p,
                "+ 카테고리 예산",
                lambda: self.open_category_dialog(),
                width=130
            )
        ).pack(fill="x", padx=22, pady=(18, 6))

        if not bm.category_budgets:
            empty_state(
                cc,
                "설정된 카테고리 예산이 없어요",
                "식비·교통비처럼 항목별 한도를 정해 보세요."
            ).pack()

        for cat, budget in bm.category_budgets.items():
            self._category_row(cc, cat, budget)

        ctk.CTkFrame(
            cc,
            height=10,
            fg_color="transparent"
        ).pack()

    def _category_row(self, parent, cat, budget):
        bm = self.ctx.budget
        expenses = self.snap["expenses"]

        used = bm.get_category_used(expenses, cat)
        rate = bm.get_category_usage_rate(expenses, cat)
        remaining = bm.get_category_remaining(expenses, cat)
        color = usage_color(rate)

        box = ctk.CTkFrame(
            parent,
            fg_color=SOFT,
            corner_radius=10
        )
        box.pack(fill="x", padx=22, pady=6)

        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(12, 6))

        label(top, cat, 15, True).pack(side="left")

        ghost_button(
            top,
            "삭제",
            lambda c=cat: self.delete_category(c),
            width=56,
            danger=True
        ).pack(side="right")

        ghost_button(
            top,
            "수정",
            lambda c=cat: self.open_category_dialog(c),
            width=56
        ).pack(side="right", padx=(0, 6))

        label(
            top, f"{rate:.0f}%", 14, True, color
        ).pack(side="right", padx=14)

        progress_bar(box, rate).pack(fill="x", padx=16)

        info = ctk.CTkFrame(box, fg_color="transparent")
        info.pack(fill="x", padx=16, pady=(8, 12))

        label(
            info,
            f"{won(used)} / {won(budget)}   ·   남은 {won(remaining)}",
            12,
            color=MUTED
        ).pack(side="left")

        label(
            info,
            bm.get_category_warning(expenses, cat),
            12,
            True,
            color
        ).pack(side="right")

    def save_total(self):
        value = parse_amount(
            self.total_entry.get(),
            allow_zero=True
        )

        if value is None:
            self.msg.configure(
                text="총 예산은 0 이상의 숫자로 입력해 주세요."
            )
            return

        self.ctx.budget.total_budget = value
        self.ctx.save_settings()
        self.ctx.show_page("budget")

    def open_category_dialog(self, category=None):
        ctx = self.ctx

        used = sorted({
            r.category
            for r in ctx.dm.get_records()
            if r.record_type == "지출"
        })

        options = EXPENSE_CATEGORIES + [
            c for c in used if c not in EXPENSE_CATEGORIES
        ]

        current = ctx.budget.category_budgets.get(category, 0)

        fields = [
            {
                "key": "category",
                "label": "카테고리 (직접 입력도 가능)",
                "kind": "combo",
                "values": options,
                "default": category
            },
            {
                "key": "amount",
                "label": "월 예산 (원)",
                "placeholder": "예: 300000",
                "default": str(current) if category else ""
            }
        ]

        if category:
            fields[0] = {
                "key": "category",
                "label": "카테고리",
                "default": category,
                "readonly": True
            }

        def submit(v):
            cat = v["category"].strip()

            amount = parse_amount(
                v["amount"],
                allow_zero=True
            )

            if not cat:
                return "카테고리를 입력해 주세요."

            if amount is None:
                return "예산은 0 이상의 숫자로 입력해 주세요."

            ctx.budget.set_category_budget(cat, amount)
            ctx.save_settings()
            ctx.show_page("budget")

            return None

        FormDialog(
            ctx.winfo_toplevel(),
            "카테고리 예산",
            fields,
            submit,
            subtitle="항목별 한도를 정하면 사용률에 따라 경고해 드려요."
        )

    def delete_category(self, category):
        if messagebox.askyesno(
            "삭제",
            f"'{category}' 예산을 삭제할까요?"
        ):
            self.ctx.budget.category_budgets.pop(category, None)
            self.ctx.save_settings()
            self.ctx.show_page("budget")
