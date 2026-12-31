# Trees

The whole cube system as Mermaid diagrams, which GitHub draws on this page. Each section says whether it is **built** in a program or only a **design**. The rules themselves are drawn as logic gates in [REASONING.md](REASONING.md).

- [1 Whole system](#1-whole-system)
- [2 Cube](#2-cube)
- [3 Mind: the 54 rules](#3-mind-the-54-rules)
- [4 Grammar](#4-grammar)
- [5 Splinter questions](#5-splinter-questions)
- [6 Quest circuit](#6-quest-circuit)
- [7 Five block behaviors](#7-five-block-behaviors)
- [8 Traits and genes](#8-traits-and-genes)
- [9 Ores, coins and levels](#9-ores-coins-and-levels)
- [10 Compass, cross and evolution](#10-compass-cross-and-evolution)
- [11 Commands](#11-commands)
- [12 Inquiry board](#12-inquiry-board)
- [13 Operations](#13-operations)
- [14 Atomic May](#14-atomic-may)
- [15 Mood Furnace](#15-mood-furnace)
- [16 Elements on the cube](#16-elements-on-the-cube)
- [17 Repository files](#17-repository-files)
- [18 English word types](#18-english-word-types)
- [19 Elemental English](#19-elemental-english)
- [20 Switchboard](#20-switchboard)
- [21 Merkle tree](#21-merkle-tree)
- [22 Casper corpus](#22-casper-corpus)

## 1 Whole system

Everything in one tree. Each branch is drawn in full below.

```mermaid
flowchart LR
    n1["Cube system"]:::core
    n2["Cube"]
    n1 --> n2
    n3["6 faces"]
    n2 --> n3
    n4["26 pieces"]
    n2 --> n4
    n5["3 time layers"]
    n2 --> n5
    n6["64 tags"]
    n2 --> n6
    n7["Letter faces: 26 letters"]
    n2 --> n7
    n8["Chess pillars: 9"]
    n2 --> n8
    n9["Mind"]
    n1 --> n9
    n10["54 rules"]
    n9 --> n10
    n11["Reason splinter: 16 questions"]
    n9 --> n11
    n12["Ruling splinter: 12 questions"]
    n9 --> n12
    n13["Language"]
    n1 --> n13
    n14["Grammar: 6 questions"]
    n13 --> n14
    n15["english/: 9 word types"]
    n13 --> n15
    n16["elemental_english/: 7 folders"]
    n13 --> n16
    n17["sentence_sorter.py"]
    n13 --> n17
    n18["word_engine.py: 28 prefixes, 26 suffixes"]
    n13 --> n18
    n19["Word trees: 367 trunks"]
    n13 --> n19
    n20["Word garden: grown from ore"]
    n13 --> n20
    n21["Rawling mates: flakes that make 1"]
    n13 --> n21
    n22["Word class: 9 classes"]
    n13 --> n22
    n23["Reasoning"]
    n1 --> n23
    n24["logic_gates.py: 8 gates"]
    n23 --> n24
    n25["REASONING.md: 7 flowcharts"]
    n23 --> n25
    n26["Cube Quest"]
    n1 --> n26
    n27["Circuit: 8 cells"]
    n26 --> n27
    n28["5 block behaviors"]
    n26 --> n28
    n29["8 traits, 4 chromosomes"]
    n26 --> n29
    n30["6 ores, 8 coins, 3 levels"]
    n26 --> n30
    n31["Compass, cross and evolution"]
    n26 --> n31
    n32["Matter"]
    n1 --> n32
    n33["118 elements on the cube"]
    n32 --> n33
    n34["Inquiry board: 10 task cards"]
    n32 --> n34
    n35["Operations"]
    n1 --> n35
    n36["Five symbols: + * % / -"]
    n35 --> n36
    n37["Operation, procedure, action, task"]
    n35 --> n37
    n38["Mood Furnace"]
    n1 --> n38
    n39["Wired parts: function to coin"]
    n38 --> n39
    n40["4 moods, 12 emotions"]
    n38 --> n40
    n41["Path, trail, road"]
    n38 --> n41
    n42["Timer: bites and chews"]
    n38 --> n42
    n43["Craft: blobs and lithium"]
    n38 --> n43
    n44["Switchboard"]
    n1 --> n44
    n45["19 programs, one purse"]
    n44 --> n45
    n46["41 wires"]
    n44 --> n46
    n47["Merkle tree: one root for every file"]
    n44 --> n47
    n48["Atomic May"]
    n1 --> n48
    n49["Chat app with cube recall"]
    n48 --> n49
    n50["5 roots, 12 traits"]
    n48 --> n50
    n51["Locked Chess"]
    n1 --> n51
    n52["locked_chess_game_class.py"]
    n51 --> n52
    n53["locked_chess_game_module.py"]
    n51 --> n53
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 2 Cube

*Design. Two parts are built: the letters in 2.5 and the pillars in 2.6.*

### 2.1 Faces

Opposite pairs are Up and Down, West and East, South and North.

```mermaid
flowchart LR
    n1(("Node 0, the core")):::core
    n2["Up: Choice"]:::up
    n1 --> n2
    n3["Question: who"]
    n2 --> n3
    n4["Center piece: king"]
    n2 --> n4
    n5["Colors: blue / black"]
    n2 --> n5
    n6["Metal: gold"]
    n2 --> n6
    n7["Down: Reason"]:::down
    n1 --> n7
    n8["Question: why"]
    n7 --> n8
    n9["Center piece: queen"]
    n7 --> n9
    n10["Colors: green / brown"]
    n7 --> n10
    n11["Metal: silver"]
    n7 --> n11
    n12["West: Instance"]:::west
    n1 --> n12
    n13["Question: what"]
    n12 --> n13
    n14["Center piece: rook"]
    n12 --> n14
    n15["Colors: blue / maroon"]
    n12 --> n15
    n16["Metal: nickel"]
    n12 --> n16
    n17["East: Expectation"]:::east
    n1 --> n17
    n18["Question: where"]
    n17 --> n18
    n19["Center piece: bishop"]
    n17 --> n19
    n20["Colors: yellow / orange"]
    n17 --> n20
    n21["Metal: titanium"]
    n17 --> n21
    n22["South: Condition"]:::south
    n1 --> n22
    n23["Question: when"]
    n22 --> n23
    n24["Center piece: bishop"]
    n22 --> n24
    n25["Colors: black / white"]
    n22 --> n25
    n26["Metal: mercury"]
    n22 --> n26
    n27["North: Ruling"]:::north
    n1 --> n27
    n28["Question: how"]
    n27 --> n28
    n29["Center piece: rook"]
    n27 --> n29
    n30["Colors: red / white"]
    n27 --> n30
    n31["Metal: tungsten"]
    n27 --> n31
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 2.2 Pieces

Squares are numbered down each column: 1–3, 4–6, 7–9. Square 5 is the center. Together the pieces cover all 54 squares once.

```mermaid
flowchart LR
    n1["26 pieces"]:::core
    n2["6 centers: one sticker each"]
    n1 --> n2
    n3["King K: Up 5"]
    n2 --> n3
    n4["Queen Q: Down 5"]
    n2 --> n4
    n5["Rook R1: West 5"]
    n2 --> n5
    n6["Rook R2: North 5"]
    n2 --> n6
    n7["Bishop B1: East 5"]
    n2 --> n7
    n8["Bishop B2: South 5"]
    n2 --> n8
    n9["12 edges: knights, two stickers each"]
    n1 --> n9
    n10["N1: Up 4, North 6"]
    n9 --> n10
    n11["N2: Up 2, West 8"]
    n9 --> n11
    n12["N3: Up 8, East 2"]
    n9 --> n12
    n13["N4: Up 6, South 4"]
    n9 --> n13
    n14["N5: North 2, West 4"]
    n9 --> n14
    n15["N6: North 8, East 4"]
    n9 --> n15
    n16["N7: South 2, West 6"]
    n9 --> n16
    n17["N8: South 8, East 6"]
    n9 --> n17
    n18["N9: Down 4, South 6"]
    n9 --> n18
    n19["N10: Down 2, West 2"]
    n9 --> n19
    n20["N11: Down 8, East 8"]
    n9 --> n20
    n21["N12: Down 6, North 4"]
    n9 --> n21
    n22["8 corners: pawns, three stickers each"]
    n1 --> n22
    n23["P1: Up 1, North 3, West 7"]
    n22 --> n23
    n24["P2: Up 7, North 9, East 1"]
    n22 --> n24
    n25["P3: Up 3, South 1, West 9"]
    n22 --> n25
    n26["P4: Up 9, South 7, East 3"]
    n22 --> n26
    n27["P5: Down 1, South 3, West 3"]
    n22 --> n27
    n28["P6: Down 7, South 9, East 9"]
    n22 --> n28
    n29["P7: Down 3, North 1, West 1"]
    n22 --> n29
    n30["P8: Down 9, North 7, East 7"]
    n22 --> n30
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 2.3 Past, present and future

Time runs from West to East through the cube.

```mermaid
flowchart LR
    n1["Time"]:::core
    n2["Past: West layer"]:::west
    n1 --> n2
    n3["Centers: R1"]
    n2 --> n3
    n4["Knights: N2, N5, N7, N10"]
    n2 --> n4
    n5["Pawns: P1, P3, P5, P7"]
    n2 --> n5
    n6["It was: remember"]
    n2 --> n6
    n7["Present: middle layer"]
    n1 --> n7
    n8["Node 0"]
    n7 --> n8
    n9["Centers: K, Q, R2, B2"]
    n7 --> n9
    n10["Knights: N1, N4, N9, N12"]
    n7 --> n10
    n11["It is: act now"]
    n7 --> n11
    n12["Future: East layer"]:::east
    n1 --> n12
    n13["Centers: B1"]
    n12 --> n13
    n14["Knights: N3, N6, N8, N11"]
    n12 --> n14
    n15["Pawns: P2, P4, P6, P8"]
    n12 --> n15
    n16["It will be: plan"]
    n12 --> n16
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 2.4 The 64 tags

The larger cube has four layers of 16 small cubes, tagged like a chessboard. Layer 1 is A–D 1–4, layer 2 is E–H 1–4, layer 3 is A–D 5–8 and layer 4 is E–H 5–8.

```mermaid
flowchart LR
    n1["4×4×4 cube: 64 tags"]:::core
    n2["Up center (4)"]:::up
    n1 --> n2
    n3["B2 B3 C2 C3"]
    n2 --> n3
    n4["Down center (4)"]:::down
    n1 --> n4
    n5["F6 F7 G6 G7"]
    n4 --> n5
    n6["West center (4)"]:::west
    n1 --> n6
    n7["A6 A7 E2 E3"]
    n6 --> n7
    n8["East center (4)"]:::east
    n1 --> n8
    n9["D6 D7 H2 H3"]
    n8 --> n9
    n10["South center (4)"]:::south
    n1 --> n10
    n11["B5 C5 F1 G1"]
    n10 --> n11
    n12["North center (4)"]:::north
    n1 --> n12
    n13["B8 C8 F4 G4"]
    n12 --> n13
    n14["Corners (8)"]
    n1 --> n14
    n15["A1 A4 D1 D4 E5 E8 H5 H8"]
    n14 --> n15
    n16["Edges (24)"]
    n1 --> n16
    n17["A2 A3 A5 A8 B1 B4 C1 C4"]
    n16 --> n17
    n18["D2 D3 D5 D8 E1 E4 E6 E7"]
    n16 --> n18
    n19["F5 F8 G5 G8 H1 H4 H6 H7"]
    n16 --> n19
    n20["Node 0: hidden inside (8)"]
    n1 --> n20
    n21["B6 B7 C6 C7 F2 F3 G2 G3"]
    n20 --> n21
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 2.5 Letter faces

*Built: `python letter_faces.py crane`*

Each of the 26 outside pieces of the cube holds one letter: a to i on the first face, j to r on the second, and s to z in the middle layer. The letters j and s are the turns: they would be 0, and have 9 instead. The middle layer has no 8, because its centre is the hidden core.

```mermaid
flowchart LR
    n1["First face: place + number = 10"]:::core
    n2["a9"]
    n1 --> n2
    n3["Number 9"]
    n2 --> n3
    n4["j9"]
    n3 --> n4
    n5["s9"]
    n3 --> n5
    n6["b8"]
    n1 --> n6
    n7["Number 8"]
    n6 --> n7
    n8["r8"]
    n7 --> n8
    n9["c7"]
    n1 --> n9
    n10["Number 7"]
    n9 --> n10
    n11["q7"]
    n10 --> n11
    n12["z7"]
    n10 --> n12
    n13["d6"]
    n1 --> n13
    n14["Number 6"]
    n13 --> n14
    n15["p6"]
    n14 --> n15
    n16["y6"]
    n14 --> n16
    n17["e5"]
    n1 --> n17
    n18["Number 5"]
    n17 --> n18
    n19["o5"]
    n18 --> n19
    n20["x5"]
    n18 --> n20
    n21["f4"]
    n1 --> n21
    n22["Number 4"]
    n21 --> n22
    n23["n4"]
    n22 --> n23
    n24["w4"]
    n22 --> n24
    n25["g3"]
    n1 --> n25
    n26["Number 3"]
    n25 --> n26
    n27["m3"]
    n26 --> n27
    n28["v3"]
    n26 --> n28
    n29["h2"]
    n1 --> n29
    n30["Number 2"]
    n29 --> n30
    n31["l2"]
    n30 --> n31
    n32["u2"]
    n30 --> n32
    n33["i1"]
    n1 --> n33
    n34["Number 1"]
    n33 --> n34
    n35["k1"]
    n34 --> n35
    n36["t1"]
    n34 --> n36
    n37["Second face: place - number = 10"]:::core
    n38["Middle layer: place - number = 19"]:::core
    n4 -->|"turn"| n37
    n5 -->|"turn"| n38
    n8 --> n37
    n11 --> n37
    n12 --> n38
    n15 --> n37
    n16 --> n38
    n19 --> n37
    n20 --> n38
    n23 --> n37
    n24 --> n38
    n27 --> n37
    n28 --> n38
    n31 --> n37
    n32 --> n38
    n35 --> n37
    n36 --> n38
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 2.6 Chess pillars

*Built: `python chess_pillars.py`*

The pieces stack in nine pillars of three, from the Up face to the Down face. Points are the usual chess ones, and the king has none.

```mermaid
flowchart LR
    n1["Up face: who"]:::up
    n2["North-west: 5 points"]
    n1 --> n2
    n3["Pawn P1"]
    n2 --> n3
    n4["Knight N5"]
    n3 --> n4
    n5["Pawn P7"]
    n4 --> n5
    n6["North: 11 points"]
    n1 --> n6
    n7["Knight N1"]
    n6 --> n7
    n8["Rook R2"]
    n7 --> n8
    n9["Knight N12"]
    n8 --> n9
    n10["North-east: 5 points"]
    n1 --> n10
    n11["Pawn P2"]
    n10 --> n11
    n12["Knight N6"]
    n11 --> n12
    n13["Pawn P8"]
    n12 --> n13
    n14["West: 11 points"]
    n1 --> n14
    n15["Knight N2"]
    n14 --> n15
    n16["Rook R1"]
    n15 --> n16
    n17["Knight N10"]
    n16 --> n17
    n18["Center: 9 points"]
    n1 --> n18
    n19["King K"]:::core
    n18 --> n19
    n20["Node 0, the core"]:::core
    n19 --> n20
    n21["Queen Q"]:::core
    n20 --> n21
    n22["East: 9 points"]
    n1 --> n22
    n23["Knight N3"]
    n22 --> n23
    n24["Bishop B1"]
    n23 --> n24
    n25["Knight N11"]
    n24 --> n25
    n26["South-west: 5 points"]
    n1 --> n26
    n27["Pawn P3"]
    n26 --> n27
    n28["Knight N7"]
    n27 --> n28
    n29["Pawn P5"]
    n28 --> n29
    n30["South: 9 points"]
    n1 --> n30
    n31["Knight N4"]
    n30 --> n31
    n32["Bishop B2"]
    n31 --> n32
    n33["Knight N9"]
    n32 --> n33
    n34["South-east: 5 points"]
    n1 --> n34
    n35["Pawn P4"]
    n34 --> n35
    n36["Knight N8"]
    n35 --> n36
    n37["Pawn P6"]
    n36 --> n37
    n38["Down face: why"]:::leaf
    n5 --> n38
    n9 --> n38
    n13 --> n38
    n17 --> n38
    n21 --> n38
    n25 --> n38
    n29 --> n38
    n33 --> n38
    n37 --> n38
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

## 3 Mind: the 54 rules

*Design: these rules are not in a program yet.* Each face has nine rules, one for each square: three senses for each of three rule types.

### 3.1 Up: Choice

```mermaid
flowchart LR
    n1["Up: Choice (who)"]:::up
    n2["If, then"]
    n1 --> n2
    n3["1 · If a color or sound stands out, then attend to it."]
    n2 -->|"color or sound"| n3
    n4["2 · If an object or word is known, then choose its known meaning."]
    n2 -->|"object or language"| n4
    n5["3 · If a movement or rhythm changes, then choose to follow it or ignore it."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When two signals compete, the stronger one does get chosen."]
    n6 -->|"color or sound"| n7
    n8["5 · When a meaning is clear, self does choose."]
    n6 -->|"object or language"| n8
    n9["6 · When movement comes closer, self does choose to respond."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does the color or sound belong to someone? Name who."]
    n10 -->|"color or sound"| n11
    n12["8 · Does the sentence have a subject? That is who."]
    n10 -->|"object or language"| n12
    n13["9 · Does something move by itself? Treat it as a #quot;who#quot;."]
    n10 -->|"movement or music"| n13
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

### 3.2 West: Instance

```mermaid
flowchart LR
    n1["West: Instance (what)"]:::west
    n2["If, then"]
    n1 --> n2
    n3["1 · If a color or sound is new, then store it."]
    n2 -->|"color or sound"| n3
    n4["2 · If an object or word is stored, then recall it."]
    n2 -->|"object or language"| n4
    n5["3 · If a movement or tune repeats, then store it as a pattern."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When a signal arrives, memory does record the time."]
    n6 -->|"color or sound"| n7
    n8["5 · When a word is heard, memory does file it as #quot;it#quot;."]
    n6 -->|"object or language"| n8
    n9["6 · When a pattern starts, memory does recall how it ended."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does this color or sound match someone known? Link them."]
    n10 -->|"color or sound"| n11
    n12["8 · Does this word name someone? File it under them."]
    n10 -->|"object or language"| n12
    n13["9 · Does this movement or music belong to someone? Link it to them."]
    n10 -->|"movement or music"| n13
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 3.3 South: Condition

```mermaid
flowchart LR
    n1["South: Condition (when)"]:::south
    n2["If, then"]
    n1 --> n2
    n3["1 · If the signal is unclear, then wait for another."]
    n2 -->|"color or sound"| n3
    n4["2 · If a word has two meanings, then check the words around it."]
    n2 -->|"object or language"| n4
    n5["3 · If the movement has not finished, then hold judgment."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When light or noise changes, the reading does need rechecking."]
    n6 -->|"color or sound"| n7
    n8["5 · When #quot;if#quot; is heard, the next statement does become a condition."]
    n6 -->|"object or language"| n8
    n9["6 · When the rhythm breaks, the pattern does reset."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does it depend on who sees or hears it? Note who."]
    n10 -->|"color or sound"| n11
    n12["8 · Does the statement depend on the speaker? Note who."]
    n10 -->|"object or language"| n12
    n13["9 · Does the action need someone's permission? Ask who."]
    n10 -->|"movement or music"| n13
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
```

### 3.4 East: Expectation

```mermaid
flowchart LR
    n1["East: Expectation (where)"]:::east
    n2["If, then"]
    n1 --> n2
    n3["1 · If a color or sound came before an event, then expect that event."]
    n2 -->|"color or sound"| n3
    n4["2 · If a sentence has a subject, then expect a verb."]
    n2 -->|"object or language"| n4
    n5["3 · If something is moving, then expect it to continue."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When a warning signal appears, self does prepare."]
    n6 -->|"color or sound"| n7
    n8["5 · When a question is asked, the speaker does expect an answer."]
    n6 -->|"object or language"| n8
    n9["6 · When a beat is steady, the next beat does fall on time."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does the signal affect someone? Predict who."]
    n10 -->|"color or sound"| n11
    n12["8 · Does the sentence promise something? Note who promised."]
    n10 -->|"object or language"| n12
    n13["9 · Does the movement head toward someone? Predict who."]
    n10 -->|"movement or music"| n13
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
```

### 3.5 Down: Reason

```mermaid
flowchart LR
    n1["Down: Reason (why)"]:::down
    n2["If, then"]
    n1 --> n2
    n3["1 · If a signal has a source, then the source is the first reason."]
    n2 -->|"color or sound"| n3
    n4["2 · If #quot;because#quot; is heard, then what follows is the reason."]
    n2 -->|"object or language"| n4
    n5["3 · If one movement follows another, then test whether the first caused it."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When a signal repeats, it does suggest a cause."]
    n6 -->|"color or sound"| n7
    n8["5 · When no reason is given, self does ask #quot;why?#quot;"]
    n6 -->|"object or language"| n8
    n9["6 · When the mood of music changes, the feeling does change with it."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does someone gain from the signal? Note who."]
    n10 -->|"color or sound"| n11
    n12["8 · Does the speaker give evidence? Note who can confirm it."]
    n10 -->|"object or language"| n12
    n13["9 · Does the action serve a goal? Note whose."]
    n10 -->|"movement or music"| n13
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
```

### 3.6 North: Ruling

```mermaid
flowchart LR
    n1["North: Ruling (how)"]:::north
    n2["If, then"]
    n1 --> n2
    n3["1 · If sight and sound agree, then accept the signal."]
    n2 -->|"color or sound"| n3
    n4["2 · If who and why are both known, then rule."]
    n2 -->|"object or language"| n4
    n5["3 · If the movement contradicts the words, then mark it as doubtful."]
    n2 -->|"movement or music"| n5
    n6["When, does"]
    n1 --> n6
    n7["4 · When evidence is missing, the ruling does stay open."]
    n6 -->|"color or sound"| n7
    n8["5 · When all five questions are answered, the ruling does become final."]
    n6 -->|"object or language"| n8
    n9["6 · When a new pattern breaks a ruling, the case does reopen."]
    n6 -->|"movement or music"| n9
    n10["Does, who"]
    n1 --> n10
    n11["7 · Does the ruling affect someone? Tell them."]
    n10 -->|"color or sound"| n11
    n12["8 · Does someone disagree? Hear their reason."]
    n10 -->|"object or language"| n12
    n13["9 · Does someone have to act? Name who."]
    n10 -->|"movement or music"| n13
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
```

## 4 Grammar

*Design: the word lists in trees 18 and 19 follow it, and the sentence sorter uses its six questions.*

```mermaid
flowchart LR
    n1["6 How"]:::north
    n2["9.1 noun"]
    n1 --> n2
    n3["9.2 person"]
    n2 --> n3
    n4["1 Who"]:::up
    n3 --> n4
    n5["Answer type: person"]
    n4 --> n5
    n6["9.3 place"]
    n2 --> n6
    n7["4 Where"]:::east
    n6 --> n7
    n8["Answer type: location"]
    n7 --> n8
    n9["9.4 thing"]
    n2 --> n9
    n10["2 What"]:::west
    n9 --> n10
    n11["Answer type: thing"]
    n10 --> n11
    n12["9.5 quest"]
    n2 --> n12
    n13["5 Why"]:::down
    n12 --> n13
    n14["Answer type: motive"]
    n13 --> n14
    n15["5.1 of: joins one answer to another"]
    n13 --> n15
    n16["9.6 time"]
    n2 --> n16
    n17["3 When"]:::south
    n16 --> n17
    n18["Answer type: stamp"]
    n17 --> n18
    n19["past"]
    n17 --> n19
    n20["present"]
    n17 --> n20
    n21["future"]
    n17 --> n21
    n22["Learn"]
    n1 --> n22
    n23["Movement"]
    n22 --> n23
    n24["Number: how far"]
    n23 --> n24
    n25["Direction: which way"]
    n23 --> n25
    n26["Rule"]
    n22 --> n26
    n27["Strategy"]
    n22 --> n27
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 4.1 Word engine

*Built: `python word_engine.py "un + happy + ness"`*

A prefix and a suffix are both affixes. The engine treats affixing as the step where the spelling changes. The spelling rules are drawn in [REASONING.md](REASONING.md).

```mermaid
flowchart LR
    n1["Word engine"]:::core
    n2["Prefix: goes on the front"]
    n1 --> n2
    n3["Not, or the opposite: un-, in-, dis-, non-, anti-"]
    n2 --> n3
    n4["How much, or how well: over-, under-, out-, mis-, dys-, semi-, multi-, micro-, super-"]
    n2 --> n4
    n5["When, or again: re-, pre-, post-, fore-"]
    n2 --> n5
    n6["Where: inter-, sub-, trans-, mid-"]
    n2 --> n6
    n7["Together, or forward: co-, con-, pro-"]
    n2 --> n7
    n8["Make, undo or leave: en-, de-, ex-"]
    n2 --> n8
    n9["Root: the word inside"]
    n1 --> n9
    n10["From the lists in english/"]
    n9 --> n10
    n11["Common roots in the program"]
    n9 --> n11
    n12["Latin roots, such as port: carry"]
    n9 --> n12
    n13["Affix: fasten them on"]
    n1 --> n13
    n14["happy + ness = happiness: y becomes i"]
    n13 --> n14
    n15["stop + ed = stopped: the last p doubles"]
    n13 --> n15
    n16["use + able = usable: the silent e drops"]
    n13 --> n16
    n17["in + possible = impossible: n becomes m before p"]
    n13 --> n17
    n18["Suffix: goes on the end"]
    n1 --> n18
    n19["Makes an adjective: -able, -al, -en, -ful, -ic, -ish, -ive, -less, -ly, -ous, -y"]
    n18 --> n19
    n20["Makes a noun: -dom, -er, -ist, -ity, -ment, -ness, -tion"]
    n18 --> n20
    n21["Same kind of word: -dom, -ed, -er, -est, -hood, -ing, -ish, -ist, -s, -ship"]
    n18 --> n21
    n22["Makes a verb: -en, -ize"]
    n18 --> n22
    n23["Makes an adverb: -ly, -ward"]
    n18 --> n23
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 4.2 Word tree

*Built: `python word_engine.py --tree help`*

Read it from the bottom up, the way a tree grows. The roots are the kinds of word it starts as, and they feed the trunk. Branches are the kinds it grows into. The labels on the lines are twigs, the prefixes and suffixes. Each green leaf is a finished word, and its veins are the parts written inside it.

The program has 1,210 leaves on 367 trees.

```mermaid
flowchart BT
    n1["Root: noun"]:::soil
    n2["Root: verb"]:::soil
    n3["Trunk: help"]:::bark
    n1 --> n3
    n2 --> n3
    n4["Branch: noun"]:::branch
    n3 --> n4
    n5["helper: help · er"]:::leaf
    n4 -->|"-er"| n5
    n6["Branch: adjective"]:::branch
    n3 --> n6
    n7["helpful: help · ful"]:::leaf
    n6 -->|"-ful"| n7
    n8["helpfully: help · ful · ly"]:::leaf
    n7 -->|"-ly"| n8
    n9["unhelpful: un · help · ful"]:::leaf
    n7 -->|"un-"| n9
    n10["helpless: help · less"]:::leaf
    n6 -->|"-less"| n10
    n11["helplessly: help · less · ly"]:::leaf
    n10 -->|"-ly"| n11
    n12["helplessness: help · less · ness"]:::leaf
    n10 -->|"-ness"| n12
    classDef bark fill:#7a4a21,stroke:#3b2411,color:#ffffff
    classDef branch fill:#b98650,stroke:#5c3a18,color:#1a1a1a
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef soil fill:#4a2f1b,stroke:#1f130a,color:#ffffff
```

### 4.3 Raw material

*Built: `python word_garden.py --grow help`*

Each part of a word tree is made of one ore. Roots, trunk and branches are paid for once. After that, a leaf takes only its twigs, the leaf and its veins.

```mermaid
flowchart LR
    n1["Cube Quest: right first answers"]
    n2["Rawling Mates: matched flakes"]
    n3["Ore in your purse"]:::core
    n1 --> n3
    n2 --> n3
    n4["Silver"]:::down
    n3 --> n4
    n5["Roots: each kind of word it starts as"]:::soil
    n4 --> n5
    n6["Tungsten"]:::north
    n3 --> n6
    n7["Trunk: the root word"]:::bark
    n6 --> n7
    n8["Titanium"]:::east
    n3 --> n8
    n9["Branch: each kind of word it grows into"]:::branch
    n8 --> n9
    n10["Mercury"]:::south
    n3 --> n10
    n11["Twigs: each prefix or suffix"]:::branch
    n10 --> n11
    n12["Gold"]:::up
    n3 --> n12
    n13["Leaf: each finished word"]:::leaf
    n12 --> n13
    n14["Nickel"]:::west
    n3 --> n14
    n15["Veins: the parts inside each leaf"]:::leaf
    n14 --> n15
    n16["One leaf grows"]:::leaf
    n5 --> n16
    n7 --> n16
    n9 --> n16
    n11 --> n16
    n13 --> n16
    n15 --> n16
    n17["1 trait coin"]
    n16 -->|"tree is full"| n17
    classDef bark fill:#7a4a21,stroke:#3b2411,color:#ffffff
    classDef branch fill:#b98650,stroke:#5c3a18,color:#1a1a1a
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef soil fill:#4a2f1b,stroke:#1f130a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 4.4 Rawling mates

*Built: `python rawling_mates.py --mate .347`*

All the beads together make 1.000. The beads that slide over are the flake, so the beads that stay are its mate. A finer flake, such as .2567, adds a rod for each extra place.

```mermaid
flowchart LR
    n1["Flake .347"]:::bark
    n2["Mate .653"]:::leaf
    n3["Tenths: 9 beads"]
    n1 -->|"3 slide"| n3
    n3 -->|"6 stay"| n2
    n4["Hundredths: 9 beads"]
    n1 -->|"4 slide"| n4
    n4 -->|"5 stay"| n2
    n5["Thousandths: 10 beads"]
    n1 -->|"7 slide"| n5
    n5 -->|"3 stay"| n2
    n6["1 whole ore"]:::core
    n2 -->|"flake + mate"| n6
    n7["1 ore of the metal you have least of"]
    n6 -->|"right first time"| n7
    classDef bark fill:#7a4a21,stroke:#3b2411,color:#ffffff
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```

### 4.5 Sift screen

*Built: `python rawling_mates.py --sift .653 .347 .045 .003`*

A flake stays on the first screen whose holes it cannot fall through. The screen also points out mates, such as .653 and .347. The crane lifts the sizes you miss.

```mermaid
flowchart TD
    n1["Flakes: .653 .347 .045 .003"]:::core
    n2["Screen with .500 holes"]:::bark
    n1 --> n2
    n3[".653: chunks"]:::leaf
    n2 -->|"stays"| n3
    n4["Screen with .100 holes"]:::bark
    n2 -->|"falls through"| n4
    n5[".347: grains"]:::leaf
    n4 -->|"stays"| n5
    n6["Screen with .010 holes"]:::bark
    n4 -->|"falls through"| n6
    n7[".045: fines"]:::leaf
    n6 -->|"stays"| n7
    n8["Tray: .003 is dust"]:::south
    n6 -->|"falls through"| n8
    classDef bark fill:#7a4a21,stroke:#3b2411,color:#ffffff
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
```

### 4.6 Word class

*Built: `python word_class.py crane lift laughed`*

The nine classes, by the question each one answers and the ore it pays in the quiz. An adverb can answer When, How or Where.

```mermaid
flowchart LR
    n1["Word class"]:::core
    n2["What: nickel"]:::west
    n1 --> n2
    n3["Noun: names a person, place, thing or idea"]
    n2 --> n3
    n4["Determiner: comes before a noun to say which one or how many"]
    n2 --> n4
    n5["Adjective: describes a noun"]
    n2 --> n5
    n6["Who: gold"]:::up
    n1 --> n6
    n7["Pronoun: stands in for a noun"]
    n6 --> n7
    n8["Interjection: is a short cry, greeting or reply"]
    n6 --> n8
    n9["How: tungsten"]:::north
    n1 --> n9
    n10["Verb: shows an action or a state"]
    n9 --> n10
    n11["When: mercury"]:::south
    n1 --> n11
    n12["Adverb: says how, when, how often or how much"]
    n11 --> n12
    n13["Where: titanium"]:::east
    n1 --> n13
    n14["Preposition: links a noun to the rest of the sentence"]
    n13 --> n14
    n15["Why: silver"]:::down
    n1 --> n15
    n16["Conjunction: joins words or sentences"]
    n15 --> n16
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 4.7 Word bonds

*Built: `python word_bonds.py "The cat chases a small mouse."`*

The verb gives each noun a part to play, which is an ionic bond. Describing words share their noun, which is a covalent bond. The algorithm and equations are in [WORD_BONDS.md](WORD_BONDS.md).

```mermaid
flowchart LR
    n1["chases: magnesium, pull 1.31"]:::core
    n2["cat: fluorine, pull 3.98"]:::up
    n1 -->|"ionic, 83% give"| n2
    n3["mouse: fluorine, pull 3.98"]:::up
    n1 -->|"ionic, 83% give"| n3
    n4["the: nitrogen, pull 3.04"]:::leaf
    n2 -->|"covalent, 80% share"| n4
    n5["a: nitrogen, pull 3.04"]:::leaf
    n3 -->|"covalent, 80% share"| n5
    n6["small: carbon, pull 2.55"]:::leaf
    n3 -->|"covalent, 60% share"| n6
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

### 4.8 Junctions

*Built: `python word_bonds.py --junctions`*

A joining word has two sides, and "this side" is the one after it. Each gives one instruction. The words in blue boxes join like with like. The words in green boxes need a verb on both sides. The ruleset is in [WORD_BONDS.md](WORD_BONDS.md#junctions).

```mermaid
flowchart LR
    n1["Joining word"]:::core
    n2["JOIN"]
    n1 --> n2
    n3["and: take both sides"]:::up
    n2 --> n3
    n4["nor: take neither side"]:::up
    n2 --> n4
    n5["CHOOSE"]
    n1 --> n5
    n6["or: pick a side"]:::up
    n5 --> n6
    n7["TURN"]
    n1 --> n7
    n8["but, yet: take both sides, though this side goes against the other"]:::up
    n7 --> n8
    n9["although, though, whereas: take both sides, though this side goes against the other"]:::leaf
    n7 --> n9
    n10["REASON"]
    n1 --> n10
    n11["because, since, as: this side is the cause of the other"]:::leaf
    n10 --> n11
    n12["RESULT"]
    n1 --> n12
    n13["so: this side is the result of the other"]:::leaf
    n12 --> n13
    n14["CONDITION"]
    n1 --> n14
    n15["if, provided: when this side is true, so is the other"]:::leaf
    n14 --> n15
    n16["unless: when this side is not true, the other is"]:::leaf
    n14 --> n16
    n17["TIME"]
    n1 --> n17
    n18["when, while: both sides happen together"]:::leaf
    n17 --> n18
    n19["after, once: this side happens first"]:::leaf
    n17 --> n19
    n20["before: this side happens second"]:::leaf
    n17 --> n20
    n21["until: the other side stops when this side starts"]:::leaf
    n17 --> n21
    n22["HOLD"]
    n1 --> n22
    n23["that, whether: this whole side fills a hand of the verb before it"]:::leaf
    n22 --> n23
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

### 4.9 String define

*Built: `python string_define.py "The cat sleeps."`*

A string is characters in a row, and the order counts: *tea* and *eat* are two strings. Strings climb a ladder from one character to a whole text. The second tree shows your own definition, `cat = a small animal that purrs`, split into its two parts.

```mermaid
flowchart TD
    n1["String: characters in a row"]:::core
    n2["Character: one letter, digit, mark or space"]:::up
    n1 -->|"starts as"| n2
    n3["Example: c"]:::leaf
    n2 --> n3
    n4["Word: letters in a row that carry a meaning"]:::up
    n2 -->|"put letters in a row"| n4
    n5["Example: cat"]:::leaf
    n4 --> n5
    n6["Phrase: words in a row with no verb to hold them"]:::up
    n4 -->|"put words together"| n6
    n7["Example: the small cat"]:::leaf
    n6 --> n7
    n8["Clause: a verb with words in its hands"]:::up
    n6 -->|"add a verb"| n8
    n9["Example: the cat sleeps"]:::leaf
    n8 --> n9
    n10["Sentence: complete clauses with an end mark: charge 0"]:::up
    n8 -->|"end it with . or ? or !"| n10
    n11["Example: The cat sleeps."]:::leaf
    n10 --> n11
    n12["Text: sentences in a row"]:::up
    n10 -->|"add a sentence"| n12
    n13["Example: The cat sleeps. The dog runs."]:::leaf
    n12 --> n13
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

```mermaid
flowchart LR
    n1["cat"]:::core
    n2["Definition"]
    n1 -->|"means"| n2
    n3["Kind: animal"]:::up
    n2 --> n3
    n4["What sets it apart: small, that purrs"]:::leaf
    n2 --> n4
    n5["It must not lead back to cat"]
    n2 --> n5
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

### 4.10 Point of view

*Built: `python point_of_view.py "I walk my dog."`*

Who is telling it? The program finds the point of view this way, then retells the sentence in the others. The pronouns and the verbs change together: *I walk my dog* becomes *she walks her dog*.

```mermaid
flowchart TD
    n1["A sentence, without its quotes"]:::core
    n2["Is there an I, me, my, we, us or our?"]
    n1 --> n2
    n3["1st person: the one who speaks"]:::up
    n2 -->|"yes"| n3
    n4["Is there a you or your?"]
    n2 -->|"no"| n4
    n5["2nd person: the one spoken to"]:::east
    n4 -->|"yes"| n5
    n6["3rd person: anyone else"]:::leaf
    n4 -->|"no"| n6
    n7["Example: I walk my dog."]
    n3 --> n7
    n8["Example: You walk your dog."]
    n5 --> n8
    n9["Example: She walks her dog."]
    n6 --> n9
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

### 4.11 It function

*Built: `python it_function.py "F > Q" "The king moved."`*

Twenty-six functions, A to Z. Each does one thing to "it", the sentence you type, and passes it on. A wire carries what comes out of one letter into the next, so a wire fits only when the next letter takes that kind of thing. A sentence also fits where words are wanted. *F flip, then Q question* turns "The king moved." into "Did the king not move?" You can try it on the web page, [trees.html](trees.html#wire-a-to-z).

```mermaid
flowchart LR
    n1("a sentence"):::up
    n2("words"):::leaf
    n3("a number"):::east
    n4("anything"):::core
    n5["A adjectives, J junctions, M minus or plus, N nouns, V verbs, W words"]
    n1 --> n5
    n5 --> n2
    n6["B base, D drop, G grow, K kinds, O order, P pieces, R root, X x out"]
    n2 --> n6
    n6 --> n2
    n7["C count, L letters, S syllables"]
    n2 --> n7
    n7 --> n3
    n8["E element, Z zero up"]
    n3 --> n8
    n8 --> n2
    n9["F flip, I, Q question, T they, U unfold, Y you"]
    n1 --> n9
    n9 --> n1
    n10["H hash"]
    n4 --> n10
    n11["a seal, the end"]:::south
    n10 --> n11
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

## 5 Splinter questions

*Design: Cube Quest uses the cells, but asks its own chess questions in them.*

### 5.1 Reason

Work through the cells in this order: facts first, motive last.

```mermaid
flowchart LR
    n1["Down: Reason"]:::down
    n2["1 · When–What: sequence"]
    n1 --> n2
    n3["a) What happened first?"]
    n2 --> n3
    n4["b) What happened next?"]
    n2 --> n4
    n5["c) What was happening at the same time?"]
    n2 --> n5
    n6["d) What is missing from the timeline?"]
    n2 --> n6
    n7["2 · When–Who: presence"]
    n1 --> n7
    n8["a) Who was there at that time?"]
    n7 --> n8
    n9["b) Who knew about it, and when?"]
    n7 --> n9
    n10["c) Who acted first?"]
    n7 --> n10
    n11["d) Who was somewhere else?"]
    n7 --> n11
    n12["3 · Why–When: trigger"]
    n1 --> n12
    n13["a) Why then, and not earlier or later?"]
    n12 --> n13
    n14["b) What changed just before it?"]
    n12 --> n14
    n15["c) Was there a deadline or a chance?"]
    n12 --> n15
    n16["d) Would it still have happened at another time?"]
    n12 --> n16
    n17["4 · Why–Who: intent"]
    n1 --> n17
    n18["a) Who wanted this to happen?"]
    n17 --> n18
    n19["b) What did they gain or avoid?"]
    n17 --> n19
    n20["c) Did they mean to do it?"]
    n17 --> n20
    n21["d) Who else had the same motive?"]
    n17 --> n21
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
```

### 5.2 Ruling

Each stage splits into four questions.

```mermaid
flowchart LR
    n1["North: Ruling (how)"]:::north
    n2["A · Goal"]
    n1 --> n2
    n3["a) What should be true when this is finished?"]
    n2 --> n3
    n4["b) Who is it for, and why does it matter to them?"]
    n2 --> n4
    n5["c) How will we know it has been reached?"]
    n2 --> n5
    n6["d) What must not happen along the way?"]
    n2 --> n6
    n7["B · Plan"]
    n1 --> n7
    n8["a) What do we already have, and what is missing?"]
    n7 --> n8
    n9["b) What are the steps, and in what order?"]
    n7 --> n9
    n10["c) Who does each step, and by when?"]
    n7 --> n10
    n11["d) What could go wrong, and what is the backup?"]
    n7 --> n11
    n12["C · Execute"]
    n1 --> n12
    n13["a) What is the first step, and can it start now?"]
    n12 --> n13
    n14["b) Did that step do what was expected?"]
    n12 --> n14
    n15["c) If not, do we retry, change the plan or stop?"]
    n12 --> n15
    n16["d) Was the goal reached, and what should be remembered?"]
    n12 --> n16
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
```

## 6 Quest circuit

*Built: `python cube_quest.py`*

### 6.1 The loop

```mermaid
flowchart TD
    n1["1 · When-What"]:::down
    n2["2 · When-Who"]:::down
    n1 --> n2
    n3["3 · Why-When"]:::down
    n2 --> n3
    n4["4 · Why-Who"]:::down
    n3 --> n4
    n5["5 · Goal"]:::north
    n4 --> n5
    n6["6 · Plan"]:::north
    n5 --> n6
    n7["7 · Execute"]:::north
    n6 --> n7
    n8["8 · How"]:::north
    n7 --> n8
    n9["Black replies on the same board"]
    n8 --> n9
    n9 -->|"next round"| n1
    n10["Platelet quest: works on the lowest cell"]
    n9 -->|"after a miss"| n10
    n10 --> n1
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
```

### 6.2 The cells

What each cell pays, and which traits rule out its wrong options.

```mermaid
flowchart LR
    n1["Circuit"]:::core
    n2["Reason"]:::down
    n1 --> n2
    n3["Ruling"]:::north
    n1 --> n3
    n4["When-What"]
    n2 --> n4
    n5["Ore: mercury, nickel"]
    n4 --> n5
    n6["Traits tested: order, direction"]
    n4 --> n6
    n7["When-Who"]
    n2 --> n7
    n8["Ore: mercury, gold"]
    n7 --> n8
    n9["Traits tested: order, record"]
    n7 --> n9
    n10["Why-When"]
    n2 --> n10
    n11["Ore: silver, mercury"]
    n10 --> n11
    n12["Traits tested: order, record, line"]
    n10 --> n12
    n13["Why-Who"]
    n2 --> n13
    n14["Ore: silver, gold"]
    n13 --> n14
    n15["Traits tested: side, purpose"]
    n13 --> n15
    n16["Goal"]
    n3 --> n16
    n17["Ore: titanium"]
    n16 --> n17
    n18["Traits tested: side, purpose"]
    n16 --> n18
    n19["Plan"]
    n3 --> n19
    n20["Ore: titanium"]
    n19 --> n20
    n21["Traits tested: number, line, guard"]
    n19 --> n21
    n22["Execute"]
    n3 --> n22
    n23["Ore: tungsten"]
    n22 --> n23
    n24["Traits tested: direction"]
    n22 --> n24
    n25["How"]
    n3 --> n25
    n26["Ore: tungsten"]
    n25 --> n26
    n27["Traits tested: direction, number, purpose"]
    n25 --> n27
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
```

### 6.3 The crane

*Built: `python cube_quest.py --crane`*

A missed question sinks one level. A platelet is an extra quest on the lowest one. Solve it first time and the crane lifts it one level. The purse remembers the levels, and the word class quiz and Rawling Mates use the same crane.

```mermaid
flowchart LR
    n1["Cell at the top level"]:::north
    n2["1 down"]:::down
    n1 -->|"miss"| n2
    n3["2 down"]:::down
    n2 -->|"miss"| n3
    n4["3 down"]:::down
    n3 -->|"miss"| n4
    n5["4 down"]:::down
    n4 -->|"miss"| n5
    n6["5 down"]:::south
    n5 -->|"miss"| n6
    n6 -->|"crane"| n5
    n5 -->|"crane"| n4
    n4 -->|"crane"| n3
    n3 -->|"crane"| n2
    n2 -->|"crane"| n1
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
```

## 7 Five block behaviors

*Built: `python cube_quest.py --blocks`, or `--blocks guard` for one behavior.*

### 7.1 Behaviors and arguments

The arguments are opinions, so the game never scores them.

```mermaid
flowchart LR
    n1["Block behaviors"]:::core
    n2["Before the attack"]
    n1 --> n2
    n3["Answering the attack"]
    n1 --> n3
    n4["Guard: cover the square before Black gets there"]
    n2 --> n4
    n5["The square should be guarded early, because prevention is safer."]
    n4 -->|"for"| n5
    n6["Guarding early is not needed, because the danger may not be real."]
    n4 -->|"against"| n6
    n7["Am I guarding someone, or only afraid?"]
    n4 -->|"ask yourself"| n7
    n8["Capture: take the attacker"]
    n3 --> n8
    n9["The attacker may be taken, because the threat must end."]
    n8 -->|"for"| n9
    n10["Capture does harm in order to stop harm."]
    n8 -->|"against"| n10
    n11["Is this more force than needed?"]
    n8 -->|"ask yourself"| n11
    n12["Evade: move the king away"]
    n3 --> n12
    n13["The king should leave, because no one is hurt."]
    n12 -->|"for"| n13
    n14["Leaving is not enough, because the attacker is still free."]
    n12 -->|"against"| n14
    n15["Who is left in danger if I go?"]
    n12 -->|"ask yourself"| n15
    n16["Sacrifice: block with a piece that will be lost"]
    n3 --> n16
    n17["A piece may be given up, because it saves what matters most."]
    n16 -->|"for"| n17
    n18["No piece should be given up, because the loss can't be undone."]
    n16 -->|"against"| n18
    n19["Is it mine to give up?"]
    n16 -->|"ask yourself"| n19
    n20["Shield: block, with the king defending the blocker"]
    n3 --> n20
    n21["A friend should stand between them, because the king needs help."]
    n20 -->|"for"| n21
    n22["A friend should not be put at risk to protect someone else."]
    n20 -->|"against"| n22
    n23["Did the shield agree to it?"]
    n20 -->|"ask yourself"| n23
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 7.2 One round

Every block round asks two scored questions, then one with no wrong answer.

```mermaid
flowchart LR
    n1["Block round"]:::core
    n2["Guard board"]
    n1 --> n2
    n3["Warning: where could the attack come from?"]
    n2 --> n3
    n4["Ore: titanium"]
    n3 --> n4
    n5["Response: which move does it?"]
    n2 --> n5
    n6["Ore: tungsten"]
    n5 --> n6
    n7["Morality: which argument is stronger? No score"]
    n2 --> n7
    n8["Attack board"]
    n1 --> n8
    n9["Behavior: which one works?"]
    n8 --> n9
    n10["Ore: nickel"]
    n9 --> n10
    n11["Response: which move does it?"]
    n8 --> n11
    n12["Ore: tungsten"]
    n11 --> n12
    n13["Morality: which argument is stronger? No score"]
    n8 --> n13
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 8 Traits and genes

*Built: `python cube_quest.py --self`*

### 8.1 Chromosomes and genes

```mermaid
flowchart LR
    n1["Genotype"]:::core
    n2["Chromosome 1: history"]
    n1 --> n2
    n3["Gene Oo: order"]
    n2 --> n3
    n4["check which event came first"]
    n3 --> n4
    n5["Gene Rr: record"]
    n2 --> n5
    n6["check that it really happened"]
    n5 --> n6
    n7["Chromosome 2: movement"]
    n1 --> n7
    n8["Gene Dd: direction"]
    n7 --> n8
    n9["check which way it moved"]
    n8 --> n9
    n10["Gene Nn: number"]
    n7 --> n10
    n11["check how far it moved"]
    n10 --> n11
    n12["Chromosome 3: threat"]
    n1 --> n12
    n13["Gene Ll: line"]
    n12 --> n13
    n14["check the line of attack"]
    n13 --> n14
    n15["Gene Gg: guard"]
    n12 --> n15
    n16["check whether a square is taken or guarded"]
    n15 --> n16
    n17["Chromosome 4: will"]
    n1 --> n17
    n18["Gene Ss: side"]
    n17 --> n18
    n19["check whose move it is"]
    n18 --> n19
    n20["Gene Pp: purpose"]
    n17 --> n20
    n21["check that it serves the goal"]
    n20 --> n21
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 8.2 Inside a gene

How a gene is gained, and what it does.

```mermaid
flowchart LR
    n1["One gene, such as Oo"]:::core
    n2["First letter: learned strand"]
    n1 --> n2
    n3["Capital after 7 right of the last 8 chances"]
    n2 --> n3
    n4["Can be lost again"]
    n2 --> n4
    n5["Second letter: crafted strand"]
    n1 --> n5
    n6["Capital after crafting level 1"]
    n5 --> n6
    n7["Permanent"]
    n5 --> n7
    n8["One capital or more: the trait shows"]
    n1 --> n8
    n9["Phenotype: odds in each cell"]
    n8 --> n9
    n10["Both traits of a pair show: bonded"]
    n8 --> n10
    n11["Removes one wrong option per round"]
    n10 --> n11
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 8.3 DNA ladder

*Built: `python dna_ladder.py cat`, `--parents` and `--line`.*

This part is real biology. The two sides of a ladder are not mother and father: you have two whole ladders of each chromosome, one from each parent. The game in 8.1 is simpler, with one letter on each strand.

```mermaid
flowchart LR
    n1["A ladder of DNA"]:::core
    n2["Rung: A meets T"]:::up
    n1 --> n2
    n3["2 bonds"]
    n2 --> n3
    n4["Rung: G meets C"]:::leaf
    n1 --> n4
    n5["3 bonds"]
    n4 --> n5
    n6["Two sides"]
    n1 --> n6
    n7["One side tells you the other"]
    n6 --> n7
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

```mermaid
flowchart TD
    n1["Mother: XX"]:::west
    n2["Father: XY"]:::south
    n3["XX: usually a daughter"]:::up
    n4["XY: usually a son"]:::leaf
    n1 -->|"X, always"| n3
    n1 -->|"X, always"| n4
    n2 -->|"X, half the time"| n3
    n2 -->|"Y, half the time"| n4
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

```mermaid
flowchart LR
    n1["What you carry"]:::core
    n2["Maternal: from your mother"]:::west
    n1 --> n2
    n3["One ladder of each of the 22 pairs"]
    n2 --> n3
    n4["An X"]
    n2 --> n4
    n5["Mitochondria"]
    n2 --> n5
    n6["Paternal: from your father"]:::south
    n1 --> n6
    n7["One ladder of each of the 22 pairs"]
    n6 --> n7
    n8["An X or a Y"]
    n6 --> n8
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

## 9 Ores, coins and levels

*Built: type `purse`, `smelt`, `spend`, `craft` or `use` during a quest.*

### 9.1 Ores

The number after each coin is how much of the ore it needs.

```mermaid
flowchart LR
    n1["6 ores"]:::core
    n2["Gold"]
    n1 --> n2
    n3["Earned in: When-Who, Why-Who"]
    n2 --> n3
    n4["Used in coins: record (1), side (2), purpose (1)"]
    n2 --> n4
    n5["Silver"]
    n1 --> n5
    n6["Earned in: Why-When, Why-Who"]
    n5 --> n6
    n7["Used in coins: order (1), purpose (2)"]
    n5 --> n7
    n8["Titanium"]
    n1 --> n8
    n9["Earned in: Goal, Plan, Warning"]
    n8 --> n9
    n10["Used in coins: direction (2), line (2)"]
    n8 --> n10
    n11["Nickel"]
    n1 --> n11
    n12["Earned in: When-What, Behavior"]
    n11 --> n12
    n13["Used in coins: record (2), direction (1), number (1)"]
    n11 --> n13
    n14["Mercury"]
    n1 --> n14
    n15["Earned in: When-What, When-Who, Why-When"]
    n14 --> n15
    n16["Used in coins: order (2), side (1)"]
    n14 --> n16
    n17["Tungsten"]
    n1 --> n17
    n18["Earned in: Execute, How, Response"]
    n17 --> n18
    n19["Used in coins: number (2), line (1), guard (3)"]
    n17 --> n19
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 9.2 Coins

Three ores make one coin.

```mermaid
flowchart LR
    n1["8 trait coins"]:::core
    n2["Order coin"]
    n1 --> n2
    n3["2 mercury + 1 silver"]
    n2 --> n3
    n4["Record coin"]
    n1 --> n4
    n5["2 nickel + 1 gold"]
    n4 --> n5
    n6["Direction coin"]
    n1 --> n6
    n7["2 titanium + 1 nickel"]
    n6 --> n7
    n8["Number coin"]
    n1 --> n8
    n9["2 tungsten + 1 nickel"]
    n8 --> n9
    n10["Line coin"]
    n1 --> n10
    n11["2 titanium + 1 tungsten"]
    n10 --> n11
    n12["Guard coin"]
    n1 --> n12
    n13["3 tungsten"]
    n12 --> n13
    n14["Side coin"]
    n1 --> n14
    n15["2 gold + 1 mercury"]
    n14 --> n15
    n16["Purpose coin"]
    n1 --> n16
    n17["2 silver + 1 gold"]
    n16 --> n17
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 9.3 Using a coin

A coin can be spent once or crafted into something permanent.

```mermaid
flowchart LR
    n1["A trait coin"]:::core
    n2["Spend it"]
    n1 --> n2
    n3["Removes every wrong option its trait sees, once"]
    n2 --> n3
    n4["Craft it into a level"]
    n1 --> n4
    n5["Level 1, costs 1 coin: counts what it sees"]
    n4 --> n5
    n6["Level 2, costs 2 coins: removes one, once per round"]
    n4 --> n6
    n7["Level 3, costs 3 coins: removes all it sees, once per round"]
    n4 --> n7
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 10 Compass, cross and evolution

*Built: `--compass`, `--cross` and `--evolve`.*

### 10.1 Compass

```mermaid
flowchart LR
    n1["North: see"]:::north
    n2["East: test"]:::east
    n3["South: earn"]:::south
    n4["West: check"]:::west
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n1
    n5["--self"]
    n1 --> n5
    n6["--alter"]
    n2 --> n6
    n7["--learn"]
    n3 --> n7
    n8["--self"]
    n4 --> n8
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 10.2 Cross

Each child takes one strand from each parent.

```mermaid
flowchart TD
    n1["You"]:::core
    n2["Partner"]:::core
    n3["North strand: learned"]
    n1 --> n3
    n4["South strand: crafted"]
    n1 --> n4
    n5["East strand"]
    n2 --> n5
    n6["West strand"]
    n2 --> n6
    n7["NW child"]
    n3 --> n7
    n6 --> n7
    n8["NE child"]
    n3 --> n8
    n5 --> n8
    n9["SW child"]
    n4 --> n9
    n6 --> n9
    n10["SE child"]
    n4 --> n10
    n5 --> n10
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 10.3 Evolution

One generation. It repeats 25 times unless you choose another number.

```mermaid
flowchart TD
    n1["12 minds"]
    n2["Each solves the same new quests"]
    n1 --> n2
    n3["Best 4 survive"]
    n2 --> n3
    n4["8 children, each with one gene changed"]
    n3 --> n4
    n4 -->|"next generation"| n1
```

## 11 Commands

*Built.* These are all the options of `cube_quest.py`.

```mermaid
flowchart LR
    n1["python cube_quest.py"]:::core
    n2["Play"]
    n1 --> n2
    n3["--rounds 5: play linked rounds"]
    n2 --> n3
    n4["--blocks: face an attack"]
    n2 --> n4
    n5["--blocks guard: one behavior only"]
    n2 --> n5
    n6["--auto: see it solved"]
    n2 --> n6
    n7["Grow"]
    n1 --> n7
    n8["--self: see your genes"]
    n7 --> n8
    n9["--compass: find the next step"]
    n7 --> n9
    n10["--crane: lift what you missed"]
    n7 --> n10
    n11["--distribution: see what the purse holds"]
    n7 --> n11
    n12["--alter line: test a change"]
    n7 --> n12
    n13["--learn line: practise a gene"]
    n7 --> n13
    n14["Breed"]
    n1 --> n14
    n15["--cross: breed with a partner"]
    n14 --> n15
    n16["--evolve: evolve random minds"]
    n14 --> n16
    n17["--self --evolve: evolve from you"]
    n14 --> n17
    n18["Settings"]
    n1 --> n18
    n19["--seed 7: repeat a run"]
    n18 --> n19
    n20["--purse FILE: choose the save file"]
    n18 --> n20
    n21["Type during a quest"]
    n1 --> n21
    n22["purse"]
    n21 --> n22
    n23["self"]
    n21 --> n23
    n24["smelt guard"]
    n21 --> n24
    n25["spend guard"]
    n21 --> n25
    n26["craft guard"]
    n21 --> n26
    n27["use guard"]
    n21 --> n27
    n28["use threat"]
    n21 --> n28
    n29["q"]
    n21 --> n29
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 12 Inquiry board

*Built: `python inquiry_board.py`*

### 12.1 Task cards

An arrow means the first card unlocks the second. Colors match the cube face of each question, and a right first answer pays 1 ore of that face's metal.

```mermaid
flowchart TD
    n1["1 · Why: the resistor"]:::down
    n2["2 · What: least resistance"]:::west
    n3["3 · What: standard value"]:::west
    n4["4 · What: color bands"]:::west
    n5["5 · Who: eye protection"]:::up
    n6["6 · When: fit the resistor"]:::south
    n7["7 · Where: LED direction"]:::east
    n8["8 · Where: capacitor direction"]:::east
    n9["9 · When: connect the battery"]:::south
    n10["10 · How: current to expect"]:::north
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n6
    n5 --> n6
    n6 --> n7
    n6 --> n8
    n7 --> n9
    n8 --> n9
    n9 --> n10
    n11["Fits: resistor"]
    n6 --> n11
    n12["Fits: LED"]
    n7 --> n12
    n13["Fits: capacitor"]
    n8 --> n13
    n14["Fits: switch, battery"]
    n9 --> n14
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

### 12.2 Parts

The main element that does each part's job, and its place on the cube.

```mermaid
flowchart LR
    n1["Electronic parts"]:::core
    n2["Circuit board"]
    n1 --> n2
    n3["Copper (Cu) at E4"]
    n2 --> n3
    n4["Carries the current between parts"]
    n3 --> n4
    n5["Solder"]
    n1 --> n5
    n6["Tin (Sn) at F5"]
    n5 --> n6
    n7["Joins each part to the board"]
    n6 --> n7
    n8["Battery"]
    n1 --> n8
    n9["Zinc (Zn) at F4"]
    n8 --> n9
    n10["Gives up the electrons that flow"]
    n9 --> n10
    n11["Switch"]
    n1 --> n11
    n12["Silver (Ag) at C8"]
    n11 --> n12
    n13["Makes the contacts that open and close"]
    n12 --> n13
    n14["Resistor"]
    n1 --> n14
    n15["Carbon (C) at B2"]
    n14 --> n15
    n16["Limits the current"]
    n15 --> n16
    n17["Capacitor"]
    n1 --> n17
    n18["Aluminum (Al) at A4"]
    n17 --> n18
    n19["Stores a little charge"]
    n18 --> n19
    n20["LED"]
    n1 --> n20
    n21["Gallium (Ga) at G4"]
    n20 --> n21
    n22["Gives off the light"]
    n21 --> n22
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 13 Operations

*Built: `python operations.py "118 / 10"`*

### 13.1 Four levels

```mermaid
flowchart TD
    n1["Operation: one of five symbols"]
    n2["Procedure: its steps in order"]
    n1 --> n2
    n3["Action: one step done with the numbers"]
    n2 --> n3
    n4["Task: the finished answer, checked"]
    n3 --> n4
```

### 13.2 The five procedures

The symbols are `+`, `*`, `%`, `/` and `-`, in that order. When a number has decimals, `*`, `%` and `/` first turn it into a whole number.

```mermaid
flowchart LR
    n1["Operations"]:::core
    n2["Plus (add): puts amounts together"]
    n1 --> n2
    n3["1 · Line the numbers up by place."]
    n2 --> n3
    n4["2 · Add each column, starting from the right."]
    n2 --> n4
    n5["3 · Carry any ten to the next column."]
    n2 --> n5
    n6["Times (multiply): counts equal groups"]
    n1 --> n6
    n7["1 · Split the second number by place."]
    n6 --> n7
    n8["2 · Multiply the first number by each part."]
    n6 --> n8
    n9["3 · Add the parts together."]
    n6 --> n9
    n10["Percent sign (remainder): finds what is left after equal sharing"]
    n1 --> n10
    n11["1 · Take the digits one at a time, from the left."]
    n10 --> n11
    n12["2 · See how many times the second number fits."]
    n10 --> n12
    n13["3 · Stop after the last digit. What is left is the answer."]
    n10 --> n13
    n14["Slash (divide): shares into equal parts"]
    n1 --> n14
    n15["1 · Take the digits one at a time, from the left."]
    n14 --> n15
    n16["2 · See how many times the second number fits."]
    n14 --> n16
    n17["3 · Join what is left to the next digit."]
    n14 --> n17
    n18["4 · After the last digit, go on with zeros."]
    n14 --> n18
    n19["Minus (subtract): takes one amount from another"]
    n1 --> n19
    n20["1 · Line the numbers up by place."]
    n19 --> n20
    n21["2 · Subtract each column, starting from the right."]
    n19 --> n21
    n22["3 · Borrow a ten if the top digit is too small."]
    n19 --> n22
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 13.3 Metric steps

*Built: `python operations.py "micro(pi)"`*

Each step is a thousandth of the one before.

```mermaid
flowchart TD
    n1["One whole"]:::core
    n2["Milli: one thousandth, .001"]
    n1 -->|"1,000 parts"| n2
    n3["Micro: one millionth, .000001"]
    n2 -->|"1,000 parts"| n3
    n4["Nano: one billionth, .000000001"]
    n3 -->|"1,000 parts"| n4
    n5["Pico: one trillionth, .000000000001"]
    n4 -->|"1,000 parts"| n5
    n6["Femto: one quadrillionth, .000000000000001"]
    n5 -->|"1,000 parts"| n6
    n7["Atto: one quintillionth, .000000000000000001"]
    n6 -->|"1,000 parts"| n7
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 14 Atomic May

*Built: a desktop chat app in [atomic-may/](atomic-may/README.md).*

### 14.1 One message

```mermaid
flowchart TD
    n1["Your message"]
    n2["Mass: a score from its length and the Synthesis slider"]
    n1 --> n2
    n3["Foresight: picks one of three routes"]
    n2 --> n3
    n4["Flower gate: decides whether to react"]
    n3 --> n4
    n5["Monologue: picks unlocked phrases"]
    n4 --> n5
    n6["Saved in the vault"]
    n5 --> n6
    n7["Reply"]
    n6 --> n7
    n8["Cube recall: elements, places and sums"]
    n7 --> n8
    n9["Trait phrases and a joke"]
    n7 --> n9
    n10["Wikipedia recall"]
    n7 --> n10
    n11["Sealed in the ledger, and 2 traits gain 25 XP"]
    n6 -->|"mass 0.75 or more"| n11
    n12["New leaf on the signed Merkle tree"]
    n11 --> n12
```

### 14.2 Flower gate

These directions are the app's own. They differ from the cube faces in tree 2.

```mermaid
flowchart LR
    n1(("Center: who")):::core
    n2["North: when"]
    n1 --> n2
    n3["South: why"]
    n1 --> n3
    n4["West: where"]
    n1 --> n4
    n5["East: what"]
    n1 --> n5
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 14.3 Traits

Five roots hold twelve traits. These are separate from the eight Cube Quest traits.

```mermaid
flowchart LR
    n1["Trait tree"]:::core
    n2["Architect (Ar): Structural Governance & Precision"]
    n1 --> n2
    n3["Obedient: unlocks at 175 XP"]
    n2 --> n3
    n4["Thrifty: unlocks at 200 XP"]
    n2 --> n4
    n5["Clean: unlocks at 225 XP"]
    n2 --> n5
    n6["Stoic (Sto): Boundary Protection & Fortitude"]
    n1 --> n6
    n7["Trustworthy: unlocks at 100 XP"]
    n6 --> n7
    n8["Courteous: unlocks at 150 XP"]
    n6 --> n8
    n9["Brave: unlocks at 200 XP"]
    n6 --> n9
    n10["Empath (Em): Affective Capacitance & Bonding"]
    n1 --> n10
    n11["Loyal: unlocks at 125 XP"]
    n10 --> n11
    n12["Kind: unlocks at 150 XP"]
    n10 --> n12
    n13["Catalyst (Cat): Kinetic Spark & Acceleration"]
    n1 --> n13
    n14["Friendly: unlocks at 100 XP"]
    n13 --> n14
    n15["Cheerful: unlocks at 175 XP"]
    n13 --> n15
    n16["Synthesist (Sy): Cross-Domain Polymathic Integration"]
    n1 --> n16
    n17["Helpful: unlocks at 125 XP"]
    n16 --> n17
    n18["Reverent: unlocks at 250 XP"]
    n16 --> n18
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 14.4 Vault

Where the app keeps its files on your computer.

```mermaid
flowchart LR
    n1["Vault"]:::core
    n2["01-episodic-isotopes/"]
    n1 --> n2
    n3["Every message"]
    n2 --> n3
    n4["02-correlative-notations/"]
    n1 --> n4
    n5["Not used yet"]
    n4 --> n5
    n6["03-bloomed-phrases/"]
    n1 --> n6
    n7["Wikipedia index"]
    n6 --> n7
    n8["04-personality-facets/"]
    n1 --> n8
    n9["People and trait XP"]
    n8 --> n9
    n10["05-archive-amber/"]
    n1 --> n10
    n11["Not used yet"]
    n10 --> n11
    n12[".admin-lock/"]
    n1 --> n12
    n13["Sealed ledger, its signed Merkle tree and its keys"]
    n12 --> n13
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 14.5 Mini wiki GPT

*Built: `node train.js`, in [atomic-may/mini-wiki-gpt/](atomic-may/mini-wiki-gpt/README.md)*

A very small language model. The first tree is how it learns, and the second is how it guesses one letter. Each part has its own picture and equation in [equations/](atomic-may/mini-wiki-gpt/equations/1_letter.md).

```mermaid
flowchart TD
    n1["Text: a Wikipedia dump, a .txt file or the 118 elements"]:::core
    n2["Remove the wiki markup"]
    n1 --> n2
    n3["Mix the articles and number every letter"]
    n2 --> n3
    n4["Learn from nine tenths"]
    n3 --> n4
    n5["Keep back one tenth"]
    n3 --> n5
    n6["Guess the next letter"]:::up
    n4 --> n6
    n7["Loss: how surprised it was"]
    n6 --> n7
    n8["Move every weight a little to do better"]
    n7 --> n8
    n8 -->|"again"| n6
    n9["Every 100 steps, check on the part it has not seen"]
    n8 --> n9
    n5 --> n9
    n10["Save the model"]:::leaf
    n9 -->|"better"| n10
    n11["Stop"]:::south
    n9 -->|"worse 3 times"| n11
    n12["Write, one letter at a time"]:::leaf
    n10 --> n12
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

```mermaid
flowchart TD
    n1["The last 64 letters"]:::core
    n2["Each letter becomes 64 numbers, plus its place"]
    n1 --> n2
    n3["Layer 1: look back at earlier letters, 4 ways at once"]:::up
    n2 --> n3
    n4["Layer 1: think about each letter alone"]
    n3 --> n4
    n5["Layer 2: look back at earlier letters, 4 ways at once"]:::up
    n4 --> n5
    n6["Layer 2: think about each letter alone"]
    n5 --> n6
    n7["A chance for every possible next letter"]
    n6 --> n7
    n8["Pick one: low heat plays safe, high heat takes chances"]:::leaf
    n7 --> n8
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

## 15 Mood Furnace

*Built: `python mood_furnace.py`*

Every element is worth 10, and three fill the furnace. A full set of coins is worth 1800.

### 15.1 Circuit

```mermaid
flowchart TD
    n1["Element: you create it"]:::core
    n2["Function (value): gives the element its worth"]
    n3["Action (load): puts it in the furnace"]
    n4["Trigger (full): fires when the furnace is full"]
    n5["Relay (weight): switches to light or heavy"]
    n6["Relay (rows): switches to matched or mixed"]
    n7["Chip (mood): turns both relays into a mood"]
    n8["Chip (emotion): picks one of the mood's emotions"]
    n9["Furnace (coin): mints the coin and empties the furnace"]
    n1 --> n2
    n1 --> n3
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n4 --> n6
    n5 --> n7
    n6 --> n7
    n4 --> n8
    n7 --> n8
    n7 --> n9
    n8 --> n9
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 15.2 Moods and emotions

Light is under 440 g for one unit of each element. Matched means two or more are from the same row of the periodic table.

```mermaid
flowchart LR
    n1["Full furnace"]:::core
    n2["Bright"]
    n1 -->|"light, matched"| n2
    n3["excited"]
    n2 --> n3
    n4["happy"]
    n2 --> n4
    n5["Steady"]
    n1 -->|"heavy, matched"| n5
    n6["brave"]
    n5 --> n6
    n7["calm"]
    n5 --> n7
    n8["proud"]
    n5 --> n8
    n9["Tense"]
    n1 -->|"light, mixed"| n9
    n10["afraid"]
    n9 --> n10
    n11["angry"]
    n9 --> n11
    n12["nervous"]
    n9 --> n12
    n13["Low"]
    n1 -->|"heavy, mixed"| n13
    n14["bored"]
    n13 --> n14
    n15["lonely"]
    n13 --> n15
    n16["sad"]
    n13 --> n16
    n17["tired"]
    n13 --> n17
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 15.3 Path, trail and road

*Built: `python mood_furnace.py --road calm`*

```mermaid
flowchart TD
    n1["Goal: an emotion"]
    n2["Options, the paths: three elements to choose from"]
    n1 --> n2
    n3["Choice, the trail: the elements so far"]
    n2 --> n3
    n3 -->|"go on, or go back"| n2
    n4["Decision, the road: the furnace fires, and it is final"]
    n3 -->|"third element"| n4
    n5["Mood coin"]
    n4 --> n5
```

### 15.4 Timer

*Built: `python mood_furnace.py --timer`*

One point is one second. Bites and chews are far too short for a computer to time, so they are worked out from the seconds.

```mermaid
flowchart TD
    n1["Year: 365 days, shared by 118 elements"]:::core
    n2["Day: 86,400 seconds"]
    n1 -->|"365 days"| n2
    n3["Full set: 1,800 seconds, or 30 minutes"]
    n2 -->|"48 sets"| n3
    n4["Mood coin: 30 seconds"]
    n3 -->|"60 coins"| n4
    n5["Element: 10 seconds"]
    n4 -->|"3 elements"| n5
    n6["Point: 1 second"]
    n5 -->|"10 points"| n6
    n7["Chew: 8 bites, or a byte"]
    n6 -->|"125 quadrillion chews"| n7
    n8["Bite: 1 atto of a point, or a bit"]
    n7 -->|"8 bites"| n8
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

### 15.5 Blobs and lithium

*Built: `python mood_furnace.py --craft`, then `--lithium`*

Crafting uses only full sets, so spare coins stay in the purse. Burning a lithium runs the timer at double speed for one full set.

```mermaid
flowchart TD
    n1["Full set: 5 coins of each of 12 emotions"]:::core
    n2["Blob"]
    n1 -->|"60 coins, or 180 elements"| n2
    n3["Lithium"]
    n2 -->|"8 blobs, or 1,440 elements"| n3
    n4["Full set in 15 minutes, not 30"]
    n3 -->|"burn 1 with --lithium"| n4
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 16 Elements on the cube

One element in each place: 64 small cubes and 54 face squares make 118. The weights are in [PERIODIC_TABLE.md](PERIODIC_TABLE.md).

```mermaid
flowchart LR
    n1["118 elements"]:::core
    n2["64 small cubes"]
    n1 --> n2
    n3["Layer 1 (Up): elements 1–16"]
    n2 --> n3
    n4["A1 H, B1 He, C1 Li, D1 Be"]
    n3 --> n4
    n5["A2 B, B2 C, C2 N, D2 O"]
    n3 --> n5
    n6["A3 F, B3 Ne, C3 Na, D3 Mg"]
    n3 --> n6
    n7["A4 Al, B4 Si, C4 P, D4 S"]
    n3 --> n7
    n8["Layer 2: elements 17–32"]
    n2 --> n8
    n9["E1 Cl, F1 Ar, G1 K, H1 Ca"]
    n8 --> n9
    n10["E2 Sc, F2 Ti, G2 V, H2 Cr"]
    n8 --> n10
    n11["E3 Mn, F3 Fe, G3 Co, H3 Ni"]
    n8 --> n11
    n12["E4 Cu, F4 Zn, G4 Ga, H4 Ge"]
    n8 --> n12
    n13["Layer 3: elements 33–48"]
    n2 --> n13
    n14["A5 As, B5 Se, C5 Br, D5 Kr"]
    n13 --> n14
    n15["A6 Rb, B6 Sr, C6 Y, D6 Zr"]
    n13 --> n15
    n16["A7 Nb, B7 Mo, C7 Tc, D7 Ru"]
    n13 --> n16
    n17["A8 Rh, B8 Pd, C8 Ag, D8 Cd"]
    n13 --> n17
    n18["Layer 4 (Down): elements 49–64"]
    n2 --> n18
    n19["E5 In, F5 Sn, G5 Sb, H5 Te"]
    n18 --> n19
    n20["E6 I, F6 Xe, G6 Cs, H6 Ba"]
    n18 --> n20
    n21["E7 La, F7 Ce, G7 Pr, H7 Nd"]
    n18 --> n21
    n22["E8 Pm, F8 Sm, G8 Eu, H8 Gd"]
    n18 --> n22
    n23["54 face squares"]
    n1 --> n23
    n24["Up: elements 65–73"]:::up
    n23 --> n24
    n25["1 Tb, 2 Dy, 3 Ho"]
    n24 --> n25
    n26["4 Er, 5 Tm, 6 Yb"]
    n24 --> n26
    n27["7 Lu, 8 Hf, 9 Ta"]
    n24 --> n27
    n28["West: elements 74–82"]:::west
    n23 --> n28
    n29["1 W, 2 Re, 3 Os"]
    n28 --> n29
    n30["4 Ir, 5 Pt, 6 Au"]
    n28 --> n30
    n31["7 Hg, 8 Tl, 9 Pb"]
    n28 --> n31
    n32["South: elements 83–91"]:::south
    n23 --> n32
    n33["1 Bi, 2 Po, 3 At"]
    n32 --> n33
    n34["4 Rn, 5 Fr, 6 Ra"]
    n32 --> n34
    n35["7 Ac, 8 Th, 9 Pa"]
    n32 --> n35
    n36["East: elements 92–100"]:::east
    n23 --> n36
    n37["1 U, 2 Np, 3 Pu"]
    n36 --> n37
    n38["4 Am, 5 Cm, 6 Bk"]
    n36 --> n38
    n39["7 Cf, 8 Es, 9 Fm"]
    n36 --> n39
    n40["Down: elements 101–109"]:::down
    n23 --> n40
    n41["1 Md, 2 No, 3 Lr"]
    n40 --> n41
    n42["4 Rf, 5 Db, 6 Sg"]
    n40 --> n42
    n43["7 Bh, 8 Hs, 9 Mt"]
    n40 --> n43
    n44["North: elements 110–118"]:::north
    n23 --> n44
    n45["1 Ds, 2 Rg, 3 Cn"]
    n44 --> n45
    n46["4 Nh, 5 Fl, 6 Mc"]
    n44 --> n46
    n47["7 Lv, 8 Ts, 9 Og"]
    n44 --> n47
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

## 17 Repository files

The two English folders are drawn in trees 18 and 19.

```mermaid
flowchart LR
    n1["Locked-chess-official.io/"]:::core
    n2["atomic-may/"]
    n1 --> n2
    n3["assets/"]
    n2 --> n3
    n4["icon.ico"]
    n3 --> n4
    n5["engine/"]
    n2 --> n5
    n6["cube-knowledge.js"]
    n5 --> n6
    n7["flower-gate-engine.js"]
    n5 --> n7
    n8["ledger-tree.js"]
    n5 --> n8
    n9["map-word-groups.js"]
    n5 --> n9
    n10["memory-etcher.js"]
    n5 --> n10
    n11["merkle-tree.js"]
    n5 --> n11
    n12["prompt-theory-foresight.js"]
    n5 --> n12
    n13["psfs-core.js"]
    n5 --> n13
    n14["reaction-trigger-gate.js"]
    n5 --> n14
    n15["subconscious-monologue.js"]
    n5 --> n15
    n16["trait-tree-registry.js"]
    n5 --> n16
    n17["verify-ledger.js"]
    n5 --> n17
    n18["wiki-corpus-ingestor.js"]
    n5 --> n18
    n19["mini-wiki-gpt/"]
    n2 --> n19
    n20["equations/"]
    n19 --> n20
    n21["1_letter.md"]
    n20 --> n21
    n22["2_norm.md"]
    n20 --> n22
    n23["3_head.md"]
    n20 --> n23
    n24["4_layer.md"]
    n20 --> n24
    n25["5_chance.md"]
    n20 --> n25
    n26["6_loss.md"]
    n20 --> n26
    n27["7_step.md"]
    n20 --> n27
    n28[".gitignore"]
    n19 --> n28
    n29["model.js"]
    n19 --> n29
    n30["README.md"]
    n19 --> n30
    n31["text.js"]
    n19 --> n31
    n32["train.js"]
    n19 --> n32
    n33["write.js"]
    n19 --> n33
    n34[".gitignore"]
    n2 --> n34
    n35["index.html"]
    n2 --> n35
    n36["main.js"]
    n2 --> n36
    n37["package.json"]
    n2 --> n37
    n38["preload.js"]
    n2 --> n38
    n39["README.md"]
    n2 --> n39
    n40["elemental_english/"]
    n1 --> n40
    n41["english/"]
    n1 --> n41
    n42["fonts/"]
    n1 --> n42
    n43["atkinson-hyperlegible-next.woff2"]
    n42 --> n43
    n44["fredoka.woff2"]
    n42 --> n44
    n45["jetbrains-mono.woff2"]
    n42 --> n45
    n46["LICENSE.txt"]
    n42 --> n46
    n47["lora.woff2"]
    n42 --> n47
    n48["pixelify-sans.woff2"]
    n42 --> n48
    n49["README.md"]
    n42 --> n49
    n50["rubik.woff2"]
    n42 --> n50
    n51["locked_chess_game_module/"]
    n1 --> n51
    n52["__init__.py"]
    n51 --> n52
    n53["locked_chess_game_class.py"]
    n51 --> n53
    n54["locked_chess_game_module.py"]
    n51 --> n54
    n55["Casper.corpus.go"]
    n1 --> n55
    n56["chess_pillars.py"]
    n1 --> n56
    n57["cube_quest.py"]
    n1 --> n57
    n58["dna_ladder.py"]
    n1 --> n58
    n59["elements.csv"]
    n1 --> n59
    n60["EXCEPTION_EXPLAIN.md"]
    n1 --> n60
    n61["Help_in_main().md"]
    n1 --> n61
    n62["INDEX.md"]
    n1 --> n62
    n63["inquiry_board.py"]
    n1 --> n63
    n64["it_function.js"]
    n1 --> n64
    n65["it_function.py"]
    n1 --> n65
    n66["it_words.js"]
    n1 --> n66
    n67["letter_faces.py"]
    n1 --> n67
    n68["logic_gates.py"]
    n1 --> n68
    n69["merkle_tree.py"]
    n1 --> n69
    n70["mood_furnace.py"]
    n1 --> n70
    n71["operations.py"]
    n1 --> n71
    n72["PERIODIC_TABLE.md"]
    n1 --> n72
    n73["point_of_view.py"]
    n1 --> n73
    n74["POLARITY.md"]
    n1 --> n74
    n75["polarity.py"]
    n1 --> n75
    n76["rawling_mates.py"]
    n1 --> n76
    n77["README.md"]
    n1 --> n77
    n78["REASONING.md"]
    n1 --> n78
    n79["sentence_sorter.py"]
    n1 --> n79
    n80["string_define.py"]
    n1 --> n80
    n81["switchboard.py"]
    n1 --> n81
    n82["tree_page.py"]
    n1 --> n82
    n83["trees.html"]
    n1 --> n83
    n84["TREES.md"]
    n1 --> n84
    n85["WORD_BONDS.md"]
    n1 --> n85
    n86["word_bonds.py"]
    n1 --> n86
    n87["word_class.py"]
    n1 --> n87
    n88["word_engine.py"]
    n1 --> n88
    n89["word_garden.py"]
    n1 --> n89
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 18 English word types

Words sorted by what they are. Each `.txt` file is one word list.

```mermaid
flowchart LR
    n1["english/"]:::core
    n2["adjectives/"]
    n1 --> n2
    n3["age.txt"]
    n2 --> n3
    n4["color.txt"]
    n2 --> n4
    n5["feeling.txt"]
    n2 --> n5
    n6["material.txt"]
    n2 --> n6
    n7["quality.txt"]
    n2 --> n7
    n8["shape.txt"]
    n2 --> n8
    n9["size.txt"]
    n2 --> n9
    n10["adverbs/"]
    n1 --> n10
    n11["degree.txt"]
    n10 --> n11
    n12["frequency.txt"]
    n10 --> n12
    n13["manner.txt"]
    n10 --> n13
    n14["place.txt"]
    n10 --> n14
    n15["question.txt"]
    n10 --> n15
    n16["time.txt"]
    n10 --> n16
    n17["conjunctions/"]
    n1 --> n17
    n18["cause.txt"]
    n17 --> n18
    n19["condition.txt"]
    n17 --> n19
    n20["contrast.txt"]
    n17 --> n20
    n21["joining.txt"]
    n17 --> n21
    n22["time.txt"]
    n17 --> n22
    n23["determiners/"]
    n1 --> n23
    n24["articles.txt"]
    n23 --> n24
    n25["demonstratives.txt"]
    n23 --> n25
    n26["numbers.txt"]
    n23 --> n26
    n27["possessives.txt"]
    n23 --> n27
    n28["quantifiers.txt"]
    n23 --> n28
    n29["interjections/"]
    n1 --> n29
    n30["feeling.txt"]
    n29 --> n30
    n31["greeting.txt"]
    n29 --> n31
    n32["response.txt"]
    n29 --> n32
    n33["nouns/"]
    n1 --> n33
    n34["ideas.txt"]
    n33 --> n34
    n35["people.txt"]
    n33 --> n35
    n36["places.txt"]
    n33 --> n36
    n37["quests.txt"]
    n33 --> n37
    n38["things.txt"]
    n33 --> n38
    n39["times.txt"]
    n33 --> n39
    n40["prepositions/"]
    n1 --> n40
    n41["direction.txt"]
    n40 --> n41
    n42["place.txt"]
    n40 --> n42
    n43["relation.txt"]
    n40 --> n43
    n44["time.txt"]
    n40 --> n44
    n45["pronouns/"]
    n1 --> n45
    n46["demonstrative.txt"]
    n45 --> n46
    n47["indefinite.txt"]
    n45 --> n47
    n48["object.txt"]
    n45 --> n48
    n49["possessive.txt"]
    n45 --> n49
    n50["question.txt"]
    n45 --> n50
    n51["reflexive.txt"]
    n45 --> n51
    n52["subject.txt"]
    n45 --> n52
    n53["verbs/"]
    n1 --> n53
    n54["action.txt"]
    n53 --> n54
    n55["being.txt"]
    n53 --> n55
    n56["helping.txt"]
    n53 --> n56
    n57["movement.txt"]
    n53 --> n57
    n58["sensing.txt"]
    n53 --> n58
    n59["speaking.txt"]
    n53 --> n59
    n60["thinking.txt"]
    n53 --> n60
    n61["README.md"]
    n1 --> n61
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
```

## 19 Elemental English

The same language sorted by the question it answers. Colors match the cube faces.

```mermaid
flowchart LR
    n1["elemental_english/"]:::core
    n2["0_core/"]:::core
    n1 --> n2
    n3["letters/"]
    n2 --> n3
    n4["consonants.txt"]
    n3 --> n4
    n5["vowels.txt"]
    n3 --> n5
    n6["sounds/"]
    n2 --> n6
    n7["consonants.txt"]
    n6 --> n7
    n8["vowels.txt"]
    n6 --> n8
    n9["word_parts/"]
    n2 --> n9
    n10["leaf.txt"]
    n9 --> n10
    n11["prefix.txt"]
    n9 --> n11
    n12["root.txt"]
    n9 --> n12
    n13["suffix.txt"]
    n9 --> n13
    n14["1_gold_WHO/"]:::up
    n1 --> n14
    n15["pronouns/"]
    n14 --> n15
    n16["object.txt"]
    n15 --> n16
    n17["possessive.txt"]
    n15 --> n17
    n18["subject.txt"]
    n15 --> n18
    n19["names.txt"]
    n14 --> n19
    n20["person_nouns.txt"]
    n14 --> n20
    n21["2_nickel_WHAT/"]:::west
    n1 --> n21
    n22["thing_nouns/"]
    n21 --> n22
    n23["abstract.txt"]
    n22 --> n23
    n24["concrete.txt"]
    n22 --> n24
    n25["adjectives.txt"]
    n21 --> n25
    n26["determiners.txt"]
    n21 --> n26
    n27["numbers.txt"]
    n21 --> n27
    n28["3_mercury_WHEN/"]:::south
    n1 --> n28
    n29["tense/"]
    n28 --> n29
    n30["future.txt"]
    n29 --> n30
    n31["past.txt"]
    n29 --> n31
    n32["present.txt"]
    n29 --> n32
    n33["conditions.txt"]
    n28 --> n33
    n34["time_links.txt"]
    n28 --> n34
    n35["time_words.txt"]
    n28 --> n35
    n36["4_titanium_WHERE/"]:::east
    n1 --> n36
    n37["direction.txt"]
    n36 --> n37
    n38["place_nouns.txt"]
    n36 --> n38
    n39["place_words.txt"]
    n36 --> n39
    n40["position.txt"]
    n36 --> n40
    n41["5_silver_WHY/"]:::down
    n1 --> n41
    n42["arguments.txt"]
    n41 --> n42
    n43["cause.txt"]
    n41 --> n43
    n44["contrast.txt"]
    n41 --> n44
    n45["purpose.txt"]
    n41 --> n45
    n46["relation.txt"]
    n41 --> n46
    n47["result.txt"]
    n41 --> n47
    n48["6_tungsten_HOW/"]:::north
    n1 --> n48
    n49["sentences/"]
    n48 --> n49
    n50["command.txt"]
    n49 --> n50
    n51["exclamation.txt"]
    n49 --> n51
    n52["question.txt"]
    n49 --> n52
    n53["statement.txt"]
    n49 --> n53
    n54["verbs/"]
    n48 --> n54
    n55["action.txt"]
    n54 --> n55
    n56["being.txt"]
    n54 --> n56
    n57["helping.txt"]
    n54 --> n57
    n58["joiners.txt"]
    n48 --> n58
    n59["manner.txt"]
    n48 --> n59
    n60["punctuation.txt"]
    n48 --> n60
    n61["README.md"]
    n1 --> n61
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef down fill:#1e6b34,stroke:#7a4a21,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef north fill:#b3261e,stroke:#ffffff,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

## 20 Switchboard

*Built: `python switchboard.py`, or `--wires` for this list.*

Blue programs earn ore, green ones grow something, and black ones are tools. Chess Pillars and the DNA Ladder start from the board but need nothing from the others.

```mermaid
flowchart LR
    n1["Purse"]:::core
    n2["Cube Quest"]:::up
    n3["Inquiry Board"]:::up
    n4["Operations"]:::up
    n5["Rawling Mates"]:::up
    n6["Word Class"]:::up
    n7["Mood Furnace"]:::leaf
    n8["Word Garden"]:::leaf
    n9["Chess Pillars"]:::south
    n10["DNA Ladder"]:::south
    n11["It Function"]:::south
    n12["Letter Faces"]:::south
    n13["Logic Gates"]:::south
    n14["Merkle Tree"]:::south
    n15["Point of View"]:::south
    n16["Polarity"]:::south
    n17["Sentence Sorter"]:::south
    n18["String Define"]:::south
    n19["Word Bonds"]:::south
    n20["Word Engine"]:::south
    n2 -->|"ore"| n1
    n3 -->|"ore"| n1
    n4 -->|"ore"| n1
    n5 -->|"ore"| n1
    n6 -->|"ore"| n1
    n1 -->|"ore"| n2
    n2 -->|"trait coins, levels and genes"| n1
    n1 -->|"ore"| n8
    n8 -->|"leaves and trait coins"| n1
    n7 -->|"mood coins, blobs and lithium"| n1
    n1 -->|"lithium, to run the timer faster"| n7
    n4 -->|"sums"| n7
    n17 -->|"word lists"| n18
    n17 -->|"labelled words"| n15
    n19 -->|"verbs"| n15
    n20 -->|"spelling"| n15
    n17 -->|"labelled words"| n19
    n15 -->|"1st, 2nd or 3rd person"| n18
    n6 -->|"classes"| n18
    n20 -->|"word parts"| n18
    n19 -->|"clauses, junctions and charge"| n18
    n12 -->|"letter numbers"| n18
    n16 -->|"plus or minus"| n18
    n17 -->|"labelled words"| n16
    n19 -->|"verbs"| n16
    n20 -->|"word parts"| n16
    n13 -->|"gates and charts"| n16
    n17 -->|"labelled words"| n11
    n16 -->|"plus or minus"| n11
    n15 -->|"I, you and they"| n11
    n19 -->|"verbs and junctions"| n11
    n20 -->|"roots and spelling"| n11
    n12 -->|"letter numbers"| n11
    n4 -->|"numbers in words"| n11
    n7 -->|"the elements"| n11
    n14 -->|"fingerprints"| n11
    n13 -->|"charts"| n11
    n17 -->|"word lists"| n20
    n17 -->|"word lists"| n6
    n20 -->|"word parts"| n6
    n20 -->|"trees"| n8
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

## 21 Merkle tree

*Built: `python merkle_tree.py crane lift laugh family wacky --prove lift`*

Each box above the leaves is the fingerprint of the two below it. To prove the blue leaf is in the tree, you need only the three tan fingerprints. `--seal` grows a tree like this from every program and word list, and `--check` shows which have changed.

```mermaid
flowchart TD
    n1["Root 8fecf9e4"]:::core
    n2["Branch 392b2009"]:::bark
    n1 --> n2
    n3["Branch b4d7d298"]:::bark
    n2 --> n3
    n4["Leaf 5322301d: crane"]:::branch
    n3 --> n4
    n5["Leaf e33c0801: lift"]:::up
    n3 --> n5
    n6["Branch 86cb00c7"]:::branch
    n2 --> n6
    n7["Leaf c9239a89: laugh"]:::leaf
    n6 --> n7
    n8["Leaf 68c9b78d: family"]:::leaf
    n6 --> n8
    n9["Leaf 065bb98f: wacky"]:::branch
    n1 --> n9
    classDef bark fill:#7a4a21,stroke:#3b2411,color:#ffffff
    classDef branch fill:#b98650,stroke:#5c3a18,color:#1a1a1a
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
```

## 22 Casper corpus

*Built: `go run Casper.corpus.go`, or `-show 8` to read some of each.*

Casper is a chat program that trains on your own computer. Each of his agents has a brain of its own, and this Go program writes the lessons for each one. He is not in this repository.

```mermaid
flowchart LR
    n1["Casper.corpus.go"]:::core
    n2["Chat agent"]:::up
    n1 --> n2
    n3["Word classes and elements"]
    n2 --> n3
    n4["Junctions and definitions"]
    n2 --> n4
    n5["Points of view and DNA"]
    n2 --> n5
    n6["Your own text files"]
    n2 --> n6
    n7["Code agent"]:::leaf
    n1 --> n7
    n8["44 functions in Python"]
    n7 --> n8
    n9["The same 44 in PowerShell"]
    n7 --> n9
    n10["Math agent"]:::east
    n1 --> n10
    n11["Cube, chess and DNA sums"]
    n10 --> n11
    n12["Weights, time and protons"]
    n10 --> n12
    n13["Write agent"]:::south
    n1 --> n13
    n14["Points of view and tenses"]
    n13 --> n14
    n15["Joined sentences"]
    n13 --> n15
    n16["Definitions"]
    n13 --> n16
    n17["Model agent"]:::west
    n1 --> n17
    n18["All four sets together"]
    n17 --> n18
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef east fill:#f6d32d,stroke:#d9730d,color:#1a1a1a
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
    classDef south fill:#1a1a1a,stroke:#ffffff,color:#ffffff
    classDef up fill:#1f4fa3,stroke:#000000,color:#ffffff
    classDef west fill:#274b8f,stroke:#800000,color:#ffffff
```

```mermaid
flowchart LR
    n1["Lessons for one agent"]:::core
    n2["A file of their own"]:::leaf
    n1 --> n2
    n3["A new brain that knows only these"]
    n2 --> n3
    n4["Mixed into a dataset he has"]:::leaf
    n1 -->|"-mix"| n4
    n5["The same brain, which goes on learning"]
    n4 --> n5
    classDef core fill:#6b7280,stroke:#374151,color:#ffffff
    classDef leaf fill:#1e6b34,stroke:#0c3a1a,color:#ffffff
```
