# Elemental English

English arranged by the question each part answers, with one metal for each question. Letters, sounds and word parts are the raw ore at node 0.

```text
elemental_english/
├── 0_core/
│   ├── letters/
│   │   ├── vowels.txt
│   │   └── consonants.txt
│   ├── sounds/
│   │   ├── consonants.txt
│   │   └── vowels.txt
│   └── word_parts/
│       ├── leaf.txt
│       ├── prefix.txt
│       ├── root.txt
│       └── suffix.txt
├── 1_gold_WHO/
│   ├── names.txt
│   ├── person_nouns.txt
│   └── pronouns/
│       ├── subject.txt
│       ├── object.txt
│       └── possessive.txt
├── 2_nickel_WHAT/
│   ├── thing_nouns/
│   │   ├── concrete.txt
│   │   └── abstract.txt
│   ├── determiners.txt
│   ├── numbers.txt
│   └── adjectives.txt
├── 3_mercury_WHEN/
│   ├── tense/
│   │   ├── past.txt
│   │   ├── present.txt
│   │   └── future.txt
│   ├── time_words.txt
│   ├── time_links.txt
│   └── conditions.txt
├── 4_titanium_WHERE/
│   ├── place_nouns.txt
│   ├── position.txt
│   ├── direction.txt
│   └── place_words.txt
├── 5_silver_WHY/
│   ├── cause.txt
│   ├── result.txt
│   ├── purpose.txt
│   ├── contrast.txt
│   ├── relation.txt
│   └── arguments.txt
└── 6_tungsten_HOW/
    ├── verbs/
    │   ├── action.txt
    │   ├── being.txt
    │   └── helping.txt
    ├── manner.txt
    ├── joiners.txt
    ├── sentences/
    │   ├── statement.txt
    │   ├── question.txt
    │   ├── command.txt
    │   └── exclamation.txt
    └── punctuation.txt
```

| Folder | Value | Answers with |
| --- | --- | --- |
| [0_core](0_core) | Node 0: raw ore | Letters, sounds and word parts |
| [1_gold_WHO](1_gold_WHO) | Choice | Person |
| [2_nickel_WHAT](2_nickel_WHAT) | Instance | Thing |
| [3_mercury_WHEN](3_mercury_WHEN) | Condition | Time |
| [4_titanium_WHERE](4_titanium_WHERE) | Expectation | Place |
| [5_silver_WHY](5_silver_WHY) | Reason | Motive |
| [6_tungsten_HOW](6_tungsten_HOW) | Ruling | Action |

## Notes

- Every file has one entry per line. The lists are examples, not all of English.
- `y` is listed as a consonant, but it is sometimes a vowel, as in "my".
- `sounds/` lists 24 consonants and 20 vowels, using a standard British accent. Other accents have a different number.
- `5_silver_WHY/arguments.txt` holds five ways to answer an attack. Each follows one pattern: if (condition), who should or may act, because (reason), although (cost). "Should" and "may" are judgments, not facts.
- Some words belong in more than one folder. "To" is a direction in "go to town" and a purpose in "stop to rest".
- `english/` holds words arranged by word type. `sentence_sorter.py` reads that folder, not this one. `word_engine.py` and `word_class.py` read both, but only `root.txt` and `leaf.txt` in `word_parts/` from here.
- `word_parts/leaf.txt` holds words built from a root, one per line, written as their parts: `un- help -ful` is unhelpful. `python word_engine.py --tree help` draws them as a tree, and `word_garden.py` grows them. The words were checked against [WordNet](https://wordnet.princeton.edu/) (Princeton University) and chosen by how often they are used. Words that only look as if they have these parts, such as "shoulder" (should + er), were removed by hand.
