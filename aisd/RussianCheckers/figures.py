from enum import Enum, auto
import items as ci


class Color(Enum):
    WHITE = auto()
    BLACK = auto()

    def opposite(self) -> "Color":
        return Color.BLACK if self == Color.WHITE else Color.WHITE


class Checker:
    def __init__(self, row: int, col: int, color: Color, is_king: bool = False) -> None:
        self.row = row
        self.col = col
        self.color = color
        self.is_king = is_king
        self.is_clicked = False

    @property
    def img(self):
        if self.is_king:
            return ci.WHITE_KING if self.color == Color.WHITE else ci.BLACK_KING
        return ci.WHITE_MAN if self.color == Color.WHITE else ci.BLACK_MAN

    @property
    def symbol(self) -> str:
        prefix = "w" if self.color == Color.WHITE else "b"
        return f"{prefix}{'K' if self.is_king else 'M'}"

    def clone(self) -> "Checker":
        copy_chk = Checker(self.row, self.col, self.color, self.is_king)
        copy_chk.is_clicked = self.is_clicked
        return copy_chk

    def __repr__(self) -> str:
        return f"Checker({self.symbol} @ ({self.row}, {self.col}))"