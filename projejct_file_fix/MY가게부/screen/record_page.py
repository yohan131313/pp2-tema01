
import tkinter.messagebox as messagebox

import customtkinter as ctk
from tkinter import ttk

from gui_common import (
    SURFACE, TEXT, PRIMARY, SIDEBAR_HOVER,
    INCOME, EXPENSE, MUTED,
    font, is_dark, card, label,
    primary_button, ghost_button,
    empty_state, won, ALL_MONTHS
)


class RecordPage(ctk.CTkFrame):

    def __init__(self, parent, ctx):
        super().__init__(parent, fg_color="transparent")
        self.ctx = ctx

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", pady=(2, 12))

        self.search = ctk.CTkEntry(
            bar,
            placeholder_text="🔍  카테고리 · 메모 검색",
            width=230,
            height=38,
            font=font(13)
        )
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.reload())

        self.type_seg = ctk.CTkSegmentedButton(
            bar,
            values=["전체", "수입", "지출"],
            height=36,
            font=font(13),
            command=lambda v: self.reload()
        )
        self.type_seg.set("전체")
        self.type_seg.pack(side="left", padx=12)

        self.cat_menu = ctk.CTkOptionMenu(
            bar,
            values=["전체 카테고리"],
            width=150,
            height=36,
            font=font(13),
            dropdown_font=font(13),
            fg_color=SURFACE,
            text_color=TEXT,
            button_color=PRIMARY,
            button_hover_color=SIDEBAR_HOVER,
            command=lambda v: self.reload()
        )
        self.cat_menu.pack(side="left")

        primary_button(
            bar,
            "+ 내역 추가",
            ctx.open_record_dialog
        ).pack(side="right")

        table = card(self)
        table.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(table, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=8, pady=8)

        inner.grid_columnconfigure(0, weight=1)
        inner.grid_rowconfigure(0, weight=1)

        cols = ("date", "type", "category", "amount", "memo")

        self.tree = ttk.Treeview(
            inner,
            columns=cols,
            show="headings",
            style="Ledger.Treeview",
            selectmode="browse"
        )

        for col, text, width, anchor in (
            ("date", "날짜", 110, "center"),
            ("type", "종류", 70, "center"),
            ("category", "카테고리", 120, "w"),
            ("amount", "금액", 140, "e"),
            ("memo", "메모", 260, "w")
        ):
            self.tree.heading(col, text=text)
            self.tree.column(
                col,
                width=width,
                anchor=anchor,
                stretch=(col == "memo")
            )

        self.tree.tag_configure(
            "수입",
            foreground="#5FD39B" if is_dark() else INCOME
        )

        self.tree.tag_configure(
            "지출",
            foreground="#FF857C" if is_dark() else EXPENSE
        )

        self.tree.grid(row=0, column=0, sticky="nsew")

        sb = ctk.CTkScrollbar(
            inner,
            command=self.tree.yview
        )
        sb.grid(row=0, column=1, sticky="ns", padx=(4, 0))

        self.tree.configure(yscrollcommand=sb.set)
        self.tree.bind("<Double-1>", lambda e: self.edit())

        self.empty = empty_state(
            inner,
            "조건에 맞는 내역이 없어요",
            "기간이나 검색 조건을 바꿔 보세요."
        )

        foot = ctk.CTkFrame(self, fg_color="transparent")
        foot.pack(fill="x", pady=(12, 0))

        self.summary = label(foot, "", 13, color=MUTED)
        self.summary.pack(side="left")

        ghost_button(
            foot,
            "삭제",
            self.delete,
            danger=True
        ).pack(side="right")

        ghost_button(
            foot,
            "수정",
            self.edit
        ).pack(side="right", padx=(0, 8))

        self.reload()

    def _rows(self):
        ctx = self.ctx

        rows = [
            (i, r)
            for i, r in enumerate(ctx.dm.get_records())
            if ctx.month == ALL_MONTHS or r.date.startswith(ctx.month)
        ]

        cats = sorted({
            r.category for _, r in rows
        })

        values = ["전체 카테고리"] + cats
        self.cat_menu.configure(values=values)

        if self.cat_menu.get() not in values:
            self.cat_menu.set("전체 카테고리")

        kind = self.type_seg.get()
        cat = self.cat_menu.get()
        key = self.search.get().strip().lower()

        out = []

        for i, r in rows:

            if kind != "전체" and r.record_type != kind:
                continue

            if cat != "전체 카테고리" and r.category != cat:
                continue

            if key and key not in r.memo.lower() and key not in r.category.lower():
                continue

            out.append((i, r))

        return sorted(
            out,
            key=lambda t: (t[1].date, t[0]),
            reverse=True
        )

    def reload(self):
        rows = self._rows()

        self.tree.delete(*self.tree.get_children())

        income = expense = 0

        for i, r in rows:

            sign = "+" if r.record_type == "수입" else "-"

            self.tree.insert(
                "",
                "end",
                iid=str(i),
                tags=(r.record_type,),
                values=(
                    r.date,
                    r.record_type,
                    r.category,
                    f"{sign}{r.amount:,}원",
                    r.memo
                )
            )

            if r.record_type == "수입":
                income += r.amount
            else:
                expense += r.amount

        if rows:
            self.empty.place_forget()
        else:
            self.empty.place(
                relx=0.5,
                rely=0.45,
                anchor="center"
            )

        self.summary.configure(
            text=f"{len(rows)}건   ·   수입 +{won(income)}   ·   지출 -{won(expense)}"
        )

    def _selected(self):
        sel = self.tree.selection()

        if not sel:
            messagebox.showinfo(
                "안내",
                "먼저 내역을 선택해 주세요."
            )
            return None

        return int(sel[0])

    def edit(self):
        index = self._selected()

        if index is not None:
            self.ctx.open_record_dialog(index)

    def delete(self):
        index = self._selected()

        if index is None:
            return

        if messagebox.askyesno(
            "삭제",
            "선택한 내역을 삭제할까요?"
        ):
            self.ctx.dm.delete_record(index)
            self.ctx.dm.save_data()
            self.ctx.show_page("record")
