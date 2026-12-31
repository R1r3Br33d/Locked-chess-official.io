# Reasoning

Logic gates, and flowcharts of the rules the programs already use. `logic_gates.py` writes this page: `python logic_gates.py --page > REASONING.md`

Blue boxes are facts, yellow boxes are gates or questions, and green boxes are results.

## 1 The gates

A signal is on (true) or off (false).

| Gate | Answer | on, on | on, off | off, on | off, off |
| --- | --- | --- | --- | --- | --- |
| AND | On when both inputs are on | on | off | off | off |
| OR | On when at least one input is on | on | on | on | off |
| XOR | On when exactly one input is on | off | on | on | off |
| NAND | Off only when both inputs are on | off | on | on | on |
| NOR | On only when both inputs are off | off | off | off | on |
| IF | Off only when the first is on and the second is off | on | off | on | on |
| IFF | On when both inputs match | on | off | off | on |

NOT has one input, and is on when its input is off.

## 2 Mood

From `Furnace.mood` in `mood_furnace.py`. Light means under 440 g. Matched means two or more of the three elements share a row of the periodic table. Exactly one mood is on for any mix.

- **bright** = light AND matched
- **steady** = NOT light AND matched
- **tense** = light AND NOT matched
- **low** = NOT light AND NOT matched

```mermaid
flowchart LR
    n1(["light"]):::fact
    n2(["matched"]):::fact
    n3{{"AND"}}:::gate
    n1 --> n3
    n2 --> n3
    n4["bright"]:::result
    n3 --> n4
    n5{{"NOT"}}:::gate
    n1 --> n5
    n6{{"AND"}}:::gate
    n5 --> n6
    n2 --> n6
    n7["steady"]:::result
    n6 --> n7
    n8{{"NOT"}}:::gate
    n2 --> n8
    n9{{"AND"}}:::gate
    n1 --> n9
    n8 --> n9
    n10["tense"]:::result
    n9 --> n10
    n11{{"AND"}}:::gate
    n5 --> n11
    n8 --> n11
    n12["low"]:::result
    n11 --> n12
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 3 Genes and pairs

From `Purse.carried` and `Purse.bonded` in `cube_quest.py`. You carry a trait if you have learned it or crafted it. A pair bonds when you carry both of its traits.

- **pair is bonded** = ("first is learned" OR "first is crafted") AND ("second is learned" OR "second is crafted")

```mermaid
flowchart LR
    n1(["first is learned"]):::fact
    n2(["first is crafted"]):::fact
    n3{{"OR"}}:::gate
    n1 --> n3
    n2 --> n3
    n4(["second is learned"]):::fact
    n5(["second is crafted"]):::fact
    n6{{"OR"}}:::gate
    n4 --> n6
    n5 --> n6
    n7{{"AND"}}:::gate
    n3 --> n7
    n6 --> n7
    n8["pair is bonded"]:::result
    n7 --> n8
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 4 Pair power

From `use_pair` in `cube_quest.py`. A pair can remove one wrong option in each round.

- **pair removes an option** = ("pair is bonded" AND NOT "used this round") AND "pair sees wrong option"

```mermaid
flowchart LR
    n1(["pair is bonded"]):::fact
    n2(["used this round"]):::fact
    n3{{"NOT"}}:::gate
    n2 --> n3
    n4{{"AND"}}:::gate
    n1 --> n4
    n3 --> n4
    n5(["pair sees wrong option"]):::fact
    n6{{"AND"}}:::gate
    n4 --> n6
    n5 --> n6
    n7["pair removes an option"]:::result
    n6 --> n7
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 5 Does a move save the king?

From `Defence._problem` in `cube_quest.py`. A move has to end the attack without putting the king beside the other king.

- **move works** = NOT ("king moves" AND "lands beside black king") AND ("takes attacker" OR NOT "king is still in line")

```mermaid
flowchart LR
    n1(["king moves"]):::fact
    n2(["lands beside black king"]):::fact
    n3{{"AND"}}:::gate
    n1 --> n3
    n2 --> n3
    n4{{"NOT"}}:::gate
    n3 --> n4
    n5(["takes attacker"]):::fact
    n6(["king is still in line"]):::fact
    n7{{"NOT"}}:::gate
    n6 --> n7
    n8{{"OR"}}:::gate
    n5 --> n8
    n7 --> n8
    n9{{"AND"}}:::gate
    n4 --> n9
    n8 --> n9
    n10["move works"]:::result
    n9 --> n10
    classDef fact fill:#274b8f,stroke:#0b1f4a,color:#ffffff
    classDef gate fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 6 Which behavior is it?

From `Defence._classify` in `cube_quest.py`. Asked in this order, for a move that works. Guard is not here, because it comes before the attack.

```mermaid
flowchart TD
    n1{"Does it land on the attacker?"}:::ask
    n2["Capture"]:::result
    n1 -->|yes| n2
    n3{"Does the king move?"}:::ask
    n4["Evade"]:::result
    n3 -->|yes| n4
    n5{"Can the king take back on that square?"}:::ask
    n6["Shield"]:::result
    n5 -->|yes| n6
    n7["Sacrifice"]:::result
    n5 -->|no| n7
    n3 -->|no| n5
    n1 -->|no| n3
    classDef ask fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 7 How does an ending join a word?

From `add_suffix` in `word_engine.py`. These are the main spelling rules. The program has smaller ones too, for Latin endings and for words such as dryness and agreeable.

```mermaid
flowchart TD
    n1{"Is the word irregular?"}:::ask
    n2["Use the form learned by heart"]:::result
    n1 -->|yes| n2
    n3{"Does the ending start with a vowel or y?"}:::ask
    n4{"Is the word short, ending in one vowel and one consonant?"}:::ask
    n5["Double the last letter"]:::result
    n4 -->|yes| n5
    n6{"Does the word end in e?"}:::ask
    n7["Drop the e"]:::result
    n6 -->|yes| n7
    n8{"Does it end in a consonant and y, before an ending without i?"}:::ask
    n9["Change y to i"]:::result
    n8 -->|yes| n9
    n10["Just join them"]:::result
    n8 -->|no| n10
    n6 -->|no| n8
    n4 -->|no| n6
    n3 -->|yes| n4
    n11{"Does the word end in a consonant and y?"}:::ask
    n11 -->|yes| n9
    n11 -->|no| n10
    n3 -->|no| n11
    n1 -->|no| n3
    classDef ask fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

## 8 Does the ruling follow?

From `check` in `logic_gates.py`. How this program judges an argument, after looking at every case.

```mermaid
flowchart TD
    n1{"Is there a case where every reason is true?"}:::ask
    n2{"Is the ruling false in any of those cases?"}:::ask
    n3["It does not follow"]:::result
    n2 -->|yes| n3
    n4["It follows"]:::result
    n2 -->|no| n4
    n1 -->|yes| n2
    n5["The reasons contradict each other"]:::result
    n1 -->|no| n5
    classDef ask fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a
    classDef result fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```
