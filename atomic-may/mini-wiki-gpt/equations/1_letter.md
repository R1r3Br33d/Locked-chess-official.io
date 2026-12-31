# 1 Letter

```text
     G           1st
     ▼            ▼
  ▂ ▅ ▁ ▇   +   ▃ ▁ ▆ ▂   =   x
```

```math
x_t = E_{\text{letter } t} + P_t
```

Every letter has a row of 64 numbers in the table *E*, and every place has one in the table *P*. Adding the two rows tells the model which letter it is and where it stands.

In the code: the start of `forward` in [model.js](../model.js).

Next: [2 Norm](2_norm.md)
