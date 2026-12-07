import os
import pygame
from pygame import Surface

pygame.mixer.init()

PIECE_SIZE = (60, 60)
BOARD_SIZE = (600, 600)

CHESS_BOARD_IMG: Surface = pygame.image.load(os.path.join("Assets", "board.png"))
CHESS_BOARD: Surface = pygame.transform.scale(CHESS_BOARD_IMG, BOARD_SIZE)

WHITE_MAN: Surface = pygame.transform.smoothscale(
    pygame.image.load(os.path.join("Assets", "checkerpieces", "wP.png")),
    PIECE_SIZE,
)
BLACK_MAN: Surface = pygame.transform.smoothscale(
    pygame.image.load(os.path.join("Assets", "checkerpieces", "bP.png")),
    PIECE_SIZE,
)

# Для дамок используются отдельные спрайты или увеличенные/выделенные изображения шашек
WHITE_KING_IMG_PATH = os.path.join("Assets", "checkerpieces", "wQ.png")
BLACK_KING_IMG_PATH = os.path.join("Assets", "checkerpieces", "bQ.png")

WHITE_KING: Surface = pygame.transform.smoothscale(
    pygame.image.load(WHITE_KING_IMG_PATH if os.path.exists(WHITE_KING_IMG_PATH) else os.path.join("Assets", "chesspieces", "wP.png")),
    (66, 66),
)
BLACK_KING: Surface = pygame.transform.smoothscale(
    pygame.image.load(BLACK_KING_IMG_PATH if os.path.exists(BLACK_KING_IMG_PATH) else os.path.join("Assets", "chesspieces", "bP.png")),
    (66, 66),
)

MOVE_SOUND = pygame.mixer.Sound(os.path.join("Assets", "Move.wav"))
