
import customtkinter as ctk

from gui_common import (
    INCOME,
    EXPENSE,
    PRIMARY,
    MUTED,
    ScrollPage,
    label,
    card,
    won,
    primary_button,
    ghost_button,
    section_title,
    empty_state,
    stat_card,
    transaction_row,
    progress_bar,
    usage_color
)

from gui_common import ALL_MONTHS


class HomePage(ScrollPage):

    def __init__(self, parent, ctx):
        super().__init__(parent, ctx)

        s = ctx.stats().get_statistics()

        period = (
            "전체 기간"
            if ctx.month == ALL_MONTHS
            else ctx.month
        )

        # 상단 제목 및 내역 추가 버튼
        top = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        top.pack(fill="x", pady=(4, 14))

        label(
            top,
            f"나의 소비 현황  ·  {period}",
            18,
            True
        ).pack(side="left")

        primary_button(
            top,
            "+ 내역 추가",
            ctx.open_record_dialog
        ).pack(side="right")

        # 수입 / 지출 / 남은 금액 카드
        cards = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        cards.pack(fill="x")

        cards.grid_columnconfigure(
            (0, 1, 2),
            weight=1,
            uniform="c"
        )

        remaining = s["remaining_amount"]

        stat_card(
            cards,
            "총 수입",
            won(s["total_income"]),
            INCOME
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        stat_card(
            cards,
            "총 지출",
            won(s["total_expense"]),
            EXPENSE,
            f"수입 대비 {s['total_expense_rate']}%"
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=8
        )

        stat_card(
            cards,
            "남은 금액",
            won(remaining),
            PRIMARY if remaining >= 0 else EXPENSE,
            "지출이 수입을 넘었어요"
            if remaining < 0 else None
        ).grid(
            row=0,
            column=2,
            sticky="ew",
            padx=(8, 0)
        )

        # 예산 현황
        snap = ctx.budget_snapshot()

        bc = card(self)
        bc.pack(fill="x", pady=(16, 0))

        head = ctk.CTkFrame(
            bc,
            fg_color="transparent"
        )
        head.pack(
            fill="x",
            padx=22,
            pady=(18, 4)
        )

        label(
            head,
            f"{snap['month']} 예산 현황",
            16,
            True
        ).pack(side="left")

        ghost_button(
            head,
            "예산 관리 →",
            lambda: ctx.show_page("budget"),
            width=110
        ).pack(side="right")

        if snap["error"]:

            label(
                bc,
                snap["error"],
                13,
                color=EXPENSE
            ).pack(
                anchor="w",
                padx=22,
                pady=(4, 20)
            )

        elif snap["unset"]:

            label(
                bc,
                "아직 예산이 없어요. 예산 관리에서 이번 달 총 예산을 설정해 보세요.",
                13,
                color=MUTED
            ).pack(
                anchor="w",
                padx=22,
                pady=(4, 20)
            )

        else:

            rate = snap["rate"]

            label(
                bc,
                f"{won(snap['used'])} / {won(snap['available'])}  ({rate:.1f}%)",
                14,
                True
            ).pack(
                anchor="w",
                padx=22,
                pady=(4, 8)
            )

            progress_bar(
                bc,
                rate
            ).pack(
                fill="x",
                padx=22
            )

            label(
                bc,
                snap["warning"],
                13,
                True,
                usage_color(rate)
            ).pack(
                anchor="w",
                padx=22,
                pady=(10, 18)
            )

        # 최근 내역
        rc = card(self)
        rc.pack(fill="x", pady=(16, 8))

        section_title(
            rc,
            "최근 내역"
        ).pack(
            fill="x",
            padx=22,
            pady=(18, 6)
        )

        recent = sorted(
            enumerate(ctx.month_records()),
            key=lambda t: (t[1].date, t[0]),
            reverse=True
        )[:6]

        if not recent:

            empty_state(
                rc,
                "아직 기록이 없어요",
                "오른쪽 위 '+ 내역 추가'로 첫 내역을 남겨 보세요."
            ).pack()

        for _, r in recent:
            transaction_row(
                rc,
                r
            ).pack(
                fill="x",
                padx=22,
                pady=7
            )

        ctk.CTkFrame(
            rc,
            height=8,
            fg_color="transparent"
        ).pack()
