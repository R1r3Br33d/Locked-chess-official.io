# Polarity

Is a sentence plus or minus, and which words flip it? `polarity.py` writes this page: `python polarity.py --page > POLARITY.md`

The sign is about grammar, not about good and bad. *He lost* is plus, and *He did not lose* is minus.

## Workflow

What the program does with a sentence, from start to end.

```mermaid
flowchart TD
    n1(["A sentence"]):::fact
    n2["Split it into clauses"]:::gate
    n3["Find the flips in each clause"]:::gate
    n4{"Is it a question?"}:::ask
    n5["Open"]:::result
    n6{"Is the count of flips even?"}:::ask
    n7["Plus"]:::result
    n8["Minus"]:::result
    n9{"Is the clause held by think or believe?"}:::ask
    n10["Multiply the two signs"]:::gate
    n11["Check the joining word, the tag and the partners"]:::gate
    n12["The sign of each clause, and why"]:::result
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 -->|yes| n5
    n4 -->|no| n6
    n6 -->|yes, or none| n7
    n6 -->|no| n8
    n7 --> n9
    n8 --> n9
    n9 -->|yes| n10
    n9 -->|no| n11
    n10 --> n11
    n11 --> n12
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef ask fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## Decision

How one clause gets its sign. The program follows this chart.

```mermaid
flowchart TD
    n1{"Is it a question?"}:::ask
    n2["Open: the answer gives the sign"]:::result
    n1 -->|yes| n2
    n3{"Does it have a flip?"}:::ask
    n4{"Is the count of flips even?"}:::ask
    n5["Plus: the flips cancel"]:::result
    n4 -->|yes| n5
    n6["Minus"]:::result
    n4 -->|no| n6
    n3 -->|yes| n4
    n7["Plus"]:::result
    n3 -->|no| n7
    n1 -->|no| n3
    classDef ask fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## Logic gates

Each flip is a NOT gate, so two flips in a row cancel. For two flips together that is an XOR gate: minus when exactly one is on. The first drawing is about one clause, and the second about the word that joins two.

```mermaid
flowchart LR
    n1(["first flip"]):::fact
    n2(["second flip"]):::fact
    n3{{"XOR"}}:::gate
    n1 --> n3
    n2 --> n3
    n4["clause is minus"]:::result
    n3 --> n4
    n5(["flip inside word"]):::fact
    n6{{"XOR"}}:::gate
    n3 --> n6
    n5 --> n6
    n7["meaning is turned"]:::result
    n6 --> n7
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

```mermaid
flowchart LR
    n1(["one side is minus"]):::fact
    n2(["other side is minus"]):::fact
    n3{{"XOR"}}:::gate
    n1 --> n3
    n2 --> n3
    n4["but fits"]:::result
    n3 --> n4
    n5{{"NOT"}}:::gate
    n3 --> n5
    n6["and fits"]:::result
    n5 --> n6
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## Shared flips

One flip over a pair can be written as two flips. The gates in each drawing agree in every case.

```mermaid
flowchart LR
    n1(["tea"]):::fact
    n2(["milk"]):::fact
    n3{{"OR"}}:::gate
    n1 --> n3
    n2 --> n3
    n4{{"NOT"}}:::gate
    n3 --> n4
    n5["no tea and no milk"]:::result
    n4 --> n5
    n6{{"NOT"}}:::gate
    n1 --> n6
    n7{{"NOT"}}:::gate
    n2 --> n7
    n8{{"AND"}}:::gate
    n6 --> n8
    n7 --> n8
    n9["the same thing"]:::result
    n8 --> n9
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

```mermaid
flowchart LR
    n1(["tea"]):::fact
    n2(["milk"]):::fact
    n3{{"AND"}}:::gate
    n1 --> n3
    n2 --> n3
    n4{{"NOT"}}:::gate
    n3 --> n4
    n5["tea or milk is missing"]:::result
    n4 --> n5
    n6{{"NOT"}}:::gate
    n1 --> n6
    n7{{"NOT"}}:::gate
    n2 --> n7
    n8{{"OR"}}:::gate
    n6 --> n8
    n7 --> n8
    n9["the same thing"]:::result
    n8 --> n9
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## Ruleset

| Rule | Words | What it does |
| --- | --- | --- |
| PLUS |  | A plain clause is +. It says that something is so. |
| FLIP | not, n't, never, no, nobody, nothing, nowhere, none, neither, nor | A NOT gate. Each one turns + into - and - into +. |
| ALMOST | hardly, scarcely, barely, rarely, seldom, few | These flip the grammar too, but they mean "almost not". |
| CANCEL |  | Count the flips in one clause. An even count is +, an odd count is -. |
| INSIDE | un-, in-, dis-, non-, -less, without | These flip one word or phrase, and leave the sign of the clause alone. |
| SHARE | not (A or B), not (A and B) | Not (A or B) means neither one. Not (A and B) means at least one is missing. |
| PASS | think, believe, suppose, expect, guess, imagine | A flip on these verbs passes into the clause they hold, and the two signs multiply. |
| TURN | but, although, though, whereas | These like opposite poles: + with -. And joins like with like. |
| TAG | isn't it? do you? | A tag checks a statement by taking the opposite sign. |
| PARTNER | any, ever, yet, at all; already, too | Any, ever, yet and at all go with a flip or a question. Already and too go with +. |
| OPEN | questions | A question has no sign until it is answered: yes is +, no is -. |
| SKIP | no doubt, no wonder, no matter, not only, nothing but | Fixed phrases. The flip word in them does not flip. |

## Examples

| Sentence | Signs | Flips |
| --- | --- | --- |
| The king is safe. | `+` | none |
| The king is not safe. | `-` | not |
| I don't think nobody came. | `-` and `-` | not, nobody |
| She is not unhappy. | `-` | not |
| Nobody never lies. | `+` | nobody, never |
| He hardly ever sleeps. | `-` | hardly |
| He left without his hat. | `+` | none |
| I don't want tea or milk. | `-` | not |
| The rook moved, but the king didn't. | `+` and `-` | not |
| You are ready, aren't you? | `+` and `-` | not |
| Did anyone call? | `?` | none |
| There is no doubt. | `+` | none |
