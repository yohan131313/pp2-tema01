
import tkinter.messagebox as messagebox

import customtkinter as ctk

from gui_common import (
    ScrollPage,
    card,
    label,
    font,
    stat_card,
    empty_state,
    primary_button,
    ghost_button,
    won,
    parse_amount,
    FormDialog,
    FIXED_CATEGORIES,
    EXPENSE,
    PRIMARY,
    SOFT,
    SURFACE,
    MUTED
)


class FixedPage(ScrollPage):

    def __init__(self, parent, ctx):
        super().__init__(parent, ctx)

        fm = ctx.fixed
        total = fm.get_total_expense()

        # 상단 통계 카드
        cards = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=(2, 0))

        cards.grid_columnconfigure(
            (0, 1),
            weight=1,
            uniform="c"
        )

        stat_card(
            cards,
            "월 고정지출 합계",
            won(total),
            EXPENSE
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        share = (
            f"총 예산의 {total / ctx.budget.total_budget * 100:.1f}%"
            if ctx.budget.total_budget
            else "총 예산 미설정"
        )

        stat_card(
            cards,
            "등록된 항목",
            f"{len(fm.fixed_expenses)}개",
            PRIMARY,
            share
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(8, 0)
        )

        # 고정지출 추가 폼
        form = card(self)
        form.pack(fill="x", pady=(16, 0))

        label(
            form,
            "고정지출 추가",
            16,
            True
        ).pack(anchor="w", padx=22, pady=(18, 8))

        row = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        row.pack(fill="x", padx=22)

        self.name = ctk.CTkEntry(
            row,
            placeholder_text="이름 (예: 월세)",
            width=180,
            height=38,
            font=font(13)
        )
        self.name.pack(side="left")

        self.category = ctk.CTkComboBox(
            row,
            values=FIXED_CATEGORIES,
            width=130,
            height=38,
            font=font(13),
            dropdown_font=font(13)
        )

        self.category.set(FIXED_CATEGORIES[0])
        self.category.pack(side="left", padx=10)

        self.amount = ctk.CTkEntry(
            row,
            placeholder_text="금액 (원)",
            width=150,
            height=38,
            font=font(13),
            justify="right"
        )
        self.amount.pack(side="left")

        primary_button(
            row,
            "+ 추가",
            self.add,
            width=90
        ).pack(side="left", padx=10)

        self.amount.bind(
            "<Return>",
            lambda e: self.add()
        )

        self.msg = label(
            form,
            "",
            12,
            color=EXPENSE
        )
        self.msg.pack(
            anchor="w",
            padx=22,
            pady=(6, 14)
        )

        # 고정지출 목록
        lc = card(self)
        lc.pack(fill="x", pady=(16, 8))

        label(
            lc,
            "고정지출 목록",
            16,
            True
        ).pack(anchor="w", padx=22, pady=(18, 6))

        if not fm.fixed_expenses:
            empty_state(
                lc,
                "등록된 고정지출이 없어요",
                "월세·통신비·구독료처럼 매달 나가는 돈을 등록해 보세요."
            ).pack()

        for e in fm.fixed_expenses:

            item = ctk.CTkFrame(
                lc,
                fg_color=SOFT,
                corner_radius=10
            )
            item.pack(fill="x", padx=22, pady=5)

            label(
                item,
                e.name,
                15,
                True
            ).pack(
                side="left",
                padx=(16, 10),
                pady=14
            )

            chip = ctk.CTkFrame(
                item,
                fg_color=SURFACE,
                corner_radius=10
            )
            chip.pack(side="left")

            label(
                chip,
                e.category,
                12,
                color=MUTED
            ).pack(padx=10, pady=2)

            ghost_button(
                item,
                "삭제",
                lambda n=e.name: self.remove(n),
                width=56,
                danger=True
            ).pack(
                side="right",
                padx=(6, 12)
            )

            ghost_button(
                item,
                "수정",
                lambda n=e.name, a=e.amount: self.edit(n, a),
                width=56
            ).pack(side="right")

            label(
                item,
                won(e.amount),
                15,
                True,
                EXPENSE
            ).pack(side="right", padx=14)

        ctk.CTkFrame(
            lc,
            height=12,
            fg_color="transparent"
        ).pack()

    # 고정지출 추가
    def add(self):
        name = self.name.get().strip()

        amount = parse_amount(
            self.amount.get(),
            allow_zero=True
        )

        if not name:
            self.msg.configure(
                text="이름을 입력해 주세요."
            )

        elif any(
            e.name == name
            for e in self.ctx.fixed.fixed_expenses
        ):
            self.msg.configure(
                text="같은 이름의 고정지출이 이미 있어요."
            )

        elif amount is None:
            self.msg.configure(
                text="금액은 0 이상의 숫자로 입력해 주세요."
            )

        else:
            self.ctx.fixed.add_expense(
                name,
                self.category.get().strip() or "기타",
                amount
            )

            self.ctx.save_settings()
            self.ctx.show_page("fixed")

    # 고정지출 수정
    def edit(self, name, amount):

        fields = [
            {
                "key": "name",
                "label": "이름",
                "default": name,
                "readonly": True
            },
            {
                "key": "amount",
                "label": "새 금액 (원)",
                "default": str(amount)
            }
        ]

        def submit(v):
            value = parse_amount(
                v["amount"],
                allow_zero=True
            )

            if value is None:
                return "금액은 0 이상의 숫자로 입력해 주세요."

            self.ctx.fixed.update_expense(
                name,
                value
            )

            self.ctx.save_settings()
            self.ctx.show_page("fixed")

            return None

        FormDialog(
            self.ctx.winfo_toplevel(),
            "고정지출 수정",
            fields,
            submit
        )

    # 고정지출 삭제
    def remove(self, name):

        if messagebox.askyesno(
            "삭제",
            f"'{name}' 고정지출을 삭제할까요?"
        ):
            self.ctx.fixed.remove_expense(name)

            self.ctx.save_settings()
            self.ctx.show_page("fixed")
