# Index

Every file in this repository, grouped by category and listed alphabetically within each group.

**Notation:** `category.file`, then `category.file.entry` for what a file defines. For example, `2.3.4` is category 2, file 3, entry 4.

## Tree

```text
Locked-chess-official.io/
├── 1  Documentation
│   ├── 1.1  EXCEPTION_EXPLAIN.md
│   ├── 1.2  Help_in_main().md
│   ├── 1.3  INDEX.md
│   └── 1.4  README.md
├── 2  Python package: locked_chess_game_module/
│   ├── 2.1  __init__.py
│   ├── 2.2  locked_chess_game_class.py
│   └── 2.3  locked_chess_game_module.py
└── 3  Programs
    └── 3.1  cube_quest.py
```

## 1 Documentation

| No. | File | Contents |
| --- | --- | --- |
| 1.1 | [EXCEPTION_EXPLAIN.md](EXCEPTION_EXPLAIN.md) | Exceptions the game can raise, and what each one means (English and Chinese) |
| 1.2 | [Help_in_main().md](Help_in_main%28%29.md) | English translations of the text in the `main()` window, and how to use its controls |
| 1.3 | [INDEX.md](INDEX.md) | This index |
| 1.4 | [README.md](README.md) | Variables, functions, JSON format, game rules and installation (English and Chinese) |

## 2 Python package

| No. | File | Contents |
| --- | --- | --- |
| 2.1 | [\_\_init\_\_.py](locked_chess_game_module/__init__.py) | Raises `ImportError` on Python versions below 3.8 |
| 2.2 | [locked_chess_game_class.py](locked_chess_game_module/locked_chess_game_class.py) | The game as a class, with state held on each instance |
| 2.3 | [locked_chess_game_module.py](locked_chess_game_module/locked_chess_game_module.py) | The game as functions, with state held in global variables |

### 2.2 locked_chess_game_class.py

| No. | Name | Kind | Purpose |
| --- | --- | --- | --- |
| 2.2.1 | `LockedChessClass` | class | Holds one game |
| 2.2.1.1 | `game_start()` | method | Start a new game |
| 2.2.1.2 | `legal_operation()` | method | Return the legal operations, or `'fail'` if there are none |
| 2.2.1.3 | `loads_game(x)` | method | Load a game from the JSON string `x` |
| 2.2.1.4 | `operation(x)` | method | Carry out operation `x` |
| 2.2.1.5 | `return_game()` | method | Return the game as a JSON string |
| 2.2.2 | `main()` | function | Play in a `tkinter` window |

### 2.3 locked_chess_game_module.py

| No. | Name | Kind | Purpose |
| --- | --- | --- | --- |
| 2.3.1 | `game_start()` | function | Start a new game |
| 2.3.2 | `legal_operation()` | function | Return the legal operations, or `'fail'` if there are none |
| 2.3.3 | `loads_game(x)` | function | Load a game from the JSON string `x` |
| 2.3.4 | `main()` | function | Play in a `tkinter` window |
| 2.3.5 | `operation(x)` | function | Carry out operation `x` |
| 2.3.6 | `return_game()` | function | Return the game as a JSON string |

## 3 Programs

| No. | File | Contents |
| --- | --- | --- |
| 3.1 | [cube_quest.py](cube_quest.py) | Generates linked chess positions, solves each through eight multiple-choice quests, and evolves the traits that solve them |

## A–Z

| Name | No. |
| --- | --- |
| `__init__.py` | 2.1 |
| `cube_quest.py` | 3.1 |
| `EXCEPTION_EXPLAIN.md` | 1.1 |
| `game_start()` | 2.2.1.1, 2.3.1 |
| `Help_in_main().md` | 1.2 |
| `INDEX.md` | 1.3 |
| `legal_operation()` | 2.2.1.2, 2.3.2 |
| `loads_game(x)` | 2.2.1.3, 2.3.3 |
| `locked_chess_game_class.py` | 2.2 |
| `locked_chess_game_module.py` | 2.3 |
| `LockedChessClass` | 2.2.1 |
| `main()` | 2.2.2, 2.3.4 |
| `operation(x)` | 2.2.1.4, 2.3.5 |
| `README.md` | 1.4 |
| `return_game()` | 2.2.1.5, 2.3.6 |
