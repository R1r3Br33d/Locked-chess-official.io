# 4 Layer

```text
  x ─┬─────────────────────► + ─┬──────────────────► + ─► out
     │                       ▲  │                    ▲
     └► norm ► 4 heads ► join┘  └► norm ► up ► down ─┘
```

```math
\begin{aligned}
y &= x + [\,h^1\ h^2\ h^3\ h^4\,]\, J \\[4pt]
\text{out} &= y + \max(0,\ \text{norm}(y)\, U)\, D
\end{aligned}
```

First the letters look at each other: the 4 heads are laid side by side and joined by the table *J*. Then each letter thinks alone: *U* widens its 64 numbers to 256, anything below 0 becomes 0, and *D* brings them back to 64.

Both results are added to what came in, so nothing already known is lost. The model has 2 layers, one after the other.

In the code: the loop in `forward` in [model.js](../model.js).

Next: [5 Chance](5_chance.md)
