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

## Known issues

- **Teach Wiki Dump** can't start, because Electron doesn't support the `prompt()` boxes it opens with.
- After Wikipedia articles are loaded, **Verify Ledger** reports a breach even when nothing was changed.
- **Verify Ledger** notices an edited message, but not one re-signed with a new key, and an emptied ledger passes. Don't rely on it as proof.
- Archives in `.jsonl` format load nothing, because they are read as XML.
- `verify-merkle-seal` in `main.js` reports any block it finds as valid without checking it. No button uses it.
- Until the first message is sealed, the trait tree shows six traits unlocked, but replies use only two.
- The icon is 16×16 pixels. Building the Windows installer needs one of at least 256×256.
