# Font pack

Six open fonts, one for each face of the cube. `trees.html` uses them, and its Font menu switches between them.

| Face | Font | Good for | File |
| --- | --- | --- | --- |
| Up | Rubik | Everything. The page starts with it | [rubik.woff2](rubik.woff2) |
| Down | Pixelify Sans | Blocks and games | [pixelify-sans.woff2](pixelify-sans.woff2) |
| North | Lora | Long text, like a book | [lora.woff2](lora.woff2) |
| South | JetBrains Mono | Code and numbers in columns | [jetbrains-mono.woff2](jetbrains-mono.woff2) |
| East | Fredoka | Friendly, round titles | [fredoka.woff2](fredoka.woff2) |
| West | Atkinson Hyperlegible Next | Letters that are hard to mix up | [atkinson-hyperlegible-next.woff2](atkinson-hyperlegible-next.woff2) |

Which font goes with which face is a choice made for this project.

## Use one in another page

```css
@font-face {
  font-family: "Rubik";
  src: url("fonts/rubik.woff2") format("woff2");
  font-weight: 300 900;
}
body { font-family: "Rubik", sans-serif; }
```

Each file holds the Latin letters, in every weight from light to bold that the font has. They come from [Fontsource](https://fontsource.org) unchanged.

The fonts are free to use, share and build into other work under the SIL Open Font License. Keep [LICENSE.txt](LICENSE.txt) with them.
