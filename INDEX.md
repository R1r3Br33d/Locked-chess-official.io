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
│   ├── 1.4  PERIODIC_TABLE.md
│   ├── 1.5  POLARITY.md
│   ├── 1.6  README.md
│   ├── 1.7  REASONING.md
│   ├── 1.8  trees.html
│   ├── 1.9  TREES.md
│   └── 1.10 WORD_BONDS.md
├── 2  Python package: locked_chess_game_module/
│   ├── 2.1  __init__.py
│   ├── 2.2  locked_chess_game_class.py
│   └── 2.3  locked_chess_game_module.py
├── 3  Programs
│   ├── 3.1  Casper.corpus.go
│   ├── 3.2  chess_pillars.py
│   ├── 3.3  cube_quest.py
│   ├── 3.4  dna_ladder.py
│   ├── 3.5  inquiry_board.py
│   ├── 3.6  it_function.js
│   ├── 3.7  it_function.py
│   ├── 3.8  letter_faces.py
│   ├── 3.9  logic_gates.py
│   ├── 3.10 merkle_tree.py
│   ├── 3.11 mood_furnace.py
│   ├── 3.12 operations.py
│   ├── 3.13 point_of_view.py
│   ├── 3.14 polarity.py
│   ├── 3.15 rawling_mates.py
│   ├── 3.16 sentence_sorter.py
│   ├── 3.17 string_define.py
│   ├── 3.18 switchboard.py
│   ├── 3.19 tree_page.py
│   ├── 3.20 word_bonds.py
│   ├── 3.21 word_class.py
│   ├── 3.22 word_engine.py
│   └── 3.23 word_garden.py
├── 4  English word types: english/
│   ├── 4.1  adjectives/
│   ├── 4.2  adverbs/
│   ├── 4.3  conjunctions/
│   ├── 4.4  determiners/
│   ├── 4.5  interjections/
│   ├── 4.6  nouns/
│   ├── 4.7  prepositions/
│   ├── 4.8  pronouns/
│   ├── 4.9  verbs/
│   └── 4.10  README.md
├── 5  Elemental English: elemental_english/
│   ├── 5.1  0_core/
│   ├── 5.2  1_gold_WHO/
│   ├── 5.3  2_nickel_WHAT/
│   ├── 5.4  3_mercury_WHEN/
│   ├── 5.5  4_titanium_WHERE/
│   ├── 5.6  5_silver_WHY/
│   ├── 5.7  6_tungsten_HOW/
│   └── 5.8  README.md
├── 6  Data
│   ├── 6.1  elements.csv
│   ├── 6.2  fonts/
│   └── 6.3  it_words.js
└── 7  Atomic May chat app: atomic-may/
    ├── 7.1  .gitignore
    ├── 7.2  assets/
    ├── 7.3  engine/
    ├── 7.4  index.html
    ├── 7.5  main.js
    ├── 7.6  mini-wiki-gpt/
    ├── 7.7  package.json
    ├── 7.8  preload.js
    └── 7.9  README.md
