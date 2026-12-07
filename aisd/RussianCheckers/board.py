from typing import Dict, List, Optional, Set, Tuple
from figures import Checker, Color

Coord = Tuple[int, int]  # (row, col), row: 0..7 (8..1), col: 0..7 (a..h)
MovePath = List[Coord]  # [start, step1, step2, ...]
CaptureSequence = Tuple[MovePath, Set[Coord]]  # (путь шашки, множество координат побитых шашек)


def is_dark_square(row: int, col: int) -> bool:
    return (0 <= row < 8 and 0 <= col < 8) and ((row + col) % 2 == 1)


def coord_to_notation(row: int, col: int) -> str:
    return f"{chr(ord('a') + col)}{8 - row}"


def format_capture_path(path: MovePath, is_capture: bool) -> str:
    sep = ":" if is_capture else "-"
    return sep.join(coord_to_notation(r, c) for r, c in path)


class CheckersBoard:
    DIAGONALS: List[Coord] = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

    def __init__(self, squares: Optional[List[List[Optional[Checker]]]] = None) -> None:
        if squares is not None:
            self.squares = squares
        else:
            self.squares = [[None for _ in range(8)] for _ in range(8)]
            self.setup_initial_position()

    def setup_initial_position(self) -> None:
        self.squares = [[None for _ in range(8)] for _ in range(8)]
        # Чёрные шашки (верхние 3 ряда: rows 0, 1, 2) на тёмных полях
        for r in range(3):
            for c in range(8):
                if is_dark_square(r, c):
                    self.squares[r][c] = Checker(r, c, Color.BLACK, is_king=False)
        # Белые шашки (нижние 3 ряда: rows 5, 6, 7) на тёмных полях
        for r in range(5, 8):
            for c in range(8):
                if is_dark_square(r, c):
                    self.squares[r][c] = Checker(r, c, Color.WHITE, is_king=False)

    def clone(self) -> "CheckersBoard":
        new_grid = [
            [cell.clone() if cell is not None else None for cell in row]
            for row in self.squares
        ]
        return CheckersBoard(new_grid)

    def get_checker(self, row: int, col: int) -> Optional[Checker]:
        if 0 <= row < 8 and 0 <= col < 8:
            return self.squares[row][col]
        return None

    def _find_captures_from_state(
        self,
        grid: List[List[Optional[Checker]]],
        row: int,
        col: int,
        color: Color,
        is_king: bool,
        captured_so_far: Set[Coord],
        current_path: MovePath,
    ) -> List[CaptureSequence]:
        """
        Рекурсивно находит все допустимые цепочки взятия из позиции (row, col),
        соблюдая правило превращения на дамочном поле и запрет повторного боя
        одной и той же шашки соперника за один ход («турецкий удар»).
        """
        results: List[CaptureSequence] = []
        enemy_color = color.opposite()

        for dr, dc in self.DIAGONALS:
            if not is_king:
                # Простая шашка бьёт на соседнюю диагональную клетку и встаёт за неё
                mid_r, mid_c = row + dr, col + dc
                land_r, land_c = row + 2 * dr, col + 2 * dc
                if not (0 <= land_r < 8 and 0 <= land_c < 8):
                    continue
                if (mid_r, mid_c) in captured_so_far:
                    continue
                mid_piece = grid[mid_r][mid_c]
                if mid_piece is not None and mid_piece.color == enemy_color and grid[land_r][land_c] is None:
                    promoted = (color == Color.WHITE and land_r == 0) or (
                        color == Color.BLACK and land_r == 7
                    )
                    next_captured = set(captured_so_far)
                    next_captured.add((mid_r, mid_c))
                    next_path = current_path + [(land_r, land_c)]

                    if promoted:
                        # При бое через дамочное поле шашка становится дамкой и продолжает бой по правилам дамки
                        deeper = self._find_captures_from_state(
                            grid, land_r, land_c, color, True, next_captured, next_path
                        )
                    else:
                        deeper = self._find_captures_from_state(
                            grid, land_r, land_c, color, False, next_captured, next_path
                        )

                    if deeper:
                        results.extend(deeper)
                    else:
                        results.append((next_path, next_captured))
            else:
                # Дамка бьёт по диагонали на любое расстояние и становится на любое свободное поле за побитой шашкой
                r_scan, c_scan = row + dr, col + dc
                found_enemy: Optional[Coord] = None

                while 0 <= r_scan < 8 and 0 <= c_scan < 8:
                    cell = grid[r_scan][c_scan]
                    if cell is None:
                        if found_enemy is not None:
                            # Свободное поле за побитой шашкой соперника
                            next_captured = set(captured_so_far)
                            next_captured.add(found_enemy)
                            next_path = current_path + [(r_scan, c_scan)]
                            deeper = self._find_captures_from_state(
                                grid, r_scan, c_scan, color, True, next_captured, next_path
                            )
                            if deeper:
                                results.extend(deeper)
                            else:
                                results.append((next_path, next_captured))
                        r_scan += dr
                        c_scan += dc
                    else:
                        if cell.color == color or found_enemy is not None or (r_scan, c_scan) in captured_so_far:
                            break
                        found_enemy = (r_scan, c_scan)
                        r_scan += dr
                        c_scan += dc

        return results

    def get_captures_for_piece(self, row: int, col: int) -> List[CaptureSequence]:
        piece = self.get_checker(row, col)
        if piece is None:
            return []
        return self._find_captures_from_state(
            self.squares,
            row,
            col,
            piece.color,
            piece.is_king,
            set(),
            [(row, col)],
        )

    def get_quiet_moves_for_piece(self, row: int, col: int) -> List[MovePath]:
        piece = self.get_checker(row, col)
        if piece is None:
            return []

        quiet_moves: List[MovePath] = []
        if not piece.is_king:
            # Белые идут вверх (row - 1), чёрные вниз (row + 1)
            step_r = -1 if piece.color == Color.WHITE else 1
            for dc in (-1, 1):
                nr, nc = row + step_r, col + dc
                if 0 <= nr < 8 and 0 <= nc < 8 and self.squares[nr][nc] is None:
                    quiet_moves.append([(row, col), (nr, nc)])
        else:
            # Дамка ходит по диагонали на любое свободное поле вперёд и назад
            for dr, dc in self.DIAGONALS:
                nr, nc = row + dr, col + dc
                while 0 <= nr < 8 and 0 <= nc < 8:
                    if self.squares[nr][nc] is None:
                        quiet_moves.append([(row, col), (nr, nc)])
                        nr += dr
                        nc += dc
                    else:
                        break
        return quiet_moves

    def get_all_capture_sequences(self, color: Color) -> Dict[Coord, List[CaptureSequence]]:
        captures_by_piece: Dict[Coord, List[CaptureSequence]] = {}
        for r in range(8):
            for c in range(8):
                piece = self.squares[r][c]
                if piece is not None and piece.color == color:
                    seqs = self.get_captures_for_piece(r, c)
                    if seqs:
                        captures_by_piece[(r, c)] = seqs
        return captures_by_piece

    def get_all_legal_moves(self, color: Color) -> List[Tuple[MovePath, Set[Coord]]]:
        """
        Возвращает список доступных ходов для стороны color.
        По правилам русских шашек взятие обязательно.
        """
        captures_map = self.get_all_capture_sequences(color)
        if captures_map:
            all_caps: List[Tuple[MovePath, Set[Coord]]] = []
            for seqs in captures_map.values():
                all_caps.extend(seqs)
            return all_caps

        legal_quiet: List[Tuple[MovePath, Set[Coord]]] = []
        for r in range(8):
            for c in range(8):
                piece = self.squares[r][c]
                if piece is not None and piece.color == color:
                    for path in self.get_quiet_moves_for_piece(r, c):
                        legal_quiet.append((path, set()))
        return legal_quiet

    def apply_move(self, path: MovePath, captured: Set[Coord]) -> Tuple[bool, bool]:
        """
        Применяет ход по пути path и снимает побитые шашки после завершения хода.
        Возвращает (was_capture, became_king).
        """
        start_r, start_c = path[0]
        end_r, end_c = path[-1]
        piece = self.squares[start_r][start_c]
        if piece is None:
            return False, False

        self.squares[start_r][start_c] = None

        # Снимаем побитые фигуры только после завершения хода
        for cap_r, cap_c in captured:
            self.squares[cap_r][cap_c] = None

        became_king = False
        if not piece.is_king:
            if (piece.color == Color.WHITE and end_r == 0) or (
                piece.color == Color.BLACK and end_r == 7
            ):
                piece.is_king = True
                became_king = True

        piece.row = end_r
        piece.col = end_c
        piece.is_clicked = False
        self.squares[end_r][end_c] = piece
        return len(captured) > 0, became_king

    def count_pieces(self, color: Optional[Color] = None) -> Tuple[int, int]:
        """Возвращает (количество_простых, количество_дамок) для указанного цвета или всей доски."""
        men = 0
        kings = 0
        for r in range(8):
            for c in range(8):
                cell = self.squares[r][c]
                if cell is not None and (color is None or cell.color == color):
                    if cell.is_king:
                        kings += 1
                    else:
                        men += 1
        return men, kings

    def position_signature(self, turn: Color) -> str:
        parts = [turn.name]
        for r in range(8):
            for c in range(8):
                cell = self.squares[r][c]
                if cell is not None:
                    parts.append(f"{r},{c}:{cell.symbol}")
        return "|".join(parts)