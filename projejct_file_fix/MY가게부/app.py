
import customtkinter as ctk

from gui_common import center_window
from user_manager import UserManager

from screen.login_screen import LoginScreen
from screen.main_screen import MainScreen


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("MY 가계부")

        self.users = UserManager()
        self.screen = None

        self.show_login()

    def _swap(self, screen, width, height, minsize):
        if self.screen is not None:
            self.screen.destroy()

        self.screen = screen

        self.minsize(*minsize)

        center_window(self, width, height)

        screen.pack(fill="both", expand=True)

    def show_login(self):
        self._swap(
            LoginScreen(self),
            940,
            580,
            (860, 540)
        )

    def show_main(self, username):
        self._swap(
            MainScreen(self, username),
            1240,
            780,
            (1080, 700)
        )
