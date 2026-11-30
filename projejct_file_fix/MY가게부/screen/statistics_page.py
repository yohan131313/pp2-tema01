
import customtkinter as ctk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter

from gui_common import (
    ScrollPage,
    card,
    label,
    stat_card,
    empty_state,
    won,
    pick,
    TEXT,
    SURFACE,
    MUTED,
    TRACK,
    PRIMARY,
    INCOME,
    EXPENSE,
    CHART_COLORS,
    UNUSED_COLOR
)


class StatsPage(ScrollPage):

    def __init__(self, parent, ctx):
        super().__init__(parent, ctx)

        self.s = s = ctx.stats().get_statistics()
        records = ctx.dm.get_records()

        # 상단 통계 카드
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", pady=(2, 0))
        cards.grid_columnconfigure((0, 1, 2), weight=1, uniform="c")

        stat_card(
            cards, "총 수입", won(s["total_income"]), INCOME
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        stat_card(
            cards,
            "총 지출",
            won(s["total_expense"]),
            EXPENSE,
            f"수입 대비 {s['total_expense_rate']}%"
        ).grid(row=0, column=1, sticky="ew", padx=8)

        if s["overspent_amount"] > 0:
            stat_card(
                cards,
                "초과 지출",
                won(s["overspent_amount"]),
                EXPENSE,
                "수입보다 많이 썼어요"
            ).grid(row=0, column=2, sticky="ew", padx=(8, 0))
        else:
            stat_card(
                cards,
                "미사용 금액",
                won(s["remaining_amount"]),
                PRIMARY,
                f"수입의 {s['remaining_rate']}%"
            ).grid(row=0, column=2, sticky="ew", padx=(8, 0))

        # 차트 및 통계 영역
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", pady=(16, 8))
        grid.grid_columnconfigure((0, 1), weight=1, uniform="g")

        # 1행: 도넛 차트 / 월별 막대 차트
        self._chart_card(
            grid, 0, 0, "카테고리별 지출 비율", self._draw_pie
        )

        self._chart_card(
            grid, 0, 1, "월별 수입 · 지출", self._draw_bars
        )

        # 2행: 카테고리 순위 / 월별 요약
        self._category_card(grid).grid(
            row=1, column=0, sticky="nsew",
            padx=(0, 8), pady=(16, 0)
        )

        self._monthly_card(grid, records).grid(
            row=1, column=1, sticky="nsew",
            padx=(8, 0), pady=(16, 0)
        )

    # 차트 공통 함수
    def _chart_card(self, grid, r, c, title, draw):
        box = card(grid)

        box.grid(
            row=r,
            column=c,
            sticky="nsew",
            padx=(0, 8) if c == 0 else (8, 0)
        )

        label(
            box, title, 16, True
        ).pack(anchor="w", padx=22, pady=(18, 4))

        draw(box)

    def _canvas(self, parent, fig):
        canvas = FigureCanvasTkAgg(fig, master=parent)

        widget = canvas.get_tk_widget()
        widget.configure(
            bg=pick(SURFACE),
            highlightthickness=0
        )

        canvas.draw()

        widget.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

    def _new_fig(self):
        fig = Figure(figsize=(4.4, 3.7), dpi=100)
        fig.patch.set_facecolor(pick(SURFACE))
        return fig

    def _category_colors(self):
        ranked = sorted(
            self.s["category_expenses"].items(),
            key=lambda kv: kv[1],
            reverse=True
        )

        colors = {
            name: CHART_COLORS[i % len(CHART_COLORS)]
            for i, (name, _) in enumerate(ranked)
        }

        return colors, ranked

    # 카테고리별 지출 도넛 차트
    def _draw_pie(self, parent):
        s = self.s
        fg = pick(TEXT)
        bg = pick(SURFACE)

        if s["pie_data"] is None:

            if s["overspent_amount"] > 0:
                msg = "지출이 수입보다 많아요"
                hint = (
                    f"{won(s['overspent_amount'])} 초과 · "
                    "원형 그래프를 만들 수 없어요"
                )
                col = EXPENSE

            elif s["total_income"] == 0 and s["total_expense"] > 0:
                msg = "수입 내역이 없어요"
                hint = "수입을 기록하면 비율 그래프가 나타나요"
                col = MUTED

            else:
                msg = "표시할 데이터가 없어요"
                hint = "내역을 추가하면 그래프가 나타나요"
                col = MUTED

            box = ctk.CTkFrame(
                parent,
                fg_color="transparent",
                height=300
            )
            box.pack(fill="both", expand=True)

            label(box, "📊", 40).pack(pady=(60, 8))
            label(box, msg, 15, True, col).pack()
            label(box, hint, 12, color=MUTED).pack(pady=(4, 0))

            return

        colors, ranked = self._category_colors()

        names = [n for n, _ in ranked]
        values = [v for _, v in ranked]
        palette = [colors[n] for n in names]

        if "미사용 금액" in s["pie_data"]:
            names.append("미사용 금액")
            values.append(s["pie_data"]["미사용 금액"])
            palette.append(UNUSED_COLOR)

        fig = self._new_fig()
        ax = fig.add_subplot(111)

        wedges, _t, autos = ax.pie(
            values,
            colors=palette,
            startangle=90,
            counterclock=False,
            autopct=lambda p: f"{p:.0f}%" if p >= 6 else "",
            pctdistance=0.79,
            wedgeprops=dict(
                width=0.42,
                edgecolor=bg,
                linewidth=2
            )
        )

        for t in autos:
            t.set_color("white")
            t.set_fontsize(9)
            t.set_fontweight("bold")

        ax.text(
            0, 0.08,
            "수입 대비 지출",
            ha="center",
            va="center",
            fontsize=9,
            color=pick(MUTED)
        )

        ax.text(
            0, -0.12,
            f"{s['total_expense_rate']}%",
            ha="center",
            va="center",
            fontsize=17,
            fontweight="bold",
            color=fg
        )

        ax.legend(
            wedges,
            names,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.04),
            ncol=3,
            frameon=False,
            fontsize=9,
            labelcolor=fg,
            columnspacing=1.2,
            handlelength=1
        )

        fig.subplots_adjust(
            left=0.02,
            right=0.98,
            top=0.98,
            bottom=0.17
        )

        self._canvas(parent, fig)

    # 월별 수입·지출 막대 차트
    def _draw_bars(self, parent):
        fg = pick(TEXT)
        muted = pick(MUTED)
        bg = pick(SURFACE)

        monthly = self._monthly_totals(
            self.ctx.dm.get_records()
        )

        if not monthly:
            box = ctk.CTkFrame(
                parent,
                fg_color="transparent",
                height=300
            )
            box.pack(fill="both", expand=True)

            label(box, "📈", 40).pack(pady=(60, 8))
            label(
                box, "표시할 데이터가 없어요", 15, True, MUTED
            ).pack()

            return

        recent = sorted(monthly.items())[-6:]
        xs = list(range(len(recent)))

        fig = self._new_fig()
        ax = fig.add_subplot(111)
        ax.set_facecolor(bg)

        ax.bar(
            [x - 0.2 for x in xs],
            [v["수입"] for _, v in recent],
            width=0.38,
            color=INCOME,
            label="수입"
        )

        ax.bar(
            [x + 0.2 for x in xs],
            [v["지출"] for _, v in recent],
            width=0.38,
            color=EXPENSE,
            label="지출"
        )

        ax.set_xticks(xs)

        ax.set_xticklabels(
            [m[2:].replace("-", ".") for m, _ in recent],
            color=fg,
            fontsize=9
        )

        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda v, _: f"{v / 10000:,.0f}만")
        )

        ax.tick_params(
            axis="y",
            colors=muted,
            labelsize=8,
            length=0
        )

        ax.tick_params(axis="x", length=0)

        ax.grid(
            axis="y",
            color=pick(TRACK),
            linewidth=0.8
        )

        ax.set_axisbelow(True)

        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.1),
            ncol=2,
            frameon=False,
            fontsize=9,
            labelcolor=fg
        )

        fig.subplots_adjust(
            left=0.14,
            right=0.97,
            top=0.96,
            bottom=0.2
        )

        self._canvas(parent, fig)

    @staticmethod
    def _monthly_totals(records):
        monthly = {}

        for r in records:
            m = monthly.setdefault(
                r.date[:7],
                {"수입": 0, "지출": 0}
            )

            m[r.record_type] += r.amount

        return monthly

    # 카테고리별 지출 순위
    def _category_card(self, parent):
        s = self.s

        box = card(parent)

        label(
            box, "카테고리별 지출", 16, True
        ).pack(anchor="w", padx=22, pady=(18, 8))

        colors, ranked = self._category_colors()

        if not ranked:
            empty_state(
                box, "지출 내역이 없어요"
            ).pack()

            return box

        for name, amount in ranked:
            rate = s["expense_rates"].get(name, 0)

            row = ctk.CTkFrame(
                box,
                fg_color="transparent"
            )
            row.pack(fill="x", padx=22, pady=6)

            ctk.CTkFrame(
                row,
                width=10,
                height=10,
                corner_radius=5,
                fg_color=colors[name]
            ).pack(side="left", padx=(0, 10))

            label(
                row, name, 14, True
            ).pack(side="left")

            label(
                row,
                f"{won(amount)}  ·  {rate}%",
                13,
                color=MUTED
            ).pack(side="right")

            bar = ctk.CTkProgressBar(
                box,
                height=8,
                corner_radius=4,
                fg_color=TRACK,
                progress_color=colors[name]
            )

            bar.set(max(0, min(rate / 100, 1)))
            bar.pack(fill="x", padx=22)

        if s["total_income"] == 0:
            label(
                box,
                "※ 수입 내역이 없어 비율을 계산할 수 없어요.",
                12,
                color=MUTED
            ).pack(anchor="w", padx=22, pady=(10, 0))

        ctk.CTkFrame(
            box,
            height=16,
            fg_color="transparent"
        ).pack()

        return box

    # 월별 요약
    def _monthly_card(self, parent, records):
        box = card(parent)

        label(
            box, "월별 요약", 16, True
        ).pack(anchor="w", padx=22, pady=(18, 8))

        monthly = self._monthly_totals(records)

        if not monthly:
            empty_state(
                box, "내역이 없어요"
            ).pack()

            return box

        table = ctk.CTkFrame(
            box,
            fg_color="transparent"
        )
        table.pack(fill="x", padx=22, pady=(0, 16))

        table.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        for c, h in enumerate(("월", "수입", "지출", "잔액")):
            label(
                table,
                h,
                12,
                True,
                MUTED,
                anchor="w" if c == 0 else "e"
            ).grid(
                row=0,
                column=c,
                sticky="ew",
                pady=(0, 6)
            )

        for r, (m, v) in enumerate(
            sorted(monthly.items(), reverse=True)[:12],
            start=1
        ):
            net = v["수입"] - v["지출"]

            label(
                table, m, 13, True, anchor="w"
            ).grid(row=r, column=0, sticky="ew", pady=5)

            label(
                table, f"{v['수입']:,}", 13,
                color=INCOME, anchor="e"
            ).grid(row=r, column=1, sticky="ew")

            label(
                table, f"{v['지출']:,}", 13,
                color=EXPENSE, anchor="e"
            ).grid(row=r, column=2, sticky="ew")

            label(
                table,
                f"{net:,}",
                13,
                True,
                PRIMARY if net >= 0 else EXPENSE,
                anchor="e"
            ).grid(row=r, column=3, sticky="ew")

        return box
