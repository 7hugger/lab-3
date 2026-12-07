import os
import random
import time
from typing import Dict, List, Optional, Set, Tuple
import tkinter as tk
from tkinter import messagebox, ttk
from cryptography.fernet import Fernet
import pygame

from board import CheckersBoard, Coord, MovePath, coord_to_notation, format_capture_path
from figures import Checker, Color
import items as ci

pygame.font.init()
pygame.mixer.init()

status = False

# --- Шифрование и учётные записи ---
def generation_key() -> bytes:
    return Fernet.generate_key()


def save_key(key: bytes) -> None:
    with open("secret.key", "wb") as key_file:
        key_file.write(key)


def load_key() -> bytes:
    with open("secret.key", "rb") as key_file:
        return key_file.read()


def encrypt_password(password: str) -> bytes:
    f = Fernet(load_key())
    return f.encrypt(password.encode())


def decrypt_password(encrypted_password: bytes) -> str:
    f = Fernet(load_key())
    return f.decrypt(encrypted_password).decode()

def user_exists(username: str) -> bool:
    try:
        with open("credentials.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if ":" not in line:
                    continue
                stored_username, _ = line.split(":", 1)
                if stored_username.lower() == username.lower():
                    return True
    except FileNotFoundError:
        return False
    return False

def save_credentials(username: str, encrypted_password: bytes) -> None:
    with open("credentials.txt", "a", encoding="utf-8") as f:
        f.write(f"{username}:{encrypted_password.decode()}\n")


def check_credentials(username: str, password: str) -> bool:
    try:
        with open("credentials.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if ":" not in line:
                    continue
                stored_username, stored_password = line.split(":", 1)
                if stored_username == username and decrypt_password(stored_password.encode()) == password:
                    return True
    except FileNotFoundError:
        return False
    return False


# --- Окно регистрации и входа ---
def register() -> None:
    username = entry_username.get().strip()
    password = entry_password.get().strip()
    if not username or not password:
        messagebox.showwarning("Предупреждение", "Логин и пароль должны быть заполнены.")
        return
    if ":" in username:
        messagebox.showwarning("Предупреждение", "Имя пользователя не должно содержать символ ':'.")
        return
    if user_exists(username):
        messagebox.showerror("Ошибка", "Учётная запись с таким именем уже существует!")
        return

def login() -> None:
    global status
    username = entry_login_username.get().strip()
    password = entry_login_password.get().strip()
    if check_credentials(username, password):
        messagebox.showinfo("Успех", "Вход выполнен успешно!")
        status = True
        root.destroy()
    else:
        messagebox.showerror("Ошибка", "Пользователь не зарегистрирован или введены неверные учётные данные.")


if not os.path.exists("secret.key"):
    save_key(generation_key())

root = tk.Tk()
root.title("Русские шашки - Вход и регистрация")
root.geometry("%dx%d+%d+%d" % (500, 500, 670, 290))
root.configure(bg="#2c3e50")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook", background="#34495e", borderwidth=0)
style.configure("TNotebook.Tab", background="#95a5a6", foreground="#2c3e50", padding=[20, 10], font=("Arial", 11, "bold"))
style.map("TNotebook.Tab", background=[("selected", "#e74c3c")], foreground=[("selected", "white")])
style.configure("TFrame", background="#34495e")
style.configure("TLabel", background="#34495e", foreground="#ecf0f1", font=("Arial", 11))
style.configure("TEntry", fieldbackground="#ecf0f1", foreground="#2c3e50", font=("Arial", 11))
style.configure("TButton", background="#e74c3c", foreground="white", font=("Arial", 11, "bold"), borderwidth=0, focuscolor="none")
style.map("TButton", background=[("active", "#c0392b"), ("pressed", "#c0392b")])

header_frame = tk.Frame(root, bg="#2c3e50", height=80)
header_frame.pack(fill="x", pady=(0, 10))
tk.Label(header_frame, text="РУССКИЕ ШАШКИ", font=("Arial", 24, "bold"), fg="#e74c3c", bg="#2c3e50").pack(pady=16)
tk.Label(header_frame, text="Блиц • Обязательное взятие • Турецкий удар", font=("Arial", 11), fg="#bdc3c7", bg="#2c3e50").pack()

notebook = ttk.Notebook(root)
notebook.pack(expand=1, fill="both", padx=20, pady=10)

register_tab = ttk.Frame(notebook)
notebook.add(register_tab, text="Регистрация")
register_container = tk.Frame(register_tab, bg="#34495e")
register_container.pack(expand=True, fill="both", padx=30, pady=30)
ttk.Label(register_container, text="Имя пользователя:").grid(row=0, column=0, sticky="w", pady=(0, 10))
entry_username = ttk.Entry(register_container, width=25)
entry_username.grid(row=0, column=1, sticky="w", pady=(0, 10), padx=(10, 0))
ttk.Label(register_container, text="Пароль:").grid(row=1, column=0, sticky="w", pady=(0, 20))
entry_password = ttk.Entry(register_container, show="*", width=25)
entry_password.grid(row=1, column=1, sticky="w", pady=(0, 20), padx=(10, 0))
ttk.Button(register_container, text="Создать аккаунт", command=register).grid(row=2, column=0, columnspan=2, pady=10)

login_tab = ttk.Frame(notebook)
notebook.add(login_tab, text="Вход")
login_container = tk.Frame(login_tab, bg="#34495e")
login_container.pack(expand=True, fill="both", padx=30, pady=30)
ttk.Label(login_container, text="Имя пользователя:").grid(row=0, column=0, sticky="w", pady=(0, 10))
entry_login_username = ttk.Entry(login_container, width=25)
entry_login_username.grid(row=0, column=1, sticky="w", pady=(0, 10), padx=(10, 0))
ttk.Label(login_container, text="Пароль:").grid(row=1, column=0, sticky="w", pady=(0, 20))
entry_login_password = ttk.Entry(login_container, show="*", width=25)
entry_login_password.grid(row=1, column=1, sticky="w", pady=(0, 20), padx=(10, 0))
ttk.Button(login_container, text="Войти в игру", command=login).grid(row=2, column=0, columnspan=2, pady=10)

root.mainloop()

# --- Константы Pygame ---
WIDTH, HEIGHT = 800, 600
CELL_SIZE = 75
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Русские шашки")

DARK_GREEN = (0, 204, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
DARK_BROWN = (124, 115, 115)
LIGHT_GRAY = (173, 170, 166)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
DARK_RED = (199, 0, 0)
LIGHT_BROWN = (210, 180, 140)

FONT = pygame.font.SysFont("Tahoma", 22)
sml_font = pygame.font.SysFont("Tahoma", 18)
mate_font = pygame.font.SysFont("Verdana", 36)
win_font = pygame.font.SysFont("Tahoma", 56)
RESTART_BTN_RECT = pygame.Rect(610, 545, 200, 42)

class GameClock:
    def __init__(self, minutes: int = 5) -> None:
        self.white_time = float(minutes * 60)
        self.black_time = float(minutes * 60)
        self.current_player = Color.WHITE
        self.last_update_time = time.time()
        self.is_running = False

    def start(self, starting_player: Color = Color.WHITE) -> None:
        self.current_player = starting_player
        self.last_update_time = time.time()
        self.is_running = True

    def update(self) -> None:
        if not self.is_running:
            return
        now = time.time()
        elapsed = now - self.last_update_time
        if self.current_player == Color.WHITE:
            self.white_time = max(0.0, self.white_time - elapsed)
        else:
            self.black_time = max(0.0, self.black_time - elapsed)
        self.last_update_time = now

    def switch_player(self) -> None:
        self.update()
        self.current_player = self.current_player.opposite()
        self.last_update_time = time.time()

    @staticmethod
    def _fmt(seconds: float) -> str:
        s = int(seconds)
        return f"{s // 60:02d}:{s % 60:02d}"

    def get_white_time(self) -> str:
        return self._fmt(self.white_time)

    def get_black_time(self) -> str:
        return self._fmt(self.black_time)

    def is_time_up(self) -> bool:
        return self.white_time <= 0.0 or self.black_time <= 0.0

    def get_winner_by_time(self) -> Optional[Color]:
        if self.white_time <= 0.0 and self.black_time > 0.0:
            return Color.BLACK
        if self.black_time <= 0.0 and self.white_time > 0.0:
            return Color.WHITE
        return None


class MoveLogger:
    def __init__(self) -> None:
        self.moves: List[str] = []
        self.move_number = 1

    def add_move(self, white_move: str, black_move: Optional[str] = None) -> None:
        if black_move is None:
            self.moves.append(f"{self.move_number}. {white_move}")
            self.move_number += 1
        else:
            self.moves.append(f"{self.move_number}. {white_move} {black_move}")
            self.move_number += 1

    def get_last_moves(self, max_lines: int = 8) -> List[str]:
        return self.moves[-max_lines:]


def evaluate_board(board: CheckersBoard, perspective: Color = Color.BLACK) -> float:
    """
    Оценочная функция для ИИ (Русские шашки):
    - простая шашка: 1.0, дамка: 3.5;
    - центральные поля и продвижение простых шашек дают бонус.
    """
    score = 0.0
    for r in range(8):
        for c in range(8):
            chk = board.squares[r][c]
            if chk is None:
                continue
            val = 3.5 if chk.is_king else 1.0
            center_bonus = 0.25 if (2 <= r <= 5 and 2 <= c <= 5) else 0.0
            advancement = ((7 - r) if chk.color == Color.WHITE else r) * 0.06 if not chk.is_king else 0.0
            total = val + center_bonus + advancement
            if chk.color == perspective:
                score += total
            else:
                score -= total
    return score


def choose_ai_move(board: CheckersBoard, ai_color: Color = Color.BLACK) -> Optional[Tuple[MovePath, Set[Coord]]]:
    moves = board.get_all_legal_moves(ai_color)
    if not moves:
        return None

    best_score = float("-inf")
    best_candidates: List[Tuple[MovePath, Set[Coord]]] = []

    for path, captured in moves:
        sim = board.clone()
        sim.apply_move(path, captured)
        # Учитываем ответ противника на следующем полуходе (глубина 1.5)
        opp_moves = sim.get_all_legal_moves(ai_color.opposite())
        if not opp_moves:
            # Выигрыш за счёт запирания или уничтожения шашек соперника
            s = 1000.0
        else:
            worst_opp_score = float("inf")
            for opp_path, opp_cap in opp_moves:
                sim2 = sim.clone()
                sim2.apply_move(opp_path, opp_cap)
                sc = evaluate_board(sim2, ai_color)
                if sc < worst_opp_score:
                    worst_opp_score = sc
            s = worst_opp_score

        if s > best_score + 1e-6:
            best_score = s
            best_candidates = [(path, captured)]
        elif abs(s - best_score) <= 1e-6:
            best_candidates.append((path, captured))

    return random.choice(best_candidates)


def check_game_end(
    board: CheckersBoard,
    next_turn: Color,
    position_counts: Dict[str, int],
    moves_since_capture_or_man_move: int,
    kings_only_streak: int,
) -> Tuple[bool, Optional[Color], str]:
    """
    Возвращает (is_over, winner_color_or_none_for_draw, message).
    """
    w_men, w_kings = board.count_pieces(Color.WHITE)
    b_men, b_kings = board.count_pieces(Color.BLACK)
    w_total = w_men + w_kings
    b_total = b_men + b_kings

    # Проигрыш при отсутствии шашек или отсутствии легальных ходов
    if w_total == 0 or not board.get_all_legal_moves(Color.WHITE):
        return True, Color.BLACK, "ЧЁРНЫЕ ПОБЕДИЛИ!"
    if b_total == 0 or not board.get_all_legal_moves(Color.BLACK):
        return True, Color.WHITE, "БЕЛЫЕ ПОБЕДИЛИ!"

    # Ничья при троекратном повторении позиции
    sig = board.position_signature(next_turn)
    if position_counts.get(sig, 0) >= 3:
        return True, None, "Ничья (3-кратное повторение)!"

    # Ничья при 15 ходах только дамками без взятий
    if kings_only_streak >= 15:
        return True, None, "Ничья (15 ходов дамками без боя)!"

    # Ничья при отсутствии взятия и движения простых шашек в окончаниях с дамками
    total_pieces = w_total + b_total
    if (w_kings > 0 or b_kings > 0) and total_pieces <= 7:
        limit = 5 if total_pieces <= 3 else (30 if total_pieces <= 5 else 60)
        if moves_since_capture_or_man_move >= limit:
            return True, None, f"Ничья ({limit} ходов без изменений)!"

    # Ничья при 3+ дамках против 1 дамки за 15 ходов
    if (w_kings >= 3 and b_total == 1 and b_kings == 1) or (
        b_kings >= 3 and w_total == 1 and w_kings == 1
    ):
        if moves_since_capture_or_man_move >= 15:
            return True, None, "Ничья (3+ дамки против 1 дамки)!"

    return False, None, ""


def draw_screen(
    board: CheckersBoard,
    current_player: Color,
    selected_piece: Optional[Coord],
    candidate_moves: List[Tuple[MovePath, Set[Coord]]],
    forced_capture_pieces: Set[Coord],
    clock: GameClock,
    move_logger: MoveLogger,
    status_note: str,
) -> None:
    SCREEN.fill(BLACK)
    SCREEN.blit(ci.CHESS_BOARD, (0, 0))

    # Подсветка шашек с обязательным взятием
    for r, c in forced_capture_pieces:
        if selected_piece != (r, c):
            pygame.draw.rect(SCREEN, DARK_RED, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 3)

    # Отрисовка шашек и дамок
    for r in range(8):
        for c in range(8):
            chk = board.squares[r][c]
            if chk is not None:
                if chk.is_clicked:
                    pygame.draw.rect(SCREEN, YELLOW, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                img = chk.img
                rect = img.get_rect(center=(c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2))
                SCREEN.blit(img, rect)
                if chk.is_king:
                    pygame.draw.circle(SCREEN, YELLOW, rect.center, 7, 2)

    # Подсветка доступных конечных полей для выбранной шашки
    if selected_piece is not None:
        for path, _ in candidate_moves:
            er, ec = path[-1]
            pygame.draw.circle(
                SCREEN,
                DARK_BROWN,
                (ec * CELL_SIZE + CELL_SIZE // 2, er * CELL_SIZE + CELL_SIZE // 2),
                11,
            )

    # Боковая панель (600..800)
    pygame.draw.rect(SCREEN, LIGHT_GRAY, (600, 0, 200, 205))
    pygame.draw.rect(SCREEN, DARK_BROWN, (600, 205, 200, 5))
    pygame.draw.rect(SCREEN, DARK_BROWN, (600, 210, 200, 190))

    SCREEN.blit(sml_font.render("Ходы партии:", True, BLACK), (610, 10))
    for idx, line in enumerate(move_logger.get_last_moves(8)):
        SCREEN.blit(sml_font.render(line, True, BLACK), (610, 38 + idx * 20))

    # Часы
    for x, y, label, t_str, active, col in (
        (610, 250, "Чёрные:", clock.get_black_time(), current_player == Color.BLACK, Color.BLACK),
        (610, 320, "Белые:", clock.get_white_time(), current_player == Color.WHITE, Color.WHITE),
    ):
        pygame.draw.rect(SCREEN, YELLOW if active else LIGHT_BROWN, (x, y, 180, 60), 3)
        pygame.draw.rect(SCREEN, LIGHT_GRAY, (x + 2, y + 2, 176, 56))
        SCREEN.blit(sml_font.render(label, True, BLACK if col == Color.WHITE else WHITE), (x + 10, y + 6))
        SCREEN.blit(FONT.render(t_str, True, DARK_RED if active else BLACK), (x + 75, y + 28))

    # Текущий ход и подсказка
    pygame.draw.rect(SCREEN, WHITE, (600, 400, 200, 200))
    pygame.draw.rect(SCREEN, BLACK, (600, 400, 200, 200), 2)
    SCREEN.blit(FONT.render("Текущий ход:", True, BLACK), (610, 410))
    p_rect = pygame.Rect(610, 445, 180, 46)
    pygame.draw.rect(SCREEN, LIGHT_GRAY if current_player == Color.WHITE else DARK_BROWN, p_rect)
    pygame.draw.rect(SCREEN, BLACK, p_rect, 2)
    p_txt = FONT.render("БЕЛЫЕ" if current_player == Color.WHITE else "ЧЁРНЫЕ", True, BLACK if current_player == Color.WHITE else WHITE)
    SCREEN.blit(p_txt, p_txt.get_rect(center=p_rect.center))

    note_surface = sml_font.render(status_note[:24], True, DARK_RED if "Взятие" in status_note else BLACK)
    SCREEN.blit(note_surface, (610, 510))
    pygame.display.update()


def draw_game_over(message: str) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    SCREEN.blit(overlay, (0, 0))

    box = pygame.Rect(0, 0, 560, 160)
    box.center = (WIDTH // 2, HEIGHT // 2)
    pygame.draw.rect(SCREEN, WHITE, box)
    pygame.draw.rect(SCREEN, BLACK, box, 3)

    txt = mate_font.render(message, True, DARK_GREEN if "Ничья" in message else GREEN)
    SCREEN.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))

    sub = sml_font.render("Игра завершится через 5 секунд...", True, BLACK)
    SCREEN.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 35)))
    pygame.display.update()


def start() -> None:
    board = CheckersBoard()
    clock = GameClock(minutes=5)
    logger = MoveLogger()
    current_player = Color.WHITE

    selected_piece: Optional[Coord] = None
    candidate_moves: List[Tuple[MovePath, Set[Coord]]] = []
    pending_white_notation: Optional[str] = None

    position_counts: Dict[str, int] = {board.position_signature(current_player): 1}
    moves_since_capture_or_man = 0
    kings_only_streak = 0

    clock.start(current_player)
    running = True

    while running:
        clock.update()
        if clock.is_time_up():
            t_winner = clock.get_winner_by_time()
            msg = "Чёрные победили по времени!" if t_winner == Color.BLACK else "Белые победили по времени!"
            draw_game_over(msg)
            time.sleep(5)
            break

        captures_map = board.get_all_capture_sequences(current_player)
        forced_pieces: Set[Coord] = set(captures_map.keys())
        status_note = "Обязательное взятие!" if forced_pieces else "Ваш ход"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if current_player == Color.WHITE and event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                col, row = mx // CELL_SIZE, my // CELL_SIZE
                if not (0 <= row < 8 and 0 <= col < 8):
                    continue

                if selected_piece is None:
                    chk = board.get_checker(row, col)
                    if chk is not None and chk.color == Color.WHITE:
                        if forced_pieces and (row, col) not in forced_pieces:
                            status_note = "Выберите шашку с взятием"
                            continue
                        piece_caps = board.get_captures_for_piece(row, col)
                        if piece_caps:
                            candidate_moves = piece_caps
                        elif not forced_pieces:
                            candidate_moves = [(p, set()) for p in board.get_quiet_moves_for_piece(row, col)]
                        else:
                            candidate_moves = []

                        if candidate_moves:
                            selected_piece = (row, col)
                            chk.is_clicked = True
                else:
                    # Повторный клик по другой своей шашке переключает выбор
                    chk_clicked = board.get_checker(row, col)
                    if (row, col) != selected_piece and chk_clicked is not None and chk_clicked.color == Color.WHITE:
                        old = board.get_checker(*selected_piece)
                        if old:
                            old.is_clicked = False
                        selected_piece = None
                        candidate_moves = []
                        continue

                    matching = [(p, cap) for p, cap in candidate_moves if p[-1] == (row, col)]
                    if matching:
                        # Если есть несколько путей к одной конечной клетке - берём первый подходящий вариант
                        chosen_path, chosen_cap = matching[0]
                        was_cap, became_king = board.apply_move(chosen_path, chosen_cap)
                        ci.MOVE_SOUND.play()

                        notation = format_capture_path(chosen_path, was_cap)
                        pending_white_notation = notation

                        if was_cap or became_king:
                            moves_since_capture_or_man = 0
                        else:
                            moves_since_capture_or_man += 1

                        moved_piece = board.get_checker(*chosen_path[-1])
                        if moved_piece and moved_piece.is_king and not was_cap:
                            kings_only_streak += 1
                        elif not moved_piece or not moved_piece.is_king:
                            kings_only_streak = 0

                        selected_piece = None
                        candidate_moves = []
                        clock.switch_player()
                        current_player = Color.BLACK
                        sig = board.position_signature(current_player)
                        position_counts[sig] = position_counts.get(sig, 0) + 1

                        is_over, _, end_msg = check_game_end(
                            board, current_player, position_counts, moves_since_capture_or_man, kings_only_streak
                        )
                        if is_over:
                            logger.add_move(pending_white_notation, None)
                            draw_screen(board, current_player, None, [], set(), clock, logger, end_msg)
                            draw_game_over(end_msg)
                            time.sleep(5)
                            running = False
                            break
                    else:
                        old = board.get_checker(*selected_piece)
                        if old:
                            old.is_clicked = False
                        selected_piece = None
                        candidate_moves = []

        if running and current_player == Color.BLACK:
            ai_choice = choose_ai_move(board, Color.BLACK)
            if ai_choice is None:
                msg = "БЕЛЫЕ ПОБЕДИЛИ!"
                draw_game_over(msg)
                time.sleep(5)
                break

            ai_path, ai_cap = ai_choice
            was_cap, became_king = board.apply_move(ai_path, ai_cap)
            ci.MOVE_SOUND.play()
            ai_notation = format_capture_path(ai_path, was_cap)
            logger.add_move(pending_white_notation or "...", ai_notation)
            pending_white_notation = None

            if was_cap or became_king:
                moves_since_capture_or_man = 0
            else:
                moves_since_capture_or_man += 1

            moved_ai = board.get_checker(*ai_path[-1])
            if moved_ai and moved_ai.is_king and not was_cap:
                kings_only_streak += 1
            elif not moved_ai or not moved_ai.is_king:
                kings_only_streak = 0

            clock.switch_player()
            current_player = Color.WHITE
            sig = board.position_signature(current_player)
            position_counts[sig] = position_counts.get(sig, 0) + 1

            is_over, _, end_msg = check_game_end(
                board, current_player, position_counts, moves_since_capture_or_man, kings_only_streak
            )
            if is_over:
                draw_screen(board, current_player, None, [], set(), clock, logger, end_msg)
                draw_game_over(end_msg)
                time.sleep(5)
                break

        draw_screen(
            board,
            current_player,
            selected_piece,
            candidate_moves,
            forced_pieces,
            clock,
            logger,
            status_note,
        )

    pygame.quit()


if __name__ == "__main__":
    root.mainloop()
    if status:
        start()
