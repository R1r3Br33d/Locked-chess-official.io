# Word bonds

How words hold together in a sentence, and how two people hold a conversation. Built in [word_bonds.py](word_bonds.py).

- **Ionic bond:** one word gives and the other takes. In "the cat chases a mouse", *chases* gives *cat* and *mouse* a part to play.
- **Covalent bond:** two words share. *Small* and *mouse* are both about the same mouse.

The pulls and equations 1 to 3 come from chemistry. Matching each word class to an element is this project's own choice, so this is a model of English and not a law of nature. Counting how many words a verb holds is real grammar, called *valency*, a word that linguists borrowed from chemistry.

## The algorithm

```mermaid
flowchart TD
    a["Read a sentence"] --> b["Label each word with its class"]
    b --> c["Give each word its element and pull"]
    c --> d["Find the verb and count its hands"]
    d --> e["Put a word in each hand: ionic"]
    e --> f["Join describing words to what they describe: covalent"]
    f --> g{"Charge = 0?"}
    g -->|"yes"| h["The sentence is complete"]
    g -->|"above 0"| i["A word is missing"]
    g -->|"below 0"| j["There is a word too many"]
```

## The equations

**1. Gap.** How unevenly two words pull. *P* is the pull of a word.

```math
g = \left| P_1 - P_2 \right|
```

**2. Give.** How ionic the bond is, from 0 to 1. This is Pauling's equation.

```math
I = 1 - e^{-g^2 / 4}
```

**3. Share.** How covalent the bond is. Give and share always add up to 1.

```math
C = 1 - I = e^{-g^2 / 4}
```

**4. Charge.** *H* is the number of hands the verb has, and *w* is the number of words it holds.

```math
Q = H - w \qquad Q = 0 \text{ when the sentence is complete}
```

**5. Talk.** *A* and *B* are the words with meaning that two people use. Shared words count once.

```math
T = \frac{\left| A \cap B \right|}{\left| A \cup B \right|}
```

A gap under 0.4 is covalent. From 0.4 to 1.7 it is polar covalent: shared, but not evenly. Over 1.7 it is ionic.

## The elements

| Word class | Element | Pull | Why |
| --- | --- | --- | --- |
| Noun | F fluorine | 3.98 | Pulls hardest: every verb needs one |
| Pronoun | Cl chlorine | 3.16 | Stands in for a noun, from fluorine's family |
| Determiner | N nitrogen | 3.04 | Shares a noun: which one, how many |
| Adjective | C carbon | 2.55 | Shares a noun: what it is like |
| Adverb | Si silicon | 1.90 | Shares a verb or an adjective |
| Preposition | Li lithium | 0.98 | Gives one noun a place or a time |
| Interjection | Ne neon | none | Bonds with nothing: hello, wow |
| Verb with 1 hand | Na sodium | 0.93 | sleep |
| Verb with 2 hands | Mg magnesium | 1.31 | chase |
| Verb with 3 hands | Sc scandium | 1.36 | give |

A conjunction has no element. It is a [junction](#junctions).

## Worked example

The cat chases a small mouse.

| Bond | Gap | Give | Share | Kind |
| --- | --- | --- | --- | --- |
| chases + cat | 3.98 - 1.31 = 2.67 | 83% | 17% | ionic |
| chases + mouse | 3.98 - 1.31 = 2.67 | 83% | 17% | ionic |
| the + cat | 3.98 - 3.04 = 0.94 | 20% | 80% | polar covalent |
| a + mouse | 3.98 - 3.04 = 0.94 | 20% | 80% | polar covalent |
| small + mouse | 3.98 - 2.55 = 1.43 | 40% | 60% | polar covalent |

*Chases* has 2 hands and holds 2 words, so the charge is 2 - 2 = 0 and the sentence is complete. Its formula is MgF2.

| Sentence | Charge | Formula |
| --- | --- | --- |
| She sleeps. | 0, complete | NaCl, the same as table salt |
| She gives him a book. | 0, complete | ScCl2F |
| The cat chases. | +1, a word is missing | MgF |
| He sleeps the book. | -1, a word too many | NaClF |

## Junctions

A junction is a joining word. It has two sides and gives one instruction. "This side" is the one after the joining word, so in "we won because she helped him", *because* says that her help is the cause of the win.

```mermaid
flowchart TD
    a["Find a joining word"] --> b["Read this side and the other side"]
    b --> c{"Is a side empty?"}
    c -->|"yes"| d["Add 1 to the charge for each empty side"]
    c -->|"no"| e{"Which word is it?"}
    e -->|"and, nor, or, but, yet"| f["Both sides must be the same kind"]
    e -->|"any other"| g["Both sides need a verb"]
    f --> h["Do what the junction instructs"]
    g --> h
    d --> i["Full stop: add up the total charge"]
    h --> i
```

| Junction | Words | Instruction |
| --- | --- | --- |
| JOIN | and | take both sides |
| JOIN | nor | take neither side |
| CHOOSE | or | pick a side |
| TURN | but, yet | take both sides, though this side goes against the other |
| TURN | although, though, whereas | take both sides, though this side goes against the other |
| REASON | because, since, as | this side is the cause of the other |
| RESULT | so | this side is the result of the other |
| CONDITION | if, provided | when this side is true, so is the other |
| CONDITION | unless | when this side is not true, the other is |
| TIME | when, while | both sides happen together |
| TIME | after, once | this side happens first |
| TIME | before | this side happens second |
| TIME | until | the other side stops when this side starts |
| HOLD | that, whether | this whole side fills a hand of the verb before it |

### The ruleset

1. Find the joining word and read its two sides.
2. An empty side adds 1 to the charge.
3. *And, nor, or, but* and *yet* join like with like: a thing with a thing, a verb with a verb.
4. The others need a verb on both sides.
5. Do what the junction instructs.
6. A full stop closes every junction. The total charge should then be 0.

**Total charge:** add the charge of every verb to the number of empty sides. A missing word and an extra word are counted apart, so that one can't hide the other.

```math
\text{total} = \sum_{\text{verbs}} (\text{hands} - \text{words held}) + \text{empty sides}
```

| Sentence | Junction | Total |
| --- | --- | --- |
| If you leave, I will cry. | CONDITION | 0, complete |
| Tea or coffee? | CHOOSE | 0, complete |
| We won because. | REASON, this side is empty | 1 missing |
| I like tea and quickly. | JOIN, a thing and a manner | 0, but marked "check it" |

## Two people talking

A question opens a place, which is a charge of +1. An answer of the right kind fills it.

| A says | B says | Charge |
| --- | --- | --- |
| Where is the cat? | In the garden. | 0, answered |
| Where is the cat? | I like cheese. | +1, still open |

## Limits

- It works best on short, plain sentences.
- Words outside the lists in [english/](english/README.md) are guesses, marked with a question mark.
- Many joining words have more than one meaning. *Since* and *as* can be about time, and *while* can mean *although*. Each word gets its most usual instruction here.
- It checks that the parts fit, not that the sentence makes sense or that an answer is true.
