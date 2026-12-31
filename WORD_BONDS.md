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

A conjunction has no element. It is the bridge between the two words it joins.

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

## Two people talking

A question opens a place, which is a charge of +1. An answer of the right kind fills it.

| A says | B says | Charge |
| --- | --- | --- |
| Where is the cat? | In the garden. | 0, answered |
| Where is the cat? | I like cheese. | +1, still open |

## Limits

- It works best on short, plain sentences.
- Words outside the lists in [english/](english/README.md) are guesses, marked with a question mark.
- It checks that the parts fit, not that the sentence makes sense or that an answer is true.
