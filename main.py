from pathlib import Path
from random import randint
from typing import List, Tuple

import pygame

FONT_SCALE: int = 35
DISP_SCALE_X: int = 40
DISP_SCALE_Y: int = 25
ROW_CNT: int = 40
COL_CNT: int = 25
LIES: int = 1
MY_NUM: int = 100
BLACK: pygame.Color = pygame.Color(20, 24, 28)
RED: pygame.Color = pygame.Color(235, 64, 52)
GREEN: pygame.Color = pygame.Color(95, 240, 50)
YELLOW: pygame.Color = pygame.Color(232, 187, 23)
CYAN: pygame.Color = pygame.Color(23, 208, 232)
BLUE: pygame.Color = pygame.Color(52, 112, 217)


def mk_col(val: int, guess: bool) -> pygame.Color:
    if val == 0:
        if guess:
            return CYAN
        else:
            return GREEN
    elif val == 1:
        if guess:
            return BLUE
        else:
            return YELLOW
    else:
        return RED


def drawboard(
    display: pygame.Surface,
    font: pygame.font.Font,
    guesses: List[int],
    my_num: int,
) -> None:

    surf = pygame.Surface((DISP_SCALE_X, DISP_SCALE_Y))
    for y in range(COL_CNT):
        for x in range(ROW_CNT):
            num = y * ROW_CNT + x
            if num >= 1000:
                return
            col: pygame.Color = mk_col(guesses[num], num == my_num)
            surf.fill(col)
            font_surf = font.render(f"{num}", False, BLACK)
            surf.blit(font_surf)

            display.blit(surf, (x * DISP_SCALE_X, y * DISP_SCALE_Y))


def xor(a: bool, b: bool) -> bool:
    return (not a and b) or (a and not b)


def guess_resolver(
    guesses: List[int],
    guess: List[bool],
    result: bool,
) -> None:
    for i in range(len(guesses)):
        if guess[i] != result:
            guesses[i] += 1


def categorize(guesses: List[int]) -> Tuple[int, int]:
    noLie: int = 0
    yeLie: int = 0
    for n in guesses:
        if n == 0:
            noLie += 1
        elif n == 1:
            yeLie += 1
    return noLie, yeLie


def mk_guess(guesses: List[int], yeTarget: int, noTarget: int) -> List[bool]:
    ye = 0
    no = 0
    yeno = noTarget == 1
    guessList: List[bool] = []
    for i in range(len(guesses)):
        if guesses[i] == 0:
            if ye < yeTarget:
                ye += 1
                guessList.append(not yeno)
            else:
                guessList.append(yeno)
        elif guesses[i] == 1:
            if no < noTarget:
                no += 1
                guessList.append(True)
            else:
                guessList.append(False)
        else:
            guessList.append(False)
    return guessList


def step_guesser(guesses: List[int], my_num: int, lie: bool) -> None:
    ye, no = categorize(guesses)
    yeTarget = (ye + 1) // 2
    noTarget = (no + 1) // 2
    guessList: List[bool] = mk_guess(guesses, yeTarget, noTarget)
    guess_resolver(guesses, guessList, guessList[my_num] != lie)


def main() -> None:
    pygame.init()
    window_dimension = (DISP_SCALE_X * ROW_CNT, DISP_SCALE_Y * COL_CNT)
    pygame.display.set_mode(
        size=window_dimension,
        flags=pygame.DOUBLEBUF,
    )
    clock = pygame.time.Clock()

    display = pygame.display.get_surface()

    assert display is not None

    font: pygame.Font = pygame.font.Font(
        Path("font") / "virtupetpixies.ttf", FONT_SCALE
    )
    guesses: List[int] = [0 for _ in range(ROW_CNT * COL_CNT)]
    num = MY_NUM
    have_lied = False
    guesscnt = 0

    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        drawboard(display, font, guesses, num)
        pygame.display.flip()
        clock.tick(3)
        if not have_lied and randint(0, 10) == 1:
            step_guesser(guesses, num, True)
            have_lied = True
        else:
            step_guesser(guesses, num, False)

        guesscnt += 1
        print(guesscnt, categorize(guesses), have_lied)
        if categorize(guesses) == (0, 1) or categorize(guesses) == (1, 0):
            drawboard(display, font, guesses, num)
            pygame.display.flip()
            for i in range(1000):
                if guesses[i] < 2:
                    print(i)
            clock.tick(1)
            clock.tick(1)
            clock.tick(1)
            guesses = [0 for _ in range(ROW_CNT * COL_CNT)]
            guesscnt = 0
            have_lied = False
            num = randint(0, 999)


main()
pygame.quit()
