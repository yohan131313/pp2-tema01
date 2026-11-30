
import sys
from functools import lru_cache
from tkinter import ttk

import customtkinter as ctk
from matplotlib import font_manager, rcParams


# =========================================================
# 색상 설정
# =========================================================

PRIMARY = "#3B8ED0"
SIDEBAR = "#2367A5"
SIDEBAR_DEEP = "#174B78"
SIDEBAR_HOVER = "#347BB5"

INCOME = "#2E9E6B"
EXPENSE = "#E5594F"
WARN = "#F0A030"
ORANGE = "#E8743B"

BG = ("#F3F6FA", "#1C1C1E")
SURFACE = ("#FFFFFF", "#2B2B2D")
BORDER = ("#DCE3EC", "#3A3A3D")
TEXT = ("#1F2A37", "#ECEFF3")
MUTED = ("#6B7785", "#9AA4B0")
SOFT = ("#EAF2FB", "#33414F")
TRACK = ("#E3E9F1", "#3A3A3D")

CHART_COLORS = [
    "#3B8ED0",
    "#2E9E6B",
    "#F0A030",
    "#E5594F",
    "#8E6BD8",
    "#2BB8C4",
    "#E27AB0",
    "#7C8A99"
]

UNUSED_COLOR = "#B8C4D0"


# =========================================================
# 카테고리 설정
# =========================================================

EXPENSE_CATEGORIES = [
    "식비", "교통", "쇼핑", "문화·여가",
    "의료", "주거", "통신", "교육", "기타"
]

INCOME_CATEGORIES = [
    "급여", "용돈", "부수입", "기타"
]

FIXED_CATEGORIES = [
    "주거", "통신", "보험", "구독",
    "교통", "교육", "기타"
]

ALL_MONTHS = "전체"


# =========================================================
# 글꼴 설정
# =========================================================

def _pick_font():

    if sys.platform.startswith("win"):
        return "Malgun Gothic"

    if sys.platform == "darwin":
        return "Apple SD Gothic Neo"

    return "NanumGothic"


FONT_FAMILY = _pick_font()


def _setup_matplotlib_font():

    installed = {
        f.name
        for f in font_manager.fontManager.ttflist
    }

    for name in (
        "Malgun Gothic",
        "AppleGothic",
        "Apple SD Gothic Neo",
        "NanumGothic",
        "Noto Sans CJK KR",
        "DejaVu Sans"
    ):

        if name in installed:
            rcParams["font.family"] = name
            break

    rcParams["axes.unicode_minus"] = False


_setup_matplotlib_font()


@lru_cache(maxsize=None)
def font(size=14, bold=False):

    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=size,
        weight="bold" if bold else "normal"
    )


# =========================================================
# 공통 함수
# =========================================================

def is_dark():

    return ctk.get_appearance_mode() == "Dark"


def pick(pair):
    """라이트 모드와 다크 모드에 맞는 색상을 선택한다."""

    return pair[1] if is_dark() else pair[0]


def won(n):

    return f"{int(n):,}원"


def usage_color(rate):

    if rate > 100:
        return EXPENSE

    if rate >= 90:
        return ORANGE

    if rate >= 75:
        return WARN

    return INCOME


def parse_amount(text, allow_zero=False):
    """금액 문자열을 정수로 변환한다."""

    text = text.strip().replace(",", "")

    if not text.isdigit():
        return None

    value = int(text)

    if value == 0 and not allow_zero:
        return None

    return value


def center_window(win, width, height):

    win.update_idletasks()

    x = max(
        (win.winfo_screenwidth() - width) // 2,
        0
    )

    y = max(
        (win.winfo_screenheight() - height) // 2 - 20,
        0
    )

    win.geometry(
        f"{width}x{height}+{x}+{y}"
    )


# =========================================================
# 공통 위젯
# =========================================================

def card(parent, **kw):

    return ctk.CTkFrame(
        parent,
        corner_radius=14,
        fg_color=SURFACE,
        border_width=1,
        border_color=BORDER,
        **kw
    )


def label(parent, text, size=14, bold=False, color=TEXT, **kw):

    return ctk.CTkLabel(
        parent,
        text=text,
        font=font(size, bold),
        text_color=color,
        **kw
    )


def primary_button(parent, text, command, width=140, **kw):

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=8,
        fg_color=PRIMARY,
        hover_color=SIDEBAR_HOVER,
        font=font(14, True),
        **kw
    )


