# Atomic May

A desktop chat app for Windows, built with Electron. It replies from built-in rules and phrases, not from an AI model, and works offline.

## Run it

You need [Node.js](https://nodejs.org).

```text
cd atomic-may
npm install
npm start
```

## Ask it about the cube

May reads [elements.csv](../elements.csv) from this repository, so a message can include:

| Ask for | Example |
| --- | --- |
| An element | `What is gold?` |
| A cube place | `What is at West 6?` or `C8` |
| A whole-number sum with `+ * % / -` | `118 / 10` |

## Teach it Wikipedia

Press **Teach Wiki Dump**, choose a topic or leave it empty, and pick an unpacked Wikipedia dump (`.xml`). May stores the articles that score 0.75 or more and quotes them when a message mentions them.

The [mini wiki GPT](mini-wiki-gpt/README.md) is separate: a very small language model that learns to write from the same kind of file.

## Verify Ledger

May seals messages and Wikipedia articles with a mass of 0.75 or more in a ledger. Shorter messages are saved but not sealed. Each sealed block is a leaf of a signed Merkle tree, built the same way as [merkle_tree.py](../merkle_tree.py). To check it, open the vault, choose `.admin-lock`, then `upkeep-ledger.audit`, and press **Verify Ed25519 Ledger**.

It reports sealed messages that were edited or deleted, blocks that were changed, added, removed, reordered or signed with a different key, and a tree that was changed or deleted. Sending more messages doesn't hide a problem. A ledger from before the tree was added gets one the next time the app opens, so earlier changes to it may not show.

It can't stop someone who has full use of your files. The signing key is kept in the same folder, so they could sign a new tree, or delete the whole `.admin-lock` folder to start a new ledger. Before you close the app, write down the root it shows. It should be the same when you next open the app, and it changes with every sealed message.

## Known issues

- Archives in `.jsonl` format load nothing, because they are read as XML.
- Until the first message is sealed, the trait tree shows six traits unlocked, but replies use only two.
- The icon is 16×16 pixels. Building the Windows installer needs one of at least 256×256.
