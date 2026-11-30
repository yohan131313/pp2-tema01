import customtkinter as ctk
from gui_common import (
    PRIMARY,
    MUTED,
    EXPENSE,
    BORDER,
    TEXT,
    SOFT,
    label,
    font,
    primary_button
)

class LoginScreen(ctk.CTkFrame):

    def __init__(self, app):
        super().__init__(app, corner_radius=0, fg_color="transparent")
        self.app = app
        self.signup_mode = False
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ── 왼쪽: 브랜드 영역 ──
        left = ctk.CTkFrame(self, corner_radius=0, fg_color=PRIMARY)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_rowconfigure((0, 6), weight=1)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="💰", font=ctk.CTkFont(size=72)).grid(row=1, column=0, pady=(0, 10))
        label(left, "MY 가계부", 32, True, "white").grid(row=2, column=0)
        label(left, "간단한 기록으로 한눈에 보는 소비 습관", 14, color="#DCEBFA").grid(
            row=3, column=0, pady=(8, 28))
        for i, text in enumerate(("계좌 연동 없이 간편하게 기록",
                                  "카테고리별 통계를 그래프로 한눈에",
                                  "예산 사용률 경고로 과소비 방지")):
            label(left, "✓  " + text, 13, color="white").grid(row=4 + i // 2 * 0 + i, column=0, pady=3) \
                if i < 2 else label(left, "✓  " + text, 13, color="white").grid(row=6, column=0, pady=3, sticky="n")

        # ── 오른쪽: 폼 ──
        right = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.grid(row=0, column=0)

        self.title_lbl = label(form, "로그인", 28, True)
        self.title_lbl.grid(row=0, column=0, sticky="w")
        self.sub_lbl = label(form, "계정 정보를 입력해 주세요", 13, color=MUTED)
        self.sub_lbl.grid(row=1, column=0, sticky="w", pady=(0, 22))

        self.id_entry = ctk.CTkEntry(form, placeholder_text="아이디", width=300, height=42, font=font(14))
        self.id_entry.grid(row=2, column=0, pady=(0, 12))
        self.pw_entry = ctk.CTkEntry(form, placeholder_text="비밀번호", show="*", width=300, height=42, font=font(14))
        self.pw_entry.grid(row=3, column=0, pady=(0, 12))
        self.pw2_entry = ctk.CTkEntry(form, placeholder_text="비밀번호 확인", show="*", width=300, height=42, font=font(14))
        self.pw2_entry.grid(row=4, column=0, pady=(0, 12))
        self.pw2_entry.grid_remove()

        self.show_var = ctk.BooleanVar()
        ctk.CTkCheckBox(form, text="비밀번호 보기", variable=self.show_var, command=self._toggle_pw,
                        font=font(13)).grid(row=5, column=0, sticky="w", pady=(0, 6))

        self.msg_lbl = label(form, "", 12, color=EXPENSE)
        self.msg_lbl.grid(row=6, column=0, sticky="w", pady=(4, 6))

        self.main_btn = primary_button(form, "로그인", self._submit, width=300)
        self.main_btn.configure(height=42)
        self.main_btn.grid(row=7, column=0)
        self.switch_btn = ctk.CTkButton(form, text="회원가입", width=300, height=42, font=font(14),
                                        fg_color="transparent", border_width=1, border_color=BORDER,
                                        text_color=TEXT, hover_color=SOFT, command=self._switch_mode)
        self.switch_btn.grid(row=8, column=0, pady=(10, 0))

        for e in (self.id_entry, self.pw_entry, self.pw2_entry):
            e.bind("<Return>", lambda ev: self._submit())

        # 라이트 / 다크 전환
        mode = ctk.CTkSegmentedButton(right, values=["Light", "Dark"], font=font(12),
                                      command=ctk.set_appearance_mode)
        mode.set(ctk.get_appearance_mode())
        mode.grid(row=0, column=0, sticky="ne", padx=16, pady=16)

    def _toggle_pw(self):
        show = "" if self.show_var.get() else "*"
        self.pw_entry.configure(show=show)
        self.pw2_entry.configure(show=show)

    def _switch_mode(self):
        self.signup_mode = not self.signup_mode
        self.msg_lbl.configure(text="")
        if self.signup_mode:
            self.title_lbl.configure(text="회원가입")
            self.sub_lbl.configure(text="사용할 아이디와 비밀번호를 만들어 주세요")
            self.pw2_entry.grid()
            self.main_btn.configure(text="가입하고 시작하기")
            self.switch_btn.configure(text="이미 계정이 있어요 · 로그인")
        else:
            self.title_lbl.configure(text="로그인")
            self.sub_lbl.configure(text="계정 정보를 입력해 주세요")
            self.pw2_entry.grid_remove()
            self.main_btn.configure(text="로그인")
            self.switch_btn.configure(text="회원가입")

    def _submit(self):
        username = self.id_entry.get().strip()
        password = self.pw_entry.get()
        if not username or not password:
            self.msg_lbl.configure(text="아이디와 비밀번호를 입력해 주세요.")
            return

        if self.signup_mode:
            if password != self.pw2_entry.get():
                self.msg_lbl.configure(text="비밀번호 확인이 일치하지 않아요.")
                return
            ok, message = self.app.users.register(username, password)
            if not ok:
                self.msg_lbl.configure(text=message)
                return
        elif not self.app.users.login(username, password):
            self.msg_lbl.configure(text="아이디 또는 비밀번호가 올바르지 않아요.")
            return

        self.app.show_main(username)