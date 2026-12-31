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
├── 3  Programs
│   ├── 3.1  cube_quest.py
│   └── 3.2  sentence_sorter.py
└── 4  English word types: english/
    ├── 4.1  adjectives/
    ├── 4.2  adverbs/
    ├── 4.3  conjunctions/
    ├── 4.4  determiners/
    ├── 4.5  interjections/
    ├── 4.6  nouns/
    ├── 4.7  prepositions/
    ├── 4.8  pronouns/
    ├── 4.9  verbs/
    └── 4.10  README.md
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
| 3.1 | [cube_quest.py](cube_quest.py) | Generates linked chess positions, solves each through eight multiple-choice quests, evolves the traits that solve them, and rewards players with ores and trait coins |
| 3.2 | [sentence_sorter.py](sentence_sorter.py) | Labels each word's type and sorts a sentence into who, what, when, where, why and how |

## 4 English word types

Each folder holds plain word lists, one word per line.

| No. | Folder or file | Contents |
| --- | --- | --- |
| 4.1 | [adjectives/](english/adjectives) | [age](english/adjectives/age.txt), [color](english/adjectives/color.txt), [feeling](english/adjectives/feeling.txt), [material](english/adjectives/material.txt), [quality](english/adjectives/quality.txt), [shape](english/adjectives/shape.txt), [size](english/adjectives/size.txt) |
| 4.2 | [adverbs/](english/adverbs) | [degree](english/adverbs/degree.txt), [frequency](english/adverbs/frequency.txt), [manner](english/adverbs/manner.txt), [place](english/adverbs/place.txt), [question](english/adverbs/question.txt), [time](english/adverbs/time.txt) |
| 4.3 | [conjunctions/](english/conjunctions) | [cause](english/conjunctions/cause.txt), [condition](english/conjunctions/condition.txt), [contrast](english/conjunctions/contrast.txt), [joining](english/conjunctions/joining.txt), [time](english/conjunctions/time.txt) |
| 4.4 | [determiners/](english/determiners) | [articles](english/determiners/articles.txt), [demonstratives](english/determiners/demonstratives.txt), [numbers](english/determiners/numbers.txt), [possessives](english/determiners/possessives.txt), [quantifiers](english/determiners/quantifiers.txt) |
| 4.5 | [interjections/](english/interjections) | [feeling](english/interjections/feeling.txt), [greeting](english/interjections/greeting.txt), [response](english/interjections/response.txt) |
| 4.6 | [nouns/](english/nouns) | [people](english/nouns/people.txt), [places](english/nouns/places.txt), [quests](english/nouns/quests.txt), [things](english/nouns/things.txt), [times](english/nouns/times.txt) |
| 4.7 | [prepositions/](english/prepositions) | [direction](english/prepositions/direction.txt), [place](english/prepositions/place.txt), [relation](english/prepositions/relation.txt), [time](english/prepositions/time.txt) |
| 4.8 | [pronouns/](english/pronouns) | [demonstrative](english/pronouns/demonstrative.txt), [indefinite](english/pronouns/indefinite.txt), [object](english/pronouns/object.txt), [possessive](english/pronouns/possessive.txt), [question](english/pronouns/question.txt), [reflexive](english/pronouns/reflexive.txt), [subject](english/pronouns/subject.txt) |
| 4.9 | [verbs/](english/verbs) | [action](english/verbs/action.txt), [being](english/verbs/being.txt), [helping](english/verbs/helping.txt), [movement](english/verbs/movement.txt), [sensing](english/verbs/sensing.txt), [speaking](english/verbs/speaking.txt), [thinking](english/verbs/thinking.txt) |
| 4.10 | [README.md](english/README.md) | What each word type does, and which question it answers |

## A–Z

| Name | No. |
| --- | --- |
| `adjectives/` | 4.1 |
| `adverbs/` | 4.2 |
| `conjunctions/` | 4.3 |
| `cube_quest.py` | 3.1 |
| `determiners/` | 4.4 |
| `EXCEPTION_EXPLAIN.md` | 1.1 |
| `game_start()` | 2.2.1.1, 2.3.1 |
| `Help_in_main().md` | 1.2 |
| `INDEX.md` | 1.3 |
| `__init__.py` | 2.1 |
| `interjections/` | 4.5 |
| `legal_operation()` | 2.2.1.2, 2.3.2 |
| `loads_game(x)` | 2.2.1.3, 2.3.3 |
| `LockedChessClass` | 2.2.1 |
| `locked_chess_game_class.py` | 2.2 |
| `locked_chess_game_module.py` | 2.3 |
| `main()` | 2.2.2, 2.3.4 |
| `nouns/` | 4.6 |
| `operation(x)` | 2.2.1.4, 2.3.5 |
| `prepositions/` | 4.7 |
| `pronouns/` | 4.8 |
| `README.md` | 1.4, 4.10 |
| `return_game()` | 2.2.1.5, 2.3.6 |
| `sentence_sorter.py` | 3.2 |
| `verbs/` | 4.9 |
