
import os
import re
import json
import hashlib
import secrets


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

USER_FILE = os.path.join(DATA_DIR, "users.json")
NAME_PATTERN = re.compile(r"^[A-Za-z0-9_가-힣]{2,16}$")


def user_file(username, kind, ext):
    """사용자별 파일 경로 (예: data/data_홍길동.txt)"""
    return os.path.join(DATA_DIR, f"{kind}_{username}.{ext}")


class UserManager:
    """계정 정보 저장 · 확인 (비밀번호는 암호화해서 저장)"""

    def __init__(self, path=USER_FILE):
        self.path = path
        self.users = {}
        self._load()

    def _load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                self.users = json.load(f)
        except (OSError, ValueError):
            self.users = {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)

    @staticmethod
    def _hash(password, salt_hex):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            100_000
        ).hex()

    def register(self, username, password):
        """회원가입 → (성공 여부, 안내 문구)"""
        if not NAME_PATTERN.match(username):
            return False, "아이디는 2~16자의 한글·영문·숫자·_ 만 사용할 수 있어요."

        if len(password) < 4:
            return False, "비밀번호는 4자 이상으로 입력해 주세요."

        if username in self.users:
            return False, "이미 사용 중인 아이디예요."

        salt = secrets.token_hex(16)
        self.users[username] = {
            "salt": salt,
            "hash": self._hash(password, salt)
        }

        self._save()
        return True, ""

    def login(self, username, password):
        info = self.users.get(username)

        if not info:
            return False

        return secrets.compare_digest(
            info["hash"],
            self._hash(password, info["salt"])
        )
