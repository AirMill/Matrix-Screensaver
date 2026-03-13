import random

SYMBOL_SETS = {
    "latin": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "digits": "0123456789",
    "katakana": "アイウエオカキクケコサシスセソタチツテトナニヌネノ",
    "punct": "@#$%&*+-=<>/?"
}


class SymbolSource:
    def __init__(self):
        self.pool = ""
        self.build_pool()

    def build_pool(self):
        self.pool = (
            SYMBOL_SETS["latin"]
            + SYMBOL_SETS["digits"]
            + SYMBOL_SETS["katakana"]
            + SYMBOL_SETS["punct"]
        )

    def random(self):
        return random.choice(self.pool)