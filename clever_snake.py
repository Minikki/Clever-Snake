#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clever Snake
Игра "Clever Snake" с тремя режимами игры и многоязычной поддержкой
"""

# Настройка кодировки для поддержки корейских символов
import sys
import os
if sys.platform.startswith('win'):
    # Для Windows устанавливаем кодировку UTF-8
    os.environ['PYTHONIOENCODING'] = 'utf-8'

import pygame
import random
import json
import math
from array import array
from functools import lru_cache
from enum import Enum
from typing import List, Tuple, Optional, Dict, Any

# Инициализация Pygame и детерминированного формата аудио
pygame.mixer.pre_init(frequency=22050, size=-16, channels=1, buffer=512)
pygame.init()

# Настройка кодировки для корректного отображения корейских символов
import locale
try:
    locale.setlocale(locale.LC_ALL, 'ko_KR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Korean_Korea.949')
    except:
        pass  # Используем системную кодировку по умолчанию

# Настройка pygame для поддержки Unicode
pygame.font.init()

def setup_korean_fonts():
    """Настраивает корейские шрифты для всех платформ"""
    try:
        # Пробуем разные способы проверки корейских шрифтов
        test_fonts = []
        
        # Пробуем системный шрифт через SysFont
        try:
            test_fonts.append(pygame.font.SysFont(None, 12))
        except:
            pass
        
        # Пробуем системный шрифт через Font
        try:
            test_fonts.append(pygame.font.Font(None, 12))
        except:
            pass
        
        # Проверяем каждый доступный шрифт
        korean_supported = False
        for test_font in test_fonts:
            try:
                test_surface = test_font.render("한글", True, (255, 255, 255))
                if test_surface.get_width() > 0:
                    korean_supported = True
                    break
            except:
                continue

        if not korean_supported:
            # Корейские символы не поддерживаются, выводим предупреждение
            print("⚠ Предупреждение: Корейские шрифты не найдены на системе.")
            print("Для корректного отображения корейских символов установите:")
            print("- Windows: Korean Language Pack")
            print("- macOS: Korean fonts через System Preferences")
            print("- Linux: sudo apt-get install fonts-nanum fonts-noto-cjk")
            return False
        else:
            print("✓ Корейские шрифты доступны")
        return True
    except Exception as e:
        print(f"⚠ Ошибка при настройке корейских шрифтов: {e}")
        print("Попробуйте установить корейские шрифты вручную")
        return False

# Инициализация корейских шрифтов
setup_korean_fonts()

# Список корейских шрифтов для корректного отображения
KOREAN_FONTS = [
    # Windows шрифты
    "Malgun Gothic",  # Windows 10/11
    "맑은 고딕",  # Korean name
    "Gulim",  # Windows Korean font
    "굴림",  # Korean name
    "Dotum",  # Windows Korean font
    "돋움",  # Korean name
    "Batang",  # Windows Korean font
    "바탕",  # Korean name
    "Arial Unicode MS",  # Cross-platform
    # Linux шрифты
    "Noto Sans CJK KR",  # Google Noto font (Linux)
    "Nanum Gothic",  # Linux Korean font
    "NanumBarunGothic",  # Linux Korean font
    "Nanum Myeongjo",  # Linux Korean font
    "DejaVu Sans",  # Linux fallback
    "Liberation Sans",  # Linux fallback
    # macOS шрифты
    "AppleGothic",  # macOS
    "Apple SD Gothic Neo",  # macOS
    # Общие fallback
    "Helvetica",  # Fallback
    "Arial"  # Fallback
]

@lru_cache(maxsize=32)
def get_korean_font(size: int, bold: bool = False):
    """Получает шрифт с поддержкой корейских символов"""
    def prepare_font(font):
        font.set_bold(bold)
        return font

    # Сначала пробуем использовать SysFont для лучшей поддержки системных шрифтов
    for font_name in KOREAN_FONTS:
        try:
            # Используем SysFont вместо Font для лучшей поддержки системных шрифтов
            font = pygame.font.SysFont(font_name, size)
            # Проверяем, поддерживает ли шрифт корейские символы
            test_surface = font.render("한글", True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return prepare_font(font)
        except:
            try:
                # Пробуем также через Font
                font = pygame.font.Font(font_name, size)
                test_surface = font.render("한글", True, (255, 255, 255))
                if test_surface.get_width() > 0:
                    return prepare_font(font)
            except:
                continue

    # Пробуем найти корейские шрифты в списке доступных системных шрифтов
    try:
        available_fonts = pygame.font.get_fonts()
        # Ищем шрифты, которые могут содержать корейские символы
        korean_keywords = ['nanum', 'noto', 'malgun', 'gulim', 'dotum', 'batang', 'gothic', 'arial']
        for font_name in available_fonts:
            if any(keyword in font_name.lower() for keyword in korean_keywords):
                try:
                    font = pygame.font.SysFont(font_name, size)
                    test_surface = font.render("한글", True, (255, 255, 255))
                    if test_surface.get_width() > 0:
                        return prepare_font(font)
                except:
                    continue
    except:
        pass

    # Пробуем системный шрифт через SysFont
    try:
        system_font = pygame.font.SysFont(None, size)
        test_surface = system_font.render("한글", True, (255, 255, 255))
        if test_surface.get_width() > 0:
            return prepare_font(system_font)
    except:
        pass

    # Пробуем системный шрифт через Font
    try:
        system_font = pygame.font.Font(None, size)
        test_surface = system_font.render("한글", True, (255, 255, 255))
        if test_surface.get_width() > 0:
            return prepare_font(system_font)
    except:
        pass

    # В крайнем случае используем системный шрифт без проверки
    try:
        return prepare_font(pygame.font.SysFont(None, size))
    except:
        return prepare_font(pygame.font.Font(None, size))


@lru_cache(maxsize=512)
def render_text(font: pygame.font.Font, text: str, color: Tuple[int, int, int]) -> pygame.Surface:
    return font.render(text, True, color)


# Константы
RESOLUTIONS = {
    "800x600": (800, 600),
    "1000x700": (1000, 700),
    "1200x800": (1200, 800),
    "1366x768": (1366, 768),
    "1920x1080": (1920, 1080)
}

DEFAULT_RESOLUTION = "1000x700"
WINDOW_WIDTH, WINDOW_HEIGHT = RESOLUTIONS[DEFAULT_RESOLUTION]
GRID_SIZE = 28
SNAKE_MOVE_INTERVAL = 1.0 / 6.0
TARGET_FPS = 60
SCORE_SAFE_ROWS = 3
WORD_HUD_SAFE_ROWS = 5
QUIZ_OVERLAY_TOP = 12
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
GRAY = (50, 50, 50)
LIGHT_GRAY = (200, 200, 200)
DARK_GREEN = (0, 150, 0)
APPLE_RED = (238, 72, 91)
BACKGROUND = (13, 18, 30)
PANEL = (24, 32, 48)
PANEL_SELECTED = (31, 52, 68)
ACCENT = (87, 224, 179)
MUTED = (155, 170, 190)
BORDER = (48, 62, 82)


def load_language_data() -> Dict[str, Any]:
    bundle_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(bundle_dir, "language_data.json")
    with open(path, encoding="utf-8") as data_file:
        data = json.load(data_file)

    if not isinstance(data, dict):
        raise ValueError("Invalid language_data.json: expected a JSON object")
    required_sections = ("translations", "quiz_questions", "word_targets", "alphabets", "word_translations")
    missing_sections = [section for section in required_sections if not isinstance(data.get(section), dict)]
    if missing_sections:
        raise ValueError(f"Invalid language_data.json: missing sections {', '.join(missing_sections)}")
    return data

class GameMode(Enum):
    CLASSIC = 1
    QUIZ = 2
    WORD_COLLECTION = 3

class Language(Enum):
    RUSSIAN = "ru"
    ENGLISH = "en"
    KOREAN = "ko"

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class Localization:
    def __init__(self, translations: Dict[str, Dict[str, str]]):
        self.current_lang = Language.RUSSIAN
        self.translations = translations

    def get_text(self, key: str) -> str:
        """Return translated text for the current interface language."""
        return self.translations.get(self.current_lang.value, {}).get(key, key)

    def set_language(self, lang: Language):
        """Set the active interface language."""
        self.current_lang = lang


class Snake:
    def __init__(self, x: int, y: int, grid_width: int, grid_height: int):
        self.body = [(x, y)]
        self.direction = Direction.RIGHT
        self.grow_pending = False
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.turn_locked = False

    def move(self):
        """Двигает змейку"""
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)

        # Проверка выхода за границы (телепортация) — используем размеры текущего поля
        new_head = (new_head[0] % self.grid_width, new_head[1] % self.grid_height)

        self.body.insert(0, new_head)

        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False
        self.turn_locked = False

    def grow(self):
        """Увеличивает змейку"""
        self.grow_pending = True

    def change_direction(self, new_direction: Direction):
        """Изменяет направление змейки"""
        if self.turn_locked:
            return

        # Предотвращает движение в противоположном направлении
        if (self.direction == Direction.UP and new_direction == Direction.DOWN) or \
           (self.direction == Direction.DOWN and new_direction == Direction.UP) or \
           (self.direction == Direction.LEFT and new_direction == Direction.RIGHT) or \
           (self.direction == Direction.RIGHT and new_direction == Direction.LEFT):
            return
        self.direction = new_direction
        self.turn_locked = True

    def check_collision(self) -> bool:
        """Проверяет столкновение с собой"""
        head = self.body[0]
        return head in self.body[1:]

    def draw(self, screen: pygame.Surface, previous_body: Optional[List[Tuple[int, int]]] = None,
             progress: float = 1.0):
        """Draw rounded snake segments interpolated between grid steps."""
        for index in range(len(self.body) - 1, -1, -1):
            x, y = self.body[index]
            if previous_body and index < len(previous_body):
                old_x, old_y = previous_body[index]
                dx = x - old_x
                dy = y - old_y
                if abs(dx) > self.grid_width // 2:
                    dx -= self.grid_width if dx > 0 else -self.grid_width
                if abs(dy) > self.grid_height // 2:
                    dy -= self.grid_height if dy > 0 else -self.grid_height
                x = (old_x + dx * progress) % self.grid_width
                y = (old_y + dy * progress) % self.grid_height

            shade = min(index * 3, 48)
            color = (65, 228, 166) if index == 0 else (42, 190 - shade, 139 - shade // 2)
            rect = pygame.Rect(round(x * GRID_SIZE + 1), round(y * GRID_SIZE + 1),
                               GRID_SIZE - 2, GRID_SIZE - 2)
            pygame.draw.rect(screen, color, rect, border_radius=7)
            pygame.draw.rect(screen, (17, 74, 64), rect, width=1, border_radius=7)

            if index == 0:
                self._draw_eyes(screen, rect)

    def _draw_eyes(self, screen: pygame.Surface, rect: pygame.Rect):
        eye_radius = max(2, GRID_SIZE // 9)
        if self.direction == Direction.RIGHT:
            eyes = ((rect.right - 5, rect.top + 5), (rect.right - 5, rect.bottom - 5))
        elif self.direction == Direction.LEFT:
            eyes = ((rect.left + 5, rect.top + 5), (rect.left + 5, rect.bottom - 5))
        elif self.direction == Direction.UP:
            eyes = ((rect.left + 5, rect.top + 5), (rect.right - 5, rect.top + 5))
        else:
            eyes = ((rect.left + 5, rect.bottom - 5), (rect.right - 5, rect.bottom - 5))

        for eye in eyes:
            pygame.draw.circle(screen, (238, 255, 247), eye, eye_radius)
            pygame.draw.circle(screen, (13, 37, 39), eye, max(1, eye_radius // 2))

class Apple:
    def __init__(self, grid_width: int, grid_height: int):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.position = self.generate_position()
        self.color = APPLE_RED

    def generate_position(self) -> Tuple[int, int]:
        """Генерирует случайную позицию для яблока"""
        min_y = min(SCORE_SAFE_ROWS, self.grid_height - 1)
        return (random.randint(0, self.grid_width - 1), random.randint(min_y, self.grid_height - 1))

    def respawn(self, snake_body: List[Tuple[int, int]]):
        """Перемещает яблоко в новую позицию"""
        while True:
            self.position = self.generate_position()
            if self.position not in snake_body:
                break

    def draw(self, screen: pygame.Surface):
        """Draw a glossy apple with a small stem and leaf."""
        x, y = self.position
        center = (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2 + 1)
        radius = max(7, GRID_SIZE // 2 - 2)
        pygame.draw.line(screen, (106, 77, 52),
                         (center[0], center[1] - radius + 1),
                         (center[0] + 1, center[1] - radius - 3), 2)
        leaf_rect = pygame.Rect(center[0] + 1, center[1] - radius - 4,
                                max(7, GRID_SIZE // 3), max(4, GRID_SIZE // 7))
        pygame.draw.ellipse(screen, (93, 211, 128), leaf_rect)
        pygame.draw.circle(screen, self.color, center, radius)
        pygame.draw.circle(screen, (255, 145, 151), (center[0] - 3, center[1] - 3), 2)

class QuizApple(Apple):
    def __init__(self, grid_width: int, grid_height: int, question: str, correct_answer: str, wrong_answers: List[str], answer_number: int):
        super().__init__(grid_width, grid_height)
        self.question = question
        self.correct_answer = correct_answer
        self.wrong_answers = wrong_answers
        self.answer_number = answer_number  # Номер ответа (1, 2, 3, 4)
        self.color = APPLE_RED

    def get_answers(self) -> List[str]:
        """Возвращает перемешанные ответы"""
        answers = [self.correct_answer] + self.wrong_answers
        random.shuffle(answers)
        return answers

    def draw(self, screen: pygame.Surface):
        """Отрисовывает яблоко с номером ответа"""
        super().draw(screen)
        font = get_korean_font(max(16, GRID_SIZE // 2), bold=True)
        text = render_text(font, str(self.answer_number), WHITE)
        text_rect = text.get_rect(center=(self.position[0] * GRID_SIZE + GRID_SIZE // 2,
                                        self.position[1] * GRID_SIZE + GRID_SIZE // 2))
        screen.blit(text, text_rect)

class WordApple(Apple):
    def __init__(self, grid_width: int, grid_height: int, letter: str, is_correct: bool = False):
        super().__init__(grid_width, grid_height)
        self.letter = letter
        self.is_correct = is_correct
        self.color = APPLE_RED

    def draw(self, screen: pygame.Surface):
        """Отрисовывает яблоко с буквой"""
        super().draw(screen)
        font = get_korean_font(max(16, GRID_SIZE // 2))
        text = render_text(font, self.letter, WHITE)
        text_rect = text.get_rect(center=(self.position[0] * GRID_SIZE + GRID_SIZE // 2,
                                        self.position[1] * GRID_SIZE + GRID_SIZE // 2))
        screen.blit(text, text_rect)


def get_player_data_path() -> str:
    config_dir = os.environ.get("APPDATA") or os.environ.get("XDG_CONFIG_HOME")
    if not config_dir:
        config_dir = os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(config_dir, "CleverSnake", "player_data.json")


class AudioManager:
    def __init__(self, effects_enabled: bool = True):
        self.effects_enabled = effects_enabled
        self.sounds = {}

        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(max(16, pygame.mixer.get_num_channels()))
            self.sounds = {
                "click": self._make_sound([(740, 0.045)], 0.18),
                "collect": self._make_sound([(660, 0.07), (880, 0.10)], 0.24),
                "correct": self._make_sound([(523, 0.08), (659, 0.08), (784, 0.15)], 0.24),
                "game_over": self._make_sound([(587, 0.12), (494, 0.12), (392, 0.22)], 0.20),
                "record": self._make_sound([(523, 0.09), (659, 0.09), (784, 0.09), (1047, 0.22)], 0.25)
            }
        except pygame.error as error:
            print(f"⚠ Звуки отключены: не удалось инициализировать аудио: {error}")

    def _make_sound(self, notes: List[Tuple[int, float]], volume: float) -> pygame.mixer.Sound:
        mixer_settings = pygame.mixer.get_init()
        if mixer_settings is None:
            raise pygame.error("Аудиомикшер не инициализирован")
        sample_rate = mixer_settings[0]
        samples = array("h")
        for frequency, duration in notes:
            sample_count = int(sample_rate * duration)
            for index in range(sample_count):
                attack = min(1.0, index / max(1.0, sample_rate * 0.012))
                release = min(1.0, (sample_count - index) / max(1.0, sample_rate * 0.035))
                envelope = min(attack, release)
                phase = 2 * math.pi * frequency * index / sample_rate
                tone = math.sin(phase) if frequency else 0.0
                samples.append(round(32767 * volume * envelope * tone))
        sound = pygame.mixer.Sound(buffer=samples.tobytes())
        sound.set_volume(0.65)
        return sound

    def play(self, sound_name: str):
        if self.effects_enabled and sound_name in self.sounds:
            self.sounds[sound_name].play()

    def toggle_effects(self) -> bool:
        self.effects_enabled = not self.effects_enabled
        return self.effects_enabled


class Game:
    def __init__(self):
        self.current_resolution = DEFAULT_RESOLUTION
        self.fullscreen = False
        self.window_width, self.window_height = RESOLUTIONS[self.current_resolution]
        self.grid_width = self.window_width // GRID_SIZE
        self.grid_height = self.window_height // GRID_SIZE
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Clever Snake")
        self.clock = pygame.time.Clock()
        self.language_data = load_language_data()
        self.localization = Localization(self.language_data["translations"])
        self.interface_lang = Language.RUSSIAN
        self.learn_lang = Language.RUSSIAN
        self.player_data_path = get_player_data_path()
        player_data = self._load_player_data()
        self.records = {
            mode.name.lower(): player_data.get("records", {}).get(mode.name.lower(), 0)
            for mode in GameMode
        }
        self.records = {
            mode: score if isinstance(score, int) and not isinstance(score, bool) and score >= 0 else 0
            for mode, score in self.records.items()
        }
        self.is_new_record = False
        self.audio = AudioManager(
            effects_enabled=player_data.get("effects_enabled", True) is True
        )
        self.running = True
        self.current_screen = "menu"
        self.game_mode = None
        self.snake = None
        self.apple = None
        self.previous_snake_body = []
        self.move_accumulator = 0.0
        self.render_progress = 0.0
        self.score = 0
        self.paused = False
        self.quiz_questions = self.language_data["quiz_questions"]
        self.word_targets = self.language_data["word_targets"]
        self.current_word = ""  # Слово на языке интерфейса (для отображения)
        self.current_word_learn_lang = ""  # Слово на изучаемом языке (для сбора букв)
        self.collected_letters = []
        self.quiz_question = None
        self.quiz_answers = []
        self.quiz_correct_answer = ""
        self.quiz_correct_number = 0  # Номер правильного ответа
        self.quiz_overlay_height = 0
        self.quiz_overlay_metrics: Optional[Tuple[List[str], List[List[str]], List[int], int]] = None
        self.quiz_apples = []  # Список яблок с номерами ответов
        self.word_apples: List[WordApple] = [] # Список яблок для режима сбора слов
        self.quiz_result = None
        self.quiz_result_timer = 0.0
        self.used_questions = []  # Список использованных вопросов
        self.quiz_completed = False  # Флаг завершения викторины

    def _load_player_data(self) -> Dict[str, Any]:
        try:
            with open(self.player_data_path, encoding="utf-8") as data_file:
                data = json.load(data_file)
        except FileNotFoundError:
            return {}
        except (OSError, json.JSONDecodeError) as error:
            print(f"⚠ Не удалось прочитать сохранение игрока: {error}")
            return {}

        if not isinstance(data, dict):
            print("⚠ Сохранение игрока повреждено: ожидался JSON-объект")
            return {}
        if not isinstance(data.get("records", {}), dict):
            print("⚠ Таблица рекордов повреждена; рекорды будут сброшены")
            data["records"] = {}
        return data

    def _save_player_data(self):
        data = {
            "effects_enabled": self.audio.effects_enabled,
            "records": self.records
        }
        try:
            os.makedirs(os.path.dirname(self.player_data_path), exist_ok=True)
            with open(self.player_data_path, "w", encoding="utf-8") as data_file:
                json.dump(data, data_file, ensure_ascii=False, indent=2)
        except OSError as error:
            print(f"⚠ Не удалось сохранить настройки и рекорды: {error}")

    def _record_score(self) -> bool:
        if self.game_mode is None:
            return False
        mode_name = self.game_mode.name.lower()
        if self.score <= self.records.get(mode_name, 0):
            return False
        self.records[mode_name] = self.score
        self.is_new_record = True
        self._save_player_data()
        self.audio.play("record")
        return True

    def _finish_game(self):
        self.current_screen = "game_over"
        self.is_new_record = False
        if not self._record_score():
            self.audio.play("game_over")

    def change_resolution(self, resolution: str, fullscreen: Optional[bool] = None):
        """Изменяет разрешение и режим окна, сохраняя актуальные размеры поля."""
        if resolution not in RESOLUTIONS:
            return False

        target_fullscreen = self.fullscreen if fullscreen is None else fullscreen
        width, height = RESOLUTIONS[resolution]
        flags = pygame.FULLSCREEN if target_fullscreen else 0
        screen = pygame.display.set_mode((width, height), flags)

        self.current_resolution = resolution
        self.fullscreen = target_fullscreen
        self.window_width, self.window_height = width, height
        self.grid_width = width // GRID_SIZE
        self.grid_height = height // GRID_SIZE
        self.screen = screen
        return True

    def toggle_fullscreen(self):
        """Переключает между оконным и полноэкранным режимами."""
        self.change_resolution(self.current_resolution, fullscreen=not self.fullscreen)

    def _get_word_translation(self, word: str, to_lang: str) -> str:
        """Look up a vocabulary translation in the language catalog."""
        translations = self.language_data["word_translations"].get(word, {})
        return translations.get(to_lang, word)

    def _get_random_letter(self, lang: Language) -> str:
        """Возвращает случайную букву из алфавита выбранного языка"""
        return random.choice(self.language_data["alphabets"][lang.value])

    def start_game(self, mode: GameMode):
        """Начинает игру в выбранном режиме"""
        self.game_mode = mode
        self.snake = Snake(self.grid_width // 2, self.grid_height // 2, self.grid_width, self.grid_height)
        self.previous_snake_body = self.snake.body.copy()
        self.move_accumulator = 0.0
        self.render_progress = 0.0
        self.score = 0
        self.paused = False
        self.is_new_record = False
        self.current_screen = "game"
        self.used_questions = []  # Сбрасываем использованные вопросы
        self.quiz_completed = False  # Сбрасываем флаг завершения

        if mode == GameMode.CLASSIC:
            self.apple = Apple(self.grid_width, self.grid_height)
            self.apple.respawn(self.snake.body)
        elif mode == GameMode.QUIZ:
            self._spawn_quiz_apple()
        elif mode == GameMode.WORD_COLLECTION:
            self.current_word = ""
            self.current_word_learn_lang = ""
            self.collected_letters = []
            self._spawn_word_apple()

    def _spawn_quiz_apple(self):
        """Создает яблоки с номерами ответов для викторины"""
        questions = self.quiz_questions.get(self.learn_lang.value, [])
        available_questions = [q for q in questions if q not in self.used_questions]

        if not available_questions:
            # Все вопросы использованы - игра завершена
            self.quiz_completed = True
            self.current_screen = "quiz_completed"
            self.is_new_record = False
            if not self._record_score():
                self.audio.play("correct")
            return

        if available_questions:
            q = random.choice(available_questions)
            self.used_questions.append(q)  # Добавляем вопрос в использованные
            self.quiz_question = q["question"]
            self.quiz_answers = [q["correct"]] + q["wrong"]
            random.shuffle(self.quiz_answers)
            self.quiz_correct_answer = q["correct"]
            self.quiz_correct_number = self.quiz_answers.index(q["correct"]) + 1
            self.quiz_overlay_metrics = self._get_quiz_overlay_metrics()
            self.quiz_overlay_height = self.quiz_overlay_metrics[3]

            # Создаем яблоки с номерами ответов
            self.quiz_apples = []
            occupied_positions = list(self.snake.body)
            for i in range(len(self.quiz_answers)):
                apple = QuizApple(self.grid_width, self.grid_height, q["question"], q["correct"], q["wrong"], i + 1)
                apple.position = self._get_random_quiz_apple_position(occupied_positions)
                self.quiz_apples.append(apple)
                occupied_positions.append(apple.position)

            # Устанавливаем первое яблоко как текущее для отображения
            self.apple = self.quiz_apples[0]

    def _get_random_quiz_apple_position(
        self, occupied_positions: Optional[List[Tuple[int, int]]] = None
    ) -> Tuple[int, int]:
        """Find a free quiz apple cell below the question overlay."""
        occupied = set(self.snake.body)
        if occupied_positions:
            occupied.update(occupied_positions)
        min_y = (QUIZ_OVERLAY_TOP + self.quiz_overlay_height) // GRID_SIZE + 2
        while True:
            x = random.randint(2, self.grid_width - 3)
            y = random.randint(min_y, self.grid_height - 3)
            position = (x, y)
            if position not in occupied:
                return position

    def _spawn_word_apple(self):
        """Создает яблоки для режима сбора слов: одно правильное и несколько неправильных"""
        if not self.current_word:
            # Берем слово из словаря языка интерфейса (для отображения)
            words = self.word_targets.get(self.interface_lang.value, [])
            if words:
                self.current_word = random.choice(words)
                # Получаем перевод этого слова на язык игры (для сбора букв)
                self.current_word_learn_lang = self._get_word_translation(
                    self.current_word,
                    self.learn_lang.value
                )
                self.collected_letters = []
            else:
                return  # Нет слов для сбора

        # Проверяем по слову на языке игры (так как буквы собираем на языке игры)
        if len(self.collected_letters) >= len(self.current_word_learn_lang):
            # Слово собрано, начинаем новое
            self.score += 10
            self.current_word = ""
            self.current_word_learn_lang = ""
            self.collected_letters = []
            self._spawn_word_apple()
            return

        self.word_apples = []
        occupied_positions = list(self.snake.body)

        # 1. Создаем правильное яблоко (буква из слова на языке игры)
        correct_letter = self.current_word_learn_lang[len(self.collected_letters)]
        correct_pos = self._get_unique_position(occupied_positions, WORD_HUD_SAFE_ROWS)
        correct_apple = WordApple(self.grid_width, self.grid_height, correct_letter, is_correct=True)
        correct_apple.position = correct_pos
        self.word_apples.append(correct_apple)
        occupied_positions.append(correct_pos)

        # 2. Создаем неправильные яблоки (от 2 до 4)
        num_wrong_apples = random.randint(2, 4)
        for _ in range(num_wrong_apples):
            wrong_letter = self._get_random_letter(self.learn_lang)
            # Убедимся, что неправильная буква не является текущей правильной
            while wrong_letter == correct_letter:
                wrong_letter = self._get_random_letter(self.learn_lang)

            wrong_pos = self._get_unique_position(occupied_positions, WORD_HUD_SAFE_ROWS)
            wrong_apple = WordApple(self.grid_width, self.grid_height, wrong_letter, is_correct=False)
            wrong_apple.position = wrong_pos
            self.word_apples.append(wrong_apple)
            occupied_positions.append(wrong_pos)

    def _get_unique_position(
        self, occupied_positions: List[Tuple[int, int]], min_y: int = SCORE_SAFE_ROWS
    ) -> Tuple[int, int]:
        """Generate a free cell below the HUD."""
        while True:
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(min_y, self.grid_height - 1)
            new_position = (x, y)
            if new_position not in occupied_positions:
                return new_position

    def handle_events(self):
        """Обрабатывает события"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                # Универсальная обработка клавиш R, M, Q, ESC
                if event.key == pygame.K_r:
                    self._handle_restart_key()
                elif event.key == pygame.K_m:
                    if self.current_screen == "settings":
                        self._handle_settings_events(event)
                    else:
                        self._handle_menu_key()
                elif event.key == pygame.K_q:
                    self._handle_quit_key()
                elif event.key == pygame.K_ESCAPE:
                    self._handle_escape_key()
                else:
                    # Специфичная обработка для каждого экрана
                    if self.current_screen == "menu":
                        self._handle_menu_events(event)
                    elif self.current_screen == "settings":
                        self._handle_settings_events(event)
                    elif self.current_screen == "game":
                        self._handle_game_events(event)
                    elif self.current_screen == "quiz_completed":
                        self._handle_quiz_completed_events(event)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_mouse_click(event.pos)

    def _handle_mouse_click(self, position: Tuple[int, int]):
        if self.current_screen == "menu":
            menu_options = self._get_menu_option_rects()
            mode_by_option = {
                "mode_1": GameMode.CLASSIC,
                "mode_2": GameMode.QUIZ,
                "mode_3": GameMode.WORD_COLLECTION
            }
            for option, mode in mode_by_option.items():
                if menu_options[option].collidepoint(position):
                    self.audio.play("click")
                    self.start_game(mode)
                    return
            if menu_options["settings"].collidepoint(position):
                self.audio.play("click")
                self.current_screen = "settings"
            elif menu_options["exit"].collidepoint(position):
                self.audio.play("click")
                self.running = False
            return

        if self.current_screen == "settings":
            _, _, options = self._get_settings_layout()
            for language in Language:
                if options[f"interface:{language.value}"].collidepoint(position):
                    self.audio.play("click")
                    self.interface_lang = language
                    self.localization.set_language(language)
                    return
                if options[f"learn:{language.value}"].collidepoint(position):
                    self.audio.play("click")
                    self.learn_lang = language
                    return
            for resolution in RESOLUTIONS:
                if options[f"resolution:{resolution}"].collidepoint(position):
                    self.audio.play("click")
                    self.change_resolution(resolution)
                    return
            if options["display_mode"].collidepoint(position):
                self.audio.play("click")
                self.toggle_fullscreen()
                return
            if options["effects"].collidepoint(position):
                self.audio.play("click")
                self.audio.toggle_effects()
                self._save_player_data()
                return
            if options["back"].collidepoint(position):
                self.audio.play("click")
                self.current_screen = "menu"
            return

        if self.current_screen in ("game_over", "quiz_completed"):
            _, restart_rect, menu_rect = self._get_end_screen_layout()
            if restart_rect.collidepoint(position):
                self._handle_restart_key()
            elif menu_rect.collidepoint(position):
                self.current_screen = "menu"

    def _handle_restart_key(self):
        """Универсальная обработка клавиши R (перезапуск)"""
        if self.current_screen == "game_over":
            self.audio.play("click")
            # Перезапуск игры в том же режиме
            if self.game_mode:
                self.start_game(self.game_mode)
        elif self.current_screen == "quiz_completed":
            self.audio.play("click")
            # Перезапуск викторины
            self.start_game(GameMode.QUIZ)
        elif self.current_screen == "game":
            self.audio.play("click")
            # Перезапуск текущей игры
            if self.game_mode:
                self.start_game(self.game_mode)

    def _handle_menu_key(self):
        """Универсальная обработка клавиши M (главное меню)"""
        if self.current_screen in ["game_over", "quiz_completed", "game"]:
            self.audio.play("click")
            self.current_screen = "menu"

    def _handle_quit_key(self):
        """Универсальная обработка клавиши Q (выход)"""
        if self.current_screen == "game":
            self.audio.play("click")
            self.current_screen = "menu"
        elif self.current_screen == "menu":
            self.audio.play("click")
            self.running = False
        elif self.current_screen == "settings":
            self.audio.play("click")
            self.current_screen = "menu"

    def _handle_escape_key(self):
        """Универсальная обработка клавиши ESC (назад)"""
        if self.current_screen == "settings":
            self.audio.play("click")
            self.current_screen = "menu"
        elif self.current_screen == "game":
            self.audio.play("click")
            self.current_screen = "menu"
        elif self.current_screen == "quiz_completed":
            self.audio.play("click")
            self.current_screen = "menu"

    def _handle_menu_events(self, event):
        """Обрабатывает события главного меню"""
        if event.key == pygame.K_1:
            self.audio.play("click")
            self.start_game(GameMode.CLASSIC)
        elif event.key == pygame.K_2:
            self.audio.play("click")
            self.start_game(GameMode.QUIZ)
        elif event.key == pygame.K_3:
            self.audio.play("click")
            self.start_game(GameMode.WORD_COLLECTION)
        elif event.key == pygame.K_s:
            self.audio.play("click")
            self.current_screen = "settings"
        # Клавиша Q теперь обрабатывается универсально

    def _handle_settings_events(self, event):
        """Обрабатывает события настроек"""
        if event.key in (
            pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
            pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0,
            pygame.K_MINUS, pygame.K_f, pygame.K_e
        ):
            self.audio.play("click")
        # Клавиша ESC теперь обрабатывается универсально
        if event.key == pygame.K_1:
            self.interface_lang = Language.RUSSIAN
            self.localization.set_language(Language.RUSSIAN)
        elif event.key == pygame.K_2:
            self.interface_lang = Language.ENGLISH
            self.localization.set_language(Language.ENGLISH)
        elif event.key == pygame.K_3:
            self.interface_lang = Language.KOREAN
            self.localization.set_language(Language.KOREAN)
        elif event.key == pygame.K_4:
            self.learn_lang = Language.RUSSIAN
        elif event.key == pygame.K_5:
            self.learn_lang = Language.ENGLISH
        elif event.key == pygame.K_6:
            self.learn_lang = Language.KOREAN
        elif event.key == pygame.K_7:
            self.change_resolution("800x600")
        elif event.key == pygame.K_8:
            self.change_resolution("1000x700")
        elif event.key == pygame.K_9:
            self.change_resolution("1200x800")
        elif event.key == pygame.K_0:
            self.change_resolution("1366x768")
        elif event.key == pygame.K_MINUS:
            self.change_resolution("1920x1080")
        elif event.key == pygame.K_f:
            self.toggle_fullscreen()
        elif event.key == pygame.K_e:
            self.audio.toggle_effects()
            self._save_player_data()

    def _handle_game_events(self, event):
        """Обрабатывает события игры"""
        if event.key == pygame.K_w:
            self.snake.change_direction(Direction.UP)
        elif event.key == pygame.K_s:
            self.snake.change_direction(Direction.DOWN)
        elif event.key == pygame.K_a:
            self.snake.change_direction(Direction.LEFT)
        elif event.key == pygame.K_d:
            self.snake.change_direction(Direction.RIGHT)
        elif event.key == pygame.K_c:
            self.audio.play("click")
            self.paused = not self.paused
        elif event.key == pygame.K_v and self.paused:
            self.audio.play("click")
            self.paused = False
        # Клавиша Q теперь обрабатывается универсально

    def _handle_quiz_events(self, event):
        """Обрабатывает события викторины"""
        # Викторина теперь работает через поедание яблок, события не нужны
        pass

    def _handle_quiz_completed_events(self, event):
        """Обрабатывает события экрана завершения викторины"""
        # Клавиши R и M теперь обрабатываются универсально
        pass

    def _check_quiz_answer(self, apple_number: int):
        """Проверяет ответ на вопрос викторины по номеру съеденного яблока"""
        if apple_number == self.quiz_correct_number:
            self.quiz_result = True
            self.score += 10
            self.audio.play("correct")
            self.quiz_result_timer = 0.5
            # Создаем новый вопрос
            self._spawn_quiz_apple()
        else:
            self._finish_game()

    def update(self, delta_time: float = 1.0 / TARGET_FPS):
        """Advance game state at a fixed snake speed, independent of render FPS."""
        delta_time = max(0.0, min(delta_time, 0.25))
        if self.current_screen == "game" and not self.paused:
            self.move_accumulator += delta_time
            while self.move_accumulator + 1e-9 >= SNAKE_MOVE_INTERVAL and self.current_screen == "game" and not self.paused:
                self.previous_snake_body = self.snake.body.copy()
                self.snake.move()
                self.move_accumulator = max(0.0, self.move_accumulator - SNAKE_MOVE_INTERVAL)

                if self.snake.check_collision():
                    self._finish_game()
                    self.move_accumulator = 0.0
                    break

                if self.game_mode == GameMode.QUIZ:
                    for apple in self.quiz_apples:
                        if self.snake.body[0] == apple.position:
                            self.snake.grow()
                            self._check_quiz_answer(apple.answer_number)
                            break
                elif self.game_mode == GameMode.WORD_COLLECTION:
                    for apple in self.word_apples:
                        if self.snake.body[0] == apple.position:
                            if apple.is_correct:
                                self.snake.grow()
                                self.collected_letters.append(apple.letter)
                                self.score += 1
                                self.audio.play("collect")
                                self._spawn_word_apple()
                            else:
                                self._finish_game()
                            break
                elif self.snake.body[0] == self.apple.position:
                    self.snake.grow()
                    self.score += 1
                    self.audio.play("collect")
                    self.apple.respawn(self.snake.body)

        if self.quiz_result_timer > 0:
            self.quiz_result_timer = max(0.0, self.quiz_result_timer - delta_time)
            if self.quiz_result_timer <= 0.0:
                self.quiz_result = None
        self.render_progress = min(self.move_accumulator / SNAKE_MOVE_INTERVAL, 1.0)

    def draw(self):
        """Отрисовывает игру"""
        self.screen.fill(BACKGROUND)

        if self.current_screen == "menu":
            self._draw_menu()
        elif self.current_screen == "settings":
            self._draw_settings()
        elif self.current_screen == "game":
            self._draw_game()
        elif self.current_screen == "game_over":
            self._draw_game_over()
        elif self.current_screen == "quiz_completed":
            self._draw_quiz_completed()

        pygame.display.flip()

    def _draw_panel(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, PANEL, rect, border_radius=18)
        pygame.draw.rect(self.screen, BORDER, rect, width=1, border_radius=18)

    def _draw_option(self, rect: pygame.Rect, key: str, label: str, selected: bool = False):
        fill = PANEL_SELECTED if selected else PANEL
        outline = ACCENT if selected else BORDER
        pygame.draw.rect(self.screen, fill, rect, border_radius=12)
        pygame.draw.rect(self.screen, outline, rect, width=2 if selected else 1, border_radius=12)
        font = get_korean_font(20)
        key_text = render_text(font, key, ACCENT if selected else MUTED)
        label_text = render_text(font, label, WHITE)
        self.screen.blit(key_text, (rect.x + 14, rect.centery - key_text.get_height() // 2))
        self.screen.blit(label_text, (rect.x + 58, rect.centery - label_text.get_height() // 2))

    def _wrap_text_lines(self, text: str, font: pygame.font.Font, max_width: int) -> List[str]:
        lines = []
        current_line = ""
        for word in text.split():
            chunks = [word]
            if font.size(word)[0] > max_width:
                chunks = []
                chunk = ""
                for character in word:
                    if chunk and font.size(chunk + character)[0] > max_width:
                        chunks.append(chunk)
                        chunk = character
                    else:
                        chunk += character
                if chunk:
                    chunks.append(chunk)

            for chunk in chunks:
                candidate = f"{current_line} {chunk}".strip()
                if current_line and font.size(candidate)[0] > max_width:
                    lines.append(current_line)
                    current_line = chunk
                else:
                    current_line = candidate
        if current_line:
            lines.append(current_line)
        return lines or [""]

    def _draw_wrapped_text(self, text: str, font: pygame.font.Font, color: Tuple[int, int, int],
                           center: Tuple[int, int], max_width: int):
        lines = self._wrap_text_lines(text, font, max_width)
        line_height = font.get_linesize()
        start_y = center[1] - len(lines) * line_height // 2
        for index, line in enumerate(lines):
            rendered = render_text(font, line, color)
            self.screen.blit(rendered, rendered.get_rect(center=(center[0], start_y + index * line_height + line_height // 2)))

    def _get_menu_option_rects(self) -> Dict[str, pygame.Rect]:
        card_gap = 16
        card_width = (self.window_width - 80 - card_gap * 2) // 3
        card_y = 190
        card_height = 190
        start_x = (self.window_width - (card_width * 3 + card_gap * 2)) // 2
        options = {
            f"mode_{index}": pygame.Rect(
                start_x + (index - 1) * (card_width + card_gap), card_y, card_width, card_height
            )
            for index in (1, 2, 3)
        }
        action_y = card_y + card_height + 18
        action_width = min(260, (self.window_width - 96) // 2)
        options["settings"] = pygame.Rect(
            self.window_width // 2 - action_width - 8, action_y, action_width, 52
        )
        options["exit"] = pygame.Rect(
            self.window_width // 2 + 8, action_y, action_width, 52
        )
        return options

    def _get_settings_layout(self) -> Tuple[pygame.Rect, pygame.Rect, Dict[str, pygame.Rect]]:
        margin = 30
        gap = 16
        panel_y = 132
        panel_height = self.window_height - 205
        panel_width = (self.window_width - margin * 2 - gap) // 2
        left_panel = pygame.Rect(margin, panel_y, panel_width, panel_height)
        right_panel = pygame.Rect(margin + panel_width + gap, panel_y, panel_width, panel_height)
        options = {}

        for index, language in enumerate(Language):
            options[f"interface:{language.value}"] = pygame.Rect(
                left_panel.x + 18, left_panel.y + 58 + index * 48, left_panel.width - 36, 40
            )
            options[f"learn:{language.value}"] = pygame.Rect(
                left_panel.x + 18, left_panel.y + 258 + index * 38, left_panel.width - 36, 34
            )

        resolution_options = [
            (7, "800x600"),
            (8, "1000x700"),
            (9, "1200x800"),
            (0, "1366x768"),
            ("-", "1920x1080")
        ]
        for index, (_, resolution) in enumerate(resolution_options):
            options[f"resolution:{resolution}"] = pygame.Rect(
                right_panel.x + 18, right_panel.y + 58 + index * 40, right_panel.width - 36, 34
            )

        options["display_mode"] = pygame.Rect(
            right_panel.x + 18, right_panel.y + 258, right_panel.width - 36, 34
        )
        footer_margin = 24
        footer_gap = 12
        footer_width = (self.window_width - footer_margin * 2 - footer_gap) // 2
        footer_y = self.window_height - 49
        options["effects"] = pygame.Rect(footer_margin, footer_y, footer_width, 38)
        options["back"] = pygame.Rect(footer_margin + footer_width + footer_gap, footer_y,
                                      footer_width, 38)
        return left_panel, right_panel, options

    def _get_end_screen_layout(self) -> Tuple[pygame.Rect, pygame.Rect, pygame.Rect]:
        panel_width = min(600, self.window_width - 48)
        panel_height = min(390, self.window_height - 64)
        panel = pygame.Rect(
            (self.window_width - panel_width) // 2,
            (self.window_height - panel_height) // 2,
            panel_width,
            panel_height
        )
        button_gap = 16
        button_width = (panel_width - 64 - button_gap) // 2
        button_y = panel.bottom - 82
        restart = pygame.Rect(panel.x + 24, button_y, button_width, 56)
        menu = pygame.Rect(restart.right + button_gap, button_y, button_width, 56)
        return panel, restart, menu

    def _draw_menu(self):
        font_title = get_korean_font(48)
        font_heading = get_korean_font(24)
        font_body = get_korean_font(17)
        title = render_text(font_title, self.localization.get_text("title"), WHITE)
        self.screen.blit(title, title.get_rect(center=(self.window_width // 2, 82)))
        pygame.draw.line(self.screen, ACCENT, (self.window_width // 2 - 46, 120),
                         (self.window_width // 2 + 46, 120), 3)
        heading = render_text(font_heading, self.localization.get_text("choose_mode"), MUTED)
        self.screen.blit(heading, heading.get_rect(center=(self.window_width // 2, 157)))

        modes = [
            (1, self.localization.get_text("classic_mode")),
            (2, self.localization.get_text("quiz_mode")),
            (3, self.localization.get_text("word_mode"))
        ]
        option_rects = self._get_menu_option_rects()

        for key, mode_name in modes:
            rect = option_rects[f"mode_{key}"]
            self._draw_panel(rect)
            badge = pygame.Rect(rect.centerx - 20, rect.y + 22, 40, 40)
            pygame.draw.rect(self.screen, PANEL_SELECTED, badge, border_radius=12)
            number = render_text(font_heading, str(key), ACCENT)
            self.screen.blit(number, number.get_rect(center=badge.center))
            self._draw_wrapped_text(mode_name, font_heading, WHITE,
                                    (rect.centerx, rect.y + 116), rect.width - 28)

        self._draw_option(option_rects["settings"], "S", self.localization.get_text("settings"))
        self._draw_option(option_rects["exit"], "Q", self.localization.get_text("exit"))

        controls_y = option_rects["settings"].bottom + 24
        controls_text = render_text(font_body, self.localization.get_text("controls"), MUTED)
        self.screen.blit(controls_text, controls_text.get_rect(center=(self.window_width // 2, controls_y)))
        control_items = [
            self.localization.get_text("up"),
            self.localization.get_text("down"),
            self.localization.get_text("left"),
            self.localization.get_text("right")
        ]
        movement_text = "   |   ".join(control_items)
        movement = render_text(font_body, movement_text, MUTED)
        self.screen.blit(movement, movement.get_rect(center=(self.window_width // 2, controls_y + 22)))
        other_controls = [
            self.localization.get_text("pause_key"),
            self.localization.get_text("resume_key"),
            self.localization.get_text("quit_key")
        ]
        shortcuts = render_text(font_body, "   |   ".join(other_controls), MUTED)
        self.screen.blit(shortcuts, shortcuts.get_rect(center=(self.window_width // 2, controls_y + 43)))

    def _draw_settings(self):
        font_title = get_korean_font(42)
        font_heading = get_korean_font(21)
        title = render_text(font_title, self.localization.get_text("settings"), WHITE)
        self.screen.blit(title, title.get_rect(center=(self.window_width // 2, 76)))
        pygame.draw.line(self.screen, ACCENT, (self.window_width // 2 - 40, 109),
                         (self.window_width // 2 + 40, 109), 3)

        left_panel, right_panel, option_rects = self._get_settings_layout()
        self._draw_panel(left_panel)
        self._draw_panel(right_panel)

        languages = [
            (1, "Русский", Language.RUSSIAN),
            (2, "English", Language.ENGLISH),
            (3, "한국어", Language.KOREAN)
        ]

        interface_title = render_text(font_heading, self.localization.get_text("interface_lang"), ACCENT)
        self.screen.blit(interface_title, (left_panel.x + 20, left_panel.y + 22))
        for key, name, lang in languages:
            option_rect = option_rects[f"interface:{lang.value}"]
            self._draw_option(option_rect, str(key), name, lang == self.interface_lang)

        learn_title = render_text(font_heading, self.localization.get_text("learn_lang"), ACCENT)
        self.screen.blit(learn_title, (left_panel.x + 20, left_panel.y + 222))
        for key, name, lang in languages:
            option_rect = option_rects[f"learn:{lang.value}"]
            self._draw_option(option_rect, str(key + 3), name, lang == self.learn_lang)

        resolution_options = [
            (7, "800x600"),
            (8, "1000x700"),
            (9, "1200x800"),
            (0, "1366x768"),
            ("-", "1920x1080")
        ]
        resolution_title = render_text(font_heading, self.localization.get_text("resolution"), ACCENT)
        self.screen.blit(resolution_title, (right_panel.x + 20, right_panel.y + 22))
        for key, resolution in resolution_options:
            option_rect = option_rects[f"resolution:{resolution}"]
            self._draw_option(option_rect, str(key), resolution, resolution == self.current_resolution)

        display_mode = self.localization.get_text("fullscreen" if self.fullscreen else "windowed")
        self._draw_option(
            option_rects["display_mode"],
            "F",
            f"{self.localization.get_text('display_mode')}: {display_mode}",
            selected=self.fullscreen
        )

        effects_label = self.localization.get_text("on" if self.audio.effects_enabled else "off")
        self._draw_option(
            option_rects["effects"],
            "E",
            f"{self.localization.get_text('effects')}: {effects_label}",
            selected=self.audio.effects_enabled
        )
        self._draw_option(
            option_rects["back"], "ESC", self.localization.get_text("back_to_menu")
        )

    def _draw_game(self):
        """Отрисовывает игровое поле"""
        self.snake.draw(self.screen, self.previous_snake_body, self.render_progress)

        if self.game_mode == GameMode.QUIZ:
            for apple in self.quiz_apples:
                apple.draw(self.screen)
        elif self.game_mode == GameMode.WORD_COLLECTION:
            for apple in self.word_apples:
                apple.draw(self.screen)
        else:
            self.apple.draw(self.screen)

        if self.game_mode == GameMode.QUIZ:
            self._draw_quiz_overlay()
        elif self.game_mode == GameMode.WORD_COLLECTION:
            self._draw_word_hud()
        else:
            self._draw_score_hud()

        if self.paused:
            font_large = get_korean_font(72)
            pause_text = render_text(font_large, self.localization.get_text("pause"), YELLOW)
            pause_rect = pause_text.get_rect(center=(self.window_width // 2, self.window_height // 2))
            self.screen.blit(pause_text, pause_rect)

        if self.quiz_result is not None:
            font_large = get_korean_font(48)
            if self.quiz_result:
                result_text = render_text(font_large, self.localization.get_text("correct"), GREEN)
            else:
                result_text = render_text(font_large, self.localization.get_text("wrong"), RED)
            result_rect = result_text.get_rect(center=(self.window_width // 2, self.window_height // 2))
            self.screen.blit(result_text, result_rect)

    def _draw_score_hud(self):
        score_panel = pygame.Rect(12, 12, 190, 46)
        self._draw_panel(score_panel)
        font = get_korean_font(20)
        score_text = render_text(font, f"{self.localization.get_text('score')}: {self.score}", WHITE)
        self.screen.blit(score_text, (score_panel.x + 14, score_panel.centery - score_text.get_height() // 2))

    def _draw_word_hud(self):
        panel = pygame.Rect(12, 12, min(560, self.window_width - 24), 118)
        self._draw_panel(panel)

        score_rect = pygame.Rect(panel.right - 150, panel.y + 12, 136, 30)
        pygame.draw.rect(self.screen, PANEL_SELECTED, score_rect, border_radius=10)
        score_font = get_korean_font(17)
        score_text = render_text(score_font, f"{self.localization.get_text('score')}: {self.score}", ACCENT)
        self.screen.blit(score_text, score_text.get_rect(center=score_rect.center))

        text_font = get_korean_font(20)
        word_text = render_text(
            text_font, f"{self.localization.get_text('word')}: {self.current_word}", WHITE
        )
        collected_text = render_text(
            text_font, f"{self.localization.get_text('collect_word')}: {''.join(self.collected_letters)}",
            WHITE
        )
        self.screen.blit(word_text, (panel.x + 16, panel.y + 48))
        self.screen.blit(collected_text, (panel.x + 16, panel.y + 78))

        progress = len(self.collected_letters) / max(1, len(self.current_word_learn_lang))
        bar_rect = pygame.Rect(panel.x + 16, panel.bottom - 12, panel.width - 32, 5)
        pygame.draw.rect(self.screen, BORDER, bar_rect, border_radius=3)
        fill_width = round(bar_rect.width * min(progress, 1.0))
        if fill_width:
            pygame.draw.rect(
                self.screen,
                ACCENT,
                pygame.Rect(bar_rect.x, bar_rect.y, fill_width, bar_rect.height),
                border_radius=3
            )

    def _get_quiz_overlay_metrics(self) -> Tuple[List[str], List[List[str]], List[int], int]:
        panel_width = self.window_width - 32
        content_width = panel_width - 36
        question_font = get_korean_font(max(20, min(26, self.window_width // 32)))
        answer_font = get_korean_font(max(16, min(20, self.window_width // 45)))
        question_lines = self._wrap_text_lines(self.quiz_question or "", question_font, content_width)
        answer_lines = [
            self._wrap_text_lines(f"{index}. {answer}", answer_font, content_width - 20)
            for index, answer in enumerate(self.quiz_answers, start=1)
        ]
        answer_heights = [
            max(34, len(lines) * answer_font.get_linesize() + 10)
            for lines in answer_lines
        ]
        question_height = len(question_lines) * question_font.get_linesize()
        panel_height = (
            14 + 28 + 8 + question_height + 10
            + sum(answer_heights) + max(0, len(answer_heights) - 1) * 6 + 14
        )
        return question_lines, answer_lines, answer_heights, panel_height

    def _draw_quiz_overlay(self):
        metrics = self.quiz_overlay_metrics or self._get_quiz_overlay_metrics()
        question_lines, answer_lines, answer_heights, panel_height = metrics
        panel = pygame.Rect(16, QUIZ_OVERLAY_TOP, self.window_width - 32, panel_height)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=16)
        pygame.draw.rect(self.screen, BORDER, panel, width=1, border_radius=16)
        accent_bar = pygame.Rect(panel.x + 12, panel.y + 5, panel.width - 24, 4)
        pygame.draw.rect(self.screen, ACCENT, accent_bar, border_radius=2)

        header_font = get_korean_font(20)
        question_label = render_text(header_font, self.localization.get_text("question"), WHITE)
        self.screen.blit(question_label, (panel.x + 18, panel.y + 15))

        score_rect = pygame.Rect(panel.right - 170, panel.y + 10, 152, 28)
        pygame.draw.rect(self.screen, PANEL_SELECTED, score_rect, border_radius=9)
        score_font = get_korean_font(16)
        score_text = render_text(score_font, f"{self.localization.get_text('score')}: {self.score}", ACCENT)
        self.screen.blit(score_text, score_text.get_rect(center=score_rect.center))

        question_font = get_korean_font(max(20, min(26, self.window_width // 32)))
        answer_font = get_korean_font(max(16, min(20, self.window_width // 45)))
        y = panel.y + 48
        for line in question_lines:
            line_surface = render_text(question_font, line, WHITE)
            self.screen.blit(line_surface, (panel.x + 18, y))
            y += question_font.get_linesize()
        y += 10

        for lines, row_height in zip(answer_lines, answer_heights):
            row = pygame.Rect(panel.x + 16, y, panel.width - 32, row_height)
            pygame.draw.rect(self.screen, PANEL_SELECTED, row, border_radius=10)
            line_height = answer_font.get_linesize()
            text_y = row.centery - len(lines) * line_height // 2
            for line in lines:
                answer_text = render_text(answer_font, line, WHITE)
                self.screen.blit(answer_text, (row.x + 12, text_y))
                text_y += line_height
            y += row_height + 6

    def _draw_quiz_completed(self):
        panel, restart_rect, menu_rect = self._get_end_screen_layout()
        self._draw_panel(panel)

        icon_center = (panel.centerx, panel.y + 52)
        pygame.draw.circle(self.screen, (36, 91, 72), icon_center, 22)
        pygame.draw.lines(self.screen, ACCENT, False, (
            (icon_center[0] - 10, icon_center[1]),
            (icon_center[0] - 3, icon_center[1] + 7),
            (icon_center[0] + 11, icon_center[1] - 8)
        ), 4)

        title_font = get_korean_font(42)
        title = render_text(title_font, self.localization.get_text("quiz_won_title"), ACCENT)
        self.screen.blit(title, title.get_rect(center=(panel.centerx, panel.y + 96)))
        self._draw_wrapped_text(
            self.localization.get_text("quiz_won_message"),
            get_korean_font(24),
            WHITE,
            (panel.centerx, panel.y + 155),
            panel.width - 64
        )
        self._draw_final_score(panel)
        self._draw_end_screen_buttons(restart_rect, menu_rect)

    def _draw_game_over(self):
        panel, restart_rect, menu_rect = self._get_end_screen_layout()
        self._draw_panel(panel)

        icon_center = (panel.centerx, panel.y + 52)
        pygame.draw.circle(self.screen, (88, 42, 52), icon_center, 22)
        pygame.draw.line(self.screen, APPLE_RED,
                         (icon_center[0] - 8, icon_center[1] - 8),
                         (icon_center[0] + 8, icon_center[1] + 8), 4)
        pygame.draw.line(self.screen, APPLE_RED,
                         (icon_center[0] + 8, icon_center[1] - 8),
                         (icon_center[0] - 8, icon_center[1] + 8), 4)

        title_font = get_korean_font(48)
        title = render_text(title_font, self.localization.get_text("game_over"), APPLE_RED)
        self.screen.blit(title, title.get_rect(center=(panel.centerx, panel.y + 125)))
        self._draw_final_score(panel)
        self._draw_end_screen_buttons(restart_rect, menu_rect)

    def _draw_final_score(self, panel: pygame.Rect):
        if self.is_new_record:
            record_font = get_korean_font(20, bold=True)
            record_text = render_text(record_font, self.localization.get_text("new_record"), ACCENT)
            self.screen.blit(
                record_text,
                record_text.get_rect(center=(panel.centerx, panel.y + 184))
            )
        score_rect = pygame.Rect(panel.x + 32, panel.y + 212, panel.width - 64, 52)
        pygame.draw.rect(self.screen, PANEL_SELECTED, score_rect, border_radius=14)
        score_font = get_korean_font(26)
        score_text = render_text(
            score_font, f"{self.localization.get_text('final_score')}: {self.score}", WHITE
        )
        self.screen.blit(score_text, score_text.get_rect(center=score_rect.center))

    def _draw_end_screen_buttons(self, restart_rect: pygame.Rect, menu_rect: pygame.Rect):
        self._draw_option(restart_rect, "R", self.localization.get_text("restart"), selected=True)
        self._draw_option(menu_rect, "M", self.localization.get_text("back_to_menu"))

    def run(self):
        """Запускает главный игровой цикл"""
        while self.running:
            self.handle_events()
            delta_time = self.clock.tick(TARGET_FPS) / 1000.0
            self.update(delta_time)
            self.draw()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