def ghost_button(
    parent,
    text,
    command,
    width=80,
    danger=False,
    **kw
):

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=34,
        corner_radius=8,
        fg_color="transparent",
        border_width=1,
        border_color=EXPENSE if danger else BORDER,
        text_color=EXPENSE if danger else TEXT,
        hover_color=SOFT,
        font=font(13),
        **kw
    )


def progress_bar(parent, rate):

    bar = ctk.CTkProgressBar(
        parent,
        height=10,
        corner_radius=5,
        fg_color=TRACK,
        progress_color=usage_color(rate)
    )

    bar.set(
        max(0, min(rate / 100, 1))
    )

    return bar


# =========================================================
# Treeview 스타일
# =========================================================

def style_treeview():

    dark = is_dark()

    bg = "#2B2B2D" if dark else "#FFFFFF"
    fg = "#ECEFF3" if dark else "#1F2A37"

    style = ttk.Style()

    style.theme_use("clam")

    style.configure(
        "Ledger.Treeview",
        background=bg,
        fieldbackground=bg,
        foreground=fg,
        rowheight=38,
        borderwidth=0,
        relief="flat",
        font=(FONT_FAMILY, 11)
    )

    style.configure(
        "Ledger.Treeview.Heading",
        background=SIDEBAR,
        foreground="white",
        font=(FONT_FAMILY, 11, "bold"),
        relief="flat",
        padding=(8, 9)
    )

    style.map(
        "Ledger.Treeview",
        background=[("selected", PRIMARY)],
        foreground=[("selected", "white")]
    )

    style.map(
        "Ledger.Treeview.Heading",
        background=[("active", SIDEBAR_HOVER)]
    )

    style.layout(
        "Ledger.Treeview",
        [("Treeview.treearea", {"sticky": "nswe"})]
    )


# =========================================================
# 공통 입력 대화상자
# =========================================================