```

## 1 Documentation

| No. | File | Contents |
| --- | --- | --- |
| 1.1 | [EXCEPTION_EXPLAIN.md](EXCEPTION_EXPLAIN.md) | Exceptions the game can raise, and what each one means (English and Chinese) |
| 1.2 | [Help_in_main().md](Help_in_main%28%29.md) | English translations of the text in the `main()` window, and how to use its controls |
| 1.3 | [INDEX.md](INDEX.md) | This index |
| 1.4 | [PERIODIC_TABLE.md](PERIODIC_TABLE.md) | All 118 elements at one unit each: weight in metric steps, and place on the cube |
| 1.5 | [POLARITY.md](POLARITY.md) | Plus and minus in a sentence: the workflow, the decision chart, the logic gates, the ruleset and examples |
| 1.6 | [README.md](README.md) | Variables, functions, JSON format, game rules and installation (English and Chinese) |
| 1.7 | [REASONING.md](REASONING.md) | The logic gates, and flowcharts of seven rules the programs use; `logic_gates.py` writes it |
| 1.8 | [trees.html](trees.html) | Every Mermaid diagram on one web page: a web of six clusters, a search, zoom and six fonts. It also wires the letters A to Z to a sentence you type. Open it in a browser |
| 1.9 | [TREES.md](TREES.md) | The whole cube system as Mermaid trees: cube, 54 rules, grammar, quests, genes, commands, elements and files |
| 1.10 | [WORD_BONDS.md](WORD_BONDS.md) | How words bond like atoms: the algorithm, the equations, the element of each word class, the junction ruleset for joining words, and worked examples |

## 2 Python package

| No. | File | Contents |
| --- | --- | --- |
| 2.1 | [\_\_init\_\_.py](locked_chess_game_module/__init__.py) | Raises `ImportError` on Python versions below 3.9 |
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
| 3.1 | [Casper.corpus.go](Casper.corpus.go) | Programs each of Casper's agents (chat, code, math, write, and model, which learns all four) by writing the lessons it trains on; adds your own text files, `-agent` picks one, `-show` prints some, and `-mix` blends them into a dataset he already has |
| 3.2 | [chess_pillars.py](chess_pillars.py) | Stacks the chess pieces of the cube in nine pillars of three, with the points and squares of each |
| 3.3 | [cube_quest.py](cube_quest.py) | Generates linked chess positions, solves each through eight multiple-choice quests, evolves the traits that solve them, and rewards players with ores, trait coins, trait levels and a genotype of genes on paired-trait chromosomes that can be learned, altered or crossed, with a compass for the next step and `--distribution` for what the purse holds; `--crane` lifts the questions you have missed; `--blocks` adds rounds on five ways to face an attack, including guarding before it comes |
| 3.4 | [dna_ladder.py](dna_ladder.py) | Builds a DNA ladder from a word or from DNA letters, rung by rung; `--parents` shows how a mother (XX) and a father (XY) each give one, `--trait` works out a gene on the X, and `--line` follows the maternal and paternal lines back |
| 3.5 | [inquiry_board.py](inquiry_board.py) | Designs a small LED circuit and assembles it through ten task cards, each asking who, what, when, where, why or how, and pays ore for right first answers |
| 3.6 | [it_function.js](it_function.js) | The 26 letters again, for `trees.html`. It follows `it_function.py` step for step, so change both together |
| 3.7 | [it_function.py](it_function.py) | Twenty-six functions, A to Z, that you wire together: each does one thing to a sentence and passes it on, such as `"F > Q"` to flip it and then ask it. `--table` lists the letters, `--wires` shows which fit, `--chart` draws a wiring |
| 3.8 | [letter_faces.py](letter_faces.py) | Spells words on the 26 outside pieces of the cube, one letter and number to a piece, and reads tags such as `c7 r8` back into words |
| 3.9 | [logic_gates.py](logic_gates.py) | Turns a thought in plain words into logic gates, a truth table and a flowchart, and checks whether reasons lead to a ruling |
| 3.10 | [merkle_tree.py](merkle_tree.py) | Joins fingerprints into one root, as a Merkle tree, and proves one leaf is in it; `--seal` and `--check` show which programs and word lists have changed |
| 3.11 | [mood_furnace.py](mood_furnace.py) | Smelts three elements through a wired circuit into a mood, an emotion and a mood coin; `--road` travels to a chosen emotion by path, trail and road, `--timer` fills a set by the clock, `--lithium` does it at double speed, and `--craft` turns full sets into blobs and lithium; `--year` shares a year out among the elements |
| 3.12 | [operations.py](operations.py) | Works out + * % / - step by step, as operation, procedure, action and task, with up to 18 decimals, pi, and metric steps from milli to atto; its five word tasks pay tungsten |
| 3.13 | [point_of_view.py](point_of_view.py) | Names the point of view of a sentence (1st, 2nd or 3rd person) and retells it from the others, with matching pronouns and verbs; `--table` shows every pronoun and `--rules` how it is done |
| 3.14 | [polarity.py](polarity.py) | Says whether each clause of a sentence is plus or minus, which words flip it and why. `--rules` lists the ruleset, `--chart` draws the gates, and `--page` writes `POLARITY.md` |
| 3.15 | [rawling_mates.py](rawling_mates.py) | Pairs flakes of ore, from .001 to .999 or finer, with the mate that makes 1 whole ore, with an abacus to show how; `--sift` sorts flakes by size on a sift screen, and `--crane` lifts the sizes you have missed |
| 3.16 | [sentence_sorter.py](sentence_sorter.py) | Labels each word's type and sorts a sentence into who, what, when, where, why and how |
| 3.17 | [string_define.py](string_define.py) | Says what any string is, from a character up to a text, with its length, parts, classes, junctions and charge; `word = meaning` saves your own definition, split into its kind and what sets it apart, and spots one that leads back to itself; `--rules` shows the ladder |
| 3.18 | [switchboard.py](switchboard.py) | Wires every program together: starts any of them from one board, with one purse, and shows what each has waiting; `--wires` lists what flows between them |
| 3.19 | [tree_page.py](tree_page.py) | Collects every Mermaid diagram into `trees.html` and writes `it_words.js`; `--check` says whether both are up to date |
| 3.20 | [word_bonds.py](word_bonds.py) | Bonds the words of a sentence as ionic (one gives, one takes) or covalent (both share), and checks that the sentence is complete; `--talk` does the same for two people, and `--junctions` shows what each joining word instructs |
| 3.21 | [word_class.py](word_class.py) | Names the class of any word, such as noun or verb, and sets a quiz on all nine; `--crane` lifts the classes you have missed |
| 3.22 | [word_engine.py](word_engine.py) | Builds words from a prefix, a root and a suffix with the spelling changes between them, and takes words apart; `--tree` draws a word's roots, trunk, branches, twigs, leaves and veins |
| 3.23 | [word_garden.py](word_garden.py) | Grows those word trees leaf by leaf, spending the ore in the purse; a full tree drops a trait coin |

## 4 English word types

Each folder holds plain word lists, one word per line.

| No. | Folder or file | Contents |
| --- | --- | --- |
| 4.1 | [adjectives/](english/adjectives) | [age](english/adjectives/age.txt), [color](english/adjectives/color.txt), [feeling](english/adjectives/feeling.txt), [material](english/adjectives/material.txt), [quality](english/adjectives/quality.txt), [shape](english/adjectives/shape.txt), [size](english/adjectives/size.txt) |
| 4.2 | [adverbs/](english/adverbs) | [degree](english/adverbs/degree.txt), [frequency](english/adverbs/frequency.txt), [manner](english/adverbs/manner.txt), [place](english/adverbs/place.txt), [question](english/adverbs/question.txt), [time](english/adverbs/time.txt) |
| 4.3 | [conjunctions/](english/conjunctions) | [cause](english/conjunctions/cause.txt), [condition](english/conjunctions/condition.txt), [contrast](english/conjunctions/contrast.txt), [joining](english/conjunctions/joining.txt), [time](english/conjunctions/time.txt) |
| 4.4 | [determiners/](english/determiners) | [articles](english/determiners/articles.txt), [demonstratives](english/determiners/demonstratives.txt), [numbers](english/determiners/numbers.txt), [possessives](english/determiners/possessives.txt), [quantifiers](english/determiners/quantifiers.txt) |
| 4.5 | [interjections/](english/interjections) | [feeling](english/interjections/feeling.txt), [greeting](english/interjections/greeting.txt), [response](english/interjections/response.txt) |
| 4.6 | [nouns/](english/nouns) | [ideas](english/nouns/ideas.txt), [people](english/nouns/people.txt), [places](english/nouns/places.txt), [quests](english/nouns/quests.txt), [things](english/nouns/things.txt), [times](english/nouns/times.txt) |
| 4.7 | [prepositions/](english/prepositions) | [direction](english/prepositions/direction.txt), [place](english/prepositions/place.txt), [relation](english/prepositions/relation.txt), [time](english/prepositions/time.txt) |
| 4.8 | [pronouns/](english/pronouns) | [demonstrative](english/pronouns/demonstrative.txt), [indefinite](english/pronouns/indefinite.txt), [object](english/pronouns/object.txt), [possessive](english/pronouns/possessive.txt), [question](english/pronouns/question.txt), [reflexive](english/pronouns/reflexive.txt), [subject](english/pronouns/subject.txt) |
| 4.9 | [verbs/](english/verbs) | [action](english/verbs/action.txt), [being](english/verbs/being.txt), [helping](english/verbs/helping.txt), [movement](english/verbs/movement.txt), [sensing](english/verbs/sensing.txt), [speaking](english/verbs/speaking.txt), [thinking](english/verbs/thinking.txt) |
| 4.10 | [README.md](english/README.md) | What each word type does, and which question it answers |

## 5 Elemental English

The same language arranged by the question each part answers.

| No. | Folder or file | Contents |
| --- | --- | --- |
| 5.1 | [0_core/](elemental_english/0_core) | [letters/vowels](elemental_english/0_core/letters/vowels.txt), [letters/consonants](elemental_english/0_core/letters/consonants.txt), [sounds/consonants](elemental_english/0_core/sounds/consonants.txt), [sounds/vowels](elemental_english/0_core/sounds/vowels.txt), [word_parts/leaf](elemental_english/0_core/word_parts/leaf.txt), [word_parts/prefix](elemental_english/0_core/word_parts/prefix.txt), [word_parts/root](elemental_english/0_core/word_parts/root.txt), [word_parts/suffix](elemental_english/0_core/word_parts/suffix.txt) |
| 5.2 | [1_gold_WHO/](elemental_english/1_gold_WHO) | [names](elemental_english/1_gold_WHO/names.txt), [person_nouns](elemental_english/1_gold_WHO/person_nouns.txt), [pronouns/subject](elemental_english/1_gold_WHO/pronouns/subject.txt), [pronouns/object](elemental_english/1_gold_WHO/pronouns/object.txt), [pronouns/possessive](elemental_english/1_gold_WHO/pronouns/possessive.txt) |
| 5.3 | [2_nickel_WHAT/](elemental_english/2_nickel_WHAT) | [thing_nouns/concrete](elemental_english/2_nickel_WHAT/thing_nouns/concrete.txt), [thing_nouns/abstract](elemental_english/2_nickel_WHAT/thing_nouns/abstract.txt), [determiners](elemental_english/2_nickel_WHAT/determiners.txt), [numbers](elemental_english/2_nickel_WHAT/numbers.txt), [adjectives](elemental_english/2_nickel_WHAT/adjectives.txt) |
| 5.4 | [3_mercury_WHEN/](elemental_english/3_mercury_WHEN) | [tense/past](elemental_english/3_mercury_WHEN/tense/past.txt), [tense/present](elemental_english/3_mercury_WHEN/tense/present.txt), [tense/future](elemental_english/3_mercury_WHEN/tense/future.txt), [time_words](elemental_english/3_mercury_WHEN/time_words.txt), [time_links](elemental_english/3_mercury_WHEN/time_links.txt), [conditions](elemental_english/3_mercury_WHEN/conditions.txt) |
| 5.5 | [4_titanium_WHERE/](elemental_english/4_titanium_WHERE) | [place_nouns](elemental_english/4_titanium_WHERE/place_nouns.txt), [position](elemental_english/4_titanium_WHERE/position.txt), [direction](elemental_english/4_titanium_WHERE/direction.txt), [place_words](elemental_english/4_titanium_WHERE/place_words.txt) |
| 5.6 | [5_silver_WHY/](elemental_english/5_silver_WHY) | [cause](elemental_english/5_silver_WHY/cause.txt), [result](elemental_english/5_silver_WHY/result.txt), [purpose](elemental_english/5_silver_WHY/purpose.txt), [contrast](elemental_english/5_silver_WHY/contrast.txt), [relation](elemental_english/5_silver_WHY/relation.txt), [arguments](elemental_english/5_silver_WHY/arguments.txt) |
| 5.7 | [6_tungsten_HOW/](elemental_english/6_tungsten_HOW) | [verbs/action](elemental_english/6_tungsten_HOW/verbs/action.txt), [verbs/being](elemental_english/6_tungsten_HOW/verbs/being.txt), [verbs/helping](elemental_english/6_tungsten_HOW/verbs/helping.txt), [manner](elemental_english/6_tungsten_HOW/manner.txt), [joiners](elemental_english/6_tungsten_HOW/joiners.txt), [sentences/statement](elemental_english/6_tungsten_HOW/sentences/statement.txt), [sentences/question](elemental_english/6_tungsten_HOW/sentences/question.txt), [sentences/command](elemental_english/6_tungsten_HOW/sentences/command.txt), [sentences/exclamation](elemental_english/6_tungsten_HOW/sentences/exclamation.txt), [punctuation](elemental_english/6_tungsten_HOW/punctuation.txt) |
| 5.8 | [README.md](elemental_english/README.md) | The full tree, and notes on the lists |

## 6 Data

| No. | File | Contents |
| --- | --- | --- |
| 6.1 | [elements.csv](elements.csv) | The periodic table as a spreadsheet file; `inquiry_board.py`, `mood_furnace.py`, `operations.py` and Atomic May read it |
| 6.2 | [fonts/](fonts) | The font pack: six open fonts, one for each face of the cube, that `trees.html` uses; [README.md](fonts/README.md) shows how to use them elsewhere |
| 6.3 | [it_words.js](it_words.js) | The word lists and rules that `it_function.js` needs. `tree_page.py` writes it from the Python programs |

## 7 Atomic May

A desktop chat app built with Electron.

| No. | File | Contents |
| --- | --- | --- |
| 7.1 | [.gitignore](atomic-may/.gitignore) | Keeps installed packages and builds out of the repository |
| 7.2 | [assets/icon.ico](atomic-may/assets/icon.ico) | The app icon |
| 7.3 | [engine/](atomic-may/engine) | The rules behind each reply, listed below |
| 7.4 | [index.html](atomic-may/index.html) | The window |
| 7.5 | [main.js](atomic-may/main.js) | Starts the app and builds each reply |
| 7.6 | [mini-wiki-gpt/](atomic-may/mini-wiki-gpt) | A very small language model that learns from Wikipedia, listed below |
| 7.7 | [package.json](atomic-may/package.json) | Name, commands and build settings |
| 7.8 | [preload.js](atomic-may/preload.js) | Connects the window to `main.js` |
| 7.9 | [README.md](atomic-may/README.md) | How to run it, what to ask, and known issues |

### 7.3 engine/

| No. | File | Contents |
| --- | --- | --- |
| 7.3.1 | [cube-knowledge.js](atomic-may/engine/cube-knowledge.js) | Answers questions about elements, cube places and sums |
| 7.3.2 | [flower-gate-engine.js](atomic-may/engine/flower-gate-engine.js) | Decides whether to react, and remembers each person |
| 7.3.3 | [ledger-tree.js](atomic-may/engine/ledger-tree.js) | Keeps the signed Merkle tree of the ledger |
| 7.3.4 | [map-word-groups.js](atomic-may/engine/map-word-groups.js) | Word groups for each root |
| 7.3.5 | [memory-etcher.js](atomic-may/engine/memory-etcher.js) | Seals messages in a signed ledger and awards XP |
| 7.3.6 | [merkle-tree.js](atomic-may/engine/merkle-tree.js) | Joins fingerprints into one root and proves a leaf, like `merkle_tree.py` |
| 7.3.7 | [prompt-theory-foresight.js](atomic-may/engine/prompt-theory-foresight.js) | Scores the three reply routes |
| 7.3.8 | [psfs-core.js](atomic-may/engine/psfs-core.js) | Creates the vault and saves messages |
| 7.3.9 | [reaction-trigger-gate.js](atomic-may/engine/reaction-trigger-gate.js) | The rules for reacting |
| 7.3.10 | [subconscious-monologue.js](atomic-may/engine/subconscious-monologue.js) | Chooses the phrases for a reply |
| 7.3.11 | [trait-tree-registry.js](atomic-may/engine/trait-tree-registry.js) | The five roots and twelve traits |
| 7.3.12 | [verify-ledger.js](atomic-may/engine/verify-ledger.js) | Checks the ledger against its signed tree |
| 7.3.13 | [wiki-corpus-ingestor.js](atomic-may/engine/wiki-corpus-ingestor.js) | Loads and searches Wikipedia archives |

### 7.6 mini-wiki-gpt/

| No. | File | Contents |
| --- | --- | --- |
| 7.6.1 | [.gitignore](atomic-may/mini-wiki-gpt/.gitignore) | Keeps trained models and Wikipedia files out of the repository |
| 7.6.2 | [equations/](atomic-may/mini-wiki-gpt/equations) | One picture and one equation for each part of the model: [1_letter](atomic-may/mini-wiki-gpt/equations/1_letter.md), [2_norm](atomic-may/mini-wiki-gpt/equations/2_norm.md), [3_head](atomic-may/mini-wiki-gpt/equations/3_head.md), [4_layer](atomic-may/mini-wiki-gpt/equations/4_layer.md), [5_chance](atomic-may/mini-wiki-gpt/equations/5_chance.md), [6_loss](atomic-may/mini-wiki-gpt/equations/6_loss.md), [7_step](atomic-may/mini-wiki-gpt/equations/7_step.md) |
| 7.6.3 | [model.js](atomic-may/mini-wiki-gpt/model.js) | The model: guesses the next letter, and works out how to guess better |
| 7.6.4 | [README.md](atomic-may/mini-wiki-gpt/README.md) | How to train it and write with it |
| 7.6.5 | [text.js](atomic-may/mini-wiki-gpt/text.js) | Reads articles and removes the wiki markup |
| 7.6.6 | [train.js](atomic-may/mini-wiki-gpt/train.js) | Teaches a model and saves the best one |
| 7.6.7 | [write.js](atomic-may/mini-wiki-gpt/write.js) | Writes with a saved model |

## A–Z

| Name | No. |
| --- | --- |
| `0_core/` | 5.1 |
| `1_gold_WHO/` | 5.2 |
| `2_nickel_WHAT/` | 5.3 |
| `3_mercury_WHEN/` | 5.4 |
| `4_titanium_WHERE/` | 5.5 |
| `5_silver_WHY/` | 5.6 |
| `6_tungsten_HOW/` | 5.7 |
| `adjectives/` | 4.1 |
| `adverbs/` | 4.2 |
| `assets/` | 7.2 |
| `Casper.corpus.go` | 3.1 |
| `chess_pillars.py` | 3.2 |
| `conjunctions/` | 4.3 |
| `cube-knowledge.js` | 7.3.1 |
| `cube_quest.py` | 3.3 |
| `determiners/` | 4.4 |
| `dna_ladder.py` | 3.4 |
| `elements.csv` | 6.1 |
| `engine/` | 7.3 |
| `equations/` | 7.6.2 |
| `EXCEPTION_EXPLAIN.md` | 1.1 |
| `flower-gate-engine.js` | 7.3.2 |
| `fonts/` | 6.2 |
| `game_start()` | 2.2.1.1, 2.3.1 |
| `.gitignore` | 7.1, 7.6.1 |
| `Help_in_main().md` | 1.2 |
| `index.html` | 7.4 |
| `INDEX.md` | 1.3 |
| `__init__.py` | 2.1 |
| `inquiry_board.py` | 3.5 |
| `interjections/` | 4.5 |
| `it_function.js` | 3.6 |
| `it_function.py` | 3.7 |
| `it_words.js` | 6.3 |
| `ledger-tree.js` | 7.3.3 |
| `legal_operation()` | 2.2.1.2, 2.3.2 |
| `letter_faces.py` | 3.8 |
| `loads_game(x)` | 2.2.1.3, 2.3.3 |
| `locked_chess_game_class.py` | 2.2 |
| `locked_chess_game_module.py` | 2.3 |
| `LockedChessClass` | 2.2.1 |
| `logic_gates.py` | 3.9 |
| `main()` | 2.2.2, 2.3.4 |
| `main.js` | 7.5 |
| `map-word-groups.js` | 7.3.4 |
| `memory-etcher.js` | 7.3.5 |
| `merkle-tree.js` | 7.3.6 |
| `merkle_tree.py` | 3.10 |
| `mini-wiki-gpt/` | 7.6 |
| `model.js` | 7.6.3 |
| `mood_furnace.py` | 3.11 |
| `nouns/` | 4.6 |
| `operation(x)` | 2.2.1.4, 2.3.5 |
| `operations.py` | 3.12 |
| `package.json` | 7.7 |
| `PERIODIC_TABLE.md` | 1.4 |
| `point_of_view.py` | 3.13 |
| `POLARITY.md` | 1.5 |
| `polarity.py` | 3.14 |
| `preload.js` | 7.8 |
| `prepositions/` | 4.7 |
| `prompt-theory-foresight.js` | 7.3.7 |
| `pronouns/` | 4.8 |
| `psfs-core.js` | 7.3.8 |
| `rawling_mates.py` | 3.15 |
| `reaction-trigger-gate.js` | 7.3.9 |
| `README.md` | 1.5, 4.10, 5.8, 7.6.4, 7.9 |
| `REASONING.md` | 1.7 |
| `return_game()` | 2.2.1.5, 2.3.6 |
| `sentence_sorter.py` | 3.16 |
| `string_define.py` | 3.17 |
| `subconscious-monologue.js` | 7.3.10 |
| `switchboard.py` | 3.18 |
| `text.js` | 7.6.5 |
| `train.js` | 7.6.6 |
| `trait-tree-registry.js` | 7.3.11 |
| `tree_page.py` | 3.19 |
| `trees.html` | 1.8 |
| `TREES.md` | 1.9 |
| `verbs/` | 4.9 |
| `verify-ledger.js` | 7.3.12 |
| `wiki-corpus-ingestor.js` | 7.3.13 |
| `word_bonds.py` | 3.20 |
| `WORD_BONDS.md` | 1.10 |
| `word_class.py` | 3.21 |
| `word_engine.py` | 3.22 |
| `word_garden.py` | 3.23 |
| `write.js` | 7.6.7 |
