# 3 Head

```text
  G   o   l   d       i   s
  ▇   ▂   ▁   ▁   ▃   ▅   ▂
  ▲   ▲   ▲   ▲   ▲   ▲   ▲
  └───┴───┴───┴───┴───┴───┤
                          s looks back
```

```math
\begin{aligned}
q_t,\ k_t,\ v_t &= \text{norm}(x_t)\, L \\[4pt]
a_{tu} &= \frac{e^{\,q_t \cdot k_u / \sqrt{16}}}{\sum_{j \le t} e^{\,q_t \cdot k_j / \sqrt{16}}} \qquad u \le t \\[4pt]
h_t &= \sum_{u \le t} a_{tu}\, v_u
\end{aligned}
```

The table *L* gives each letter a query *q* (what it looks for), a key *k* (what it offers) and a value *v* (what it passes on). Where a query matches a key, the attention *a* is high, and more of that value comes through.

A head sees only this letter and earlier ones, never later ones. Each layer has 4 heads of 16 numbers, so it can look at 4 things at once.

In the code: `attend` in [model.js](../model.js).

Next: [4 Layer](4_layer.md)
