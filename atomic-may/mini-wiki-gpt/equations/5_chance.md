# 5 Chance

```text
  score            chance
    3    ─────►    ███████   67%
    2    ─────►    ██        24%
    1    ─────►    █          9%
```

```math
s_i = \text{norm}(x_t) \cdot E_i \qquad\qquad p_i = \frac{e^{\,s_i / \text{heat}}}{\sum_j e^{\,s_j / \text{heat}}}
```

Every letter it knows gets a score *s*, by comparing the last layer's numbers with that letter's row in *E*. The scores become chances *p* that add up to 1.

A low heat makes the likeliest letter even likelier. A high heat evens them out. While it learns, the heat is 1.

In the code: `softmax` and `next` in [model.js](../model.js).

Next: [6 Loss](6_loss.md)
