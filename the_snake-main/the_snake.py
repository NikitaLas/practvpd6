"""Игра «Змейка» на Pygame."""
# Pygame — C-расширение, pylint не видит его члены (ложный no-member).
# pylint: disable=no-member
from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Центр поля (вычисляется один раз):
SCREEN_CENTER = ((SCREEN_WIDTH // 2), (SCREEN_HEIGHT // 2))

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

# Словарь поворотов: (нажатая клавиша, текущее направление) -> новое.
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Все ячейки игрового поля (вычисляется один раз):
ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех объектов игрового поля."""

    def __init__(self, position=SCREEN_CENTER, body_color=None):
        """Задаёт позицию и цвет объекта.

        Args:
            position: координаты объекта на поле (по умолчанию центр).
            body_color: цвет объекта в формате RGB.
        """
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовывает объект; переопределяется в дочерних классах."""

    def draw_cell(self, position, color=None):
        """Закрашивает одну ячейку поля с границей.

        Args:
            position: координаты левого верхнего угла ячейки.
            color: цвет заливки (по умолчанию цвет объекта).
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color or self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def erase_cell(self, position):
        """Затирает ячейку цветом фона.

        Args:
            position: координаты левого верхнего угла ячейки.
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)


class Apple(GameObject):
    """Яблоко, которое появляется в случайной свободной ячейке."""

    def __init__(self, occupied=()):
        """Создаёт яблоко в случайной ячейке, не занятой другими объектами.

        Args:
            occupied: позиции, на которых яблоко появляться не должно.
        """
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбирает случайную свободную ячейку для яблока.

        Args:
            occupied: позиции, на которых яблоко появляться не должно.
        """
        self.position = choice(tuple(ALL_CELLS - set(occupied)))

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка: хранит сегменты, двигается и отрисовывается."""

    def __init__(self):
        """Создаёт змейку в начальном состоянии (движется вправо)."""
        super().__init__(body_color=SNAKE_COLOR)
        self.next_direction = None
        self.reset()

    def reset(self, direction=RIGHT):
        """Возвращает змейку в начальное состояние.

        Args:
            direction: начальное направление движения.
        """
        self.length = 1
        self.positions = [self.position]
        self.direction = direction
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет направление, выбранное нажатием клавиши."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self):
        """Сдвигает змейку на одну ячейку в текущем направлении.

        Если граница поля пройдена, змейка появляется с противоположной
        стороны.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает новую голову и затирает покинутую ячейку хвоста."""
        self.draw_cell(self.get_head_position())
        if self.last:
            self.erase_cell(self.last)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш и закрытие окна.

    Args:
        game_object: змейка, чьё направление нужно изменить.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            game_object.next_direction = TURNS.get(
                (event.key, game_object.direction),
                game_object.next_direction,
            )


def main():
    """Запускает основной цикл игры."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()
        if head == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
            if snake.length > record:
                record = snake.length
                pygame.display.set_caption(f'Змейка. Рекорд: {record}')
        elif head in snake.positions[1:]:
            snake.reset(choice(DIRECTIONS))
            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
