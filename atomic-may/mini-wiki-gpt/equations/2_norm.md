# 2 Norm

```text
  █
  █   ▅              ▅
  █ ▂ █ ▄    ──►     █ ▁ ▅ ▃
  any size           a steady size
```

```math
\text{norm}(x)_i = g_i \, \frac{x_i - \bar{x}}{\sqrt{\tfrac{1}{64} \sum_j (x_j - \bar{x})^2 + 0.00001}}
```

Take away the average *x̄*, then divide by the spread. This stops the numbers from growing or fading as they pass through the layers. The model learns the gain *g*, one for each of the 64 numbers.

In the code: `norm` in [model.js](../model.js).

Next: [3 Head](3_head.md)