class FormDialog(ctk.CTkToplevel):

    def __init__(
        self,
        master,
        title,
        fields,
        on_submit,
        subtitle=None,
        submit_text="저장"
    ):

        super().__init__(master, fg_color=SURFACE)

        self.title(title)
        self.resizable(False, False)

        self.on_submit = on_submit
        self.widgets = {}
        self.fields = fields

        body = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        body.pack(
            padx=30,
            pady=(26, 22)
        )

        label(body, title, 20, True).pack(anchor="w")

        if subtitle:

            label(
                body,
                subtitle,
                12,
                color=MUTED
            ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(
            body,
            height=14,
            fg_color="transparent"
        ).pack()

        for f in fields:

            label(
                body,
                f["label"],
                12,
                color=MUTED
            ).pack(anchor="w", pady=(6, 3))

            kind = f.get("kind", "entry")

            if kind == "segment":

                w = ctk.CTkSegmentedButton(
                    body,
                    values=f["values"],
                    height=36,
                    font=font(13),
                    command=self._on_segment
                )

                w.set(
                    f.get("default") or f["values"][0]
                )

            elif kind == "combo":

                values = self._combo_values(f)

                w = ctk.CTkComboBox(
                    body,
                    values=values,
                    width=340,
                    height=38,
                    font=font(13),
                    dropdown_font=font(13)
                )

                w.set(
                    f.get("default") or values[0]
                )

            else:

                w = ctk.CTkEntry(
                    body,
                    width=340,
                    height=38,
                    font=font(13),
                    placeholder_text=f.get("placeholder", "")
                )

                if f.get("default"):
                    w.insert(0, f["default"])

                if f.get("readonly"):
                    w.configure(state="disabled")

            w.pack(anchor="w", fill="x")

            self.widgets[f["key"]] = w

        self.error = label(
            body,
            "",
            12,
            color=EXPENSE
        )

        self.error.pack(anchor="w", pady=(12, 0))

        buttons = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        buttons.pack(fill="x", pady=(10, 0))

        primary_button(
            buttons,
            submit_text,
            self._submit,
            width=164
        ).pack(side="right")

        ghost_button(
            buttons,
            "취소",
            self.destroy,
            width=164
        ).pack(side="right", padx=(0, 12))

        self.bind(
            "<Return>",
            lambda e: self._submit()
        )

        self.bind(
            "<Escape>",
            lambda e: self.destroy()
        )

        self.after(
            10,
            lambda: self._show(master)
        )

    def _combo_values(self, field):

        if "values_by" in field:

            key, mapping = field["values_by"]

            current = (
                self.widgets[key].get()
                if key in self.widgets
                else self._default_of(key)
            )

            return mapping[current]

        return field["values"]

    def _default_of(self, key):

        for f in self.fields:

            if f["key"] == key:

                return f.get("default") or f["values"][0]

    def _on_segment(self, _value=None):

        for f in self.fields:

            if (
                f.get("kind") == "combo"
                and "values_by" in f
            ):

                values = self._combo_values(f)

                self.widgets[f["key"]].configure(
                    values=values
                )

                if self.widgets[f["key"]].get() not in values:

                    self.widgets[f["key"]].set(
                        values[0]
                    )

    def _show(self, master):

        self.update_idletasks()

        w = self.winfo_reqwidth()
        h = self.winfo_reqheight()

        x = (
            master.winfo_rootx()
            + (master.winfo_width() - w) // 2
        )

        y = (
            master.winfo_rooty()
            + (master.winfo_height() - h) // 2
        )

        self.geometry(
            f"{w}x{h}+{max(x, 0)}+{max(y, 0)}"
        )

        self.transient(master)
        self.wait_visibility()
        self.grab_set()
        self.focus_force()

    def _submit(self):

        values = {
            k: w.get()
            for k, w in self.widgets.items()
        }

        for f in self.fields:

            if f.get("readonly"):

                values[f["key"]] = f.get("default")

        message = self.on_submit(values)

        if message:

            self.error.configure(text=message)

        else:

            self.grab_release()
            self.destroy()


# =========================================================
# 페이지 공통
# =========================================================

class ScrollPage(ctk.CTkScrollableFrame):

    def __init__(self, parent, ctx):

        super().__init__(
            parent,
            fg_color="transparent",
            corner_radius=0
        )

        self.ctx = ctx


def section_title(parent, text, right_widget_factory=None):

    row = ctk.CTkFrame(
        parent,
        fg_color="transparent"
    )

    label(
        row,
        text,
        17,
        True
    ).pack(side="left")

    if right_widget_factory:

        right_widget_factory(row).pack(side="right")

    return row


def empty_state(parent, text, hint=None):

    box = ctk.CTkFrame(
        parent,
        fg_color="transparent"
    )

    label(
        box,
        "📭",
        34
    ).pack(pady=(26, 6))

    label(
        box,
        text,
        14,
        True,
        MUTED
    ).pack()

    if hint:

        label(
            box,
            hint,
            12,
            color=MUTED
        ).pack(pady=(2, 0))

    ctk.CTkFrame(
        box,
        height=22,
        fg_color="transparent"
    ).pack()

    return box


def stat_card(parent, title, value, color, sub=None):

    c = card(parent)

    ctk.CTkFrame(
        c,
        width=5,
        corner_radius=3,
        fg_color=color
    ).pack(
        side="left",
        fill="y",
        padx=(14, 0),
        pady=16
    )

    inner = ctk.CTkFrame(
        c,
        fg_color="transparent"
    )

    inner.pack(
        side="left",
        fill="both",
        expand=True,
        padx=16,
        pady=16
    )

    label(
        inner,
        title,
        13,
        color=MUTED
    ).pack(anchor="w")

    label(
        inner,
        value,
        22,
        True,
        color
    ).pack(anchor="w", pady=(4, 0))

    if sub:

        label(
            inner,
            sub,
            12,
            color=MUTED
        ).pack(anchor="w", pady=(2, 0))

    return c


def transaction_row(parent, r):

    row = ctk.CTkFrame(
        parent,
        fg_color="transparent"
    )

    is_income = r.record_type == "수입"

    color = INCOME if is_income else EXPENSE

    ctk.CTkFrame(
        row,
        width=10,
        height=10,
        corner_radius=5,
        fg_color=color
    ).pack(
        side="left",
        padx=(2, 12)
    )

    info = ctk.CTkFrame(
        row,
        fg_color="transparent"
    )

    info.pack(side="left")

    label(
        info,
        r.category,
        14,
        True
    ).pack(anchor="w")

    label(
        info,
        f"{r.date}  ·  {r.memo}" if r.memo else r.date,
        12,
        color=MUTED
    ).pack(anchor="w")

    label(
        row,
        ("+" if is_income else "-") + won(r.amount),
        15,
        True,
        color
    ).pack(side="right", padx=4)

    return row
