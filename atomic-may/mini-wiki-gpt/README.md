# Mini Wiki GPT

A very small language model that learns to write from Wikipedia articles, one letter at a time. It needs only [Node.js](https://nodejs.org) 18.3 or newer, with nothing to install, and works offline.

## Practise

```text
cd atomic-may/mini-wiki-gpt
node train.js
node write.js "Gold is"
```

With no file, it practises on 118 short articles about the elements, made from [elements.csv](../../elements.csv). It took about a minute on a computer with 4 processors.

## Teach it Wikipedia

1. Download a dump from [dumps.wikimedia.org](https://dumps.wikimedia.org/simplewiki/latest/). Simple English is the smallest useful one: `simplewiki-latest-pages-articles.xml.bz2`.
2. Unpack it, so the name ends in `.xml`. On Windows, [7-Zip](https://www.7-zip.org) opens `.bz2` files.
3. Run `node train.js --model wiki.json simplewiki-latest-pages-articles.xml`
4. Run `node write.js --model wiki.json "Chess is"`

It reads the first 500 articles. Give it more with `--articles 5000 --steps 10000`, which takes longer. A `.txt` file works too. Press Ctrl+C to stop early and keep the best model so far.

Add `--help` to either command to see every option.

## What to expect

It learns to guess the next letter, which is what a big GPT does with pieces of words. It is thousands of times smaller, so it learns spelling and the shape of sentences, not facts. **Whatever it writes is made up.**

It prints a loss as it learns: how surprised it is by the next letter, so lower is better. A tenth of the text is kept back to check it with, and it stops when it no longer improves on that part.

## The files

| File | What it does |
| --- | --- |
| [text.js](text.js) | Reads articles, removes the wiki markup and lists the letters |
| [model.js](model.js) | The model: guesses the next letter, and works out how to guess better |
| [train.js](train.js) | Teaches a new model and saves the best one |
| [write.js](write.js) | Writes with a saved model |

Atomic May doesn't use this model yet. The **Teach Wiki Dump** button in the app stores articles for looking up instead.
