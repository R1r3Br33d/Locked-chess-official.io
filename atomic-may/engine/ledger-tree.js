const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { leafMark, rootOf } = require('./merkle-tree.js');

// The signed Merkle tree of the ledger, kept beside it. Each block is one leaf.

const treePath = lockDir => path.join(lockDir, 'ledger-tree.json');
const signedText = (count, root) => Buffer.from(`${count}:${root}`);
const blockMark = block => leafMark(Buffer.from(JSON.stringify(block)));

// Returns { marks, root }, or { problem } if the tree can't be trusted.
function readTree(lockDir) {
  if (!fs.existsSync(treePath(lockDir))) return { problem: 'The signed tree is missing.' };
  try {
    const saved = JSON.parse(fs.readFileSync(treePath(lockDir), 'utf8'));
    const marks = saved.leaves.map(leaf => Buffer.from(leaf, 'hex'));
    const root = rootOf(marks).toString('hex');
    const publicKey = fs.readFileSync(path.join(lockDir, 'ed25519-public.pem'), 'utf8');
    const signature = Buffer.from(saved.signature, 'hex');
    if (root === saved.root && crypto.verify(null, signedText(marks.length, root), publicKey, signature)) {
      return { marks, root };
    }
  } catch {}
  return { problem: 'The signed tree was changed, or signed with a different key.' };
}

function writeTree(lockDir, marks) {
  const root = rootOf(marks).toString('hex');
  const privateKey = fs.readFileSync(path.join(lockDir, 'ed25519-private.pem'), 'utf8');
  const signature = crypto.sign(null, signedText(marks.length, root), privateKey).toString('hex');
  const leaves = marks.map(mark => mark.toString('hex'));
  fs.writeFileSync(treePath(lockDir), JSON.stringify({ root, signature, leaves }, null, 2));
}

module.exports = { blockMark, readTree, writeTree, treePath };
