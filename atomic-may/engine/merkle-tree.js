const crypto = require('crypto');

// A Merkle tree with the same rules as merkle_tree.py (RFC 6962): leaves and branches are
// hashed with different first bytes, and the left side takes the largest power of 2 below
// the number of leaves. A mark is a SHA-256 fingerprint, as a Buffer.

const sha256 = (...parts) => {
  const hash = crypto.createHash('sha256');
  parts.forEach(part => hash.update(part));
  return hash.digest();
};

const leafMark = data => sha256(Buffer.from([0]), data);
const branchMark = (left, right) => sha256(Buffer.from([1]), left, right);

function halfway(count) {
  let left = 1;
  while (left * 2 < count) left *= 2;
  return left;
}

function rootOf(marks) {
  if (marks.length === 0) return sha256();
  if (marks.length === 1) return marks[0];
  const at = halfway(marks.length);
  return branchMark(rootOf(marks.slice(0, at)), rootOf(marks.slice(at)));
}

// The marks that lead from leaf number `at` up to the root.
function prove(marks, at) {
  if (marks.length <= 1) return [];
  const half = halfway(marks.length);
  const left = marks.slice(0, half);
  const right = marks.slice(half);
  return at < half
    ? [...prove(left, at), { side: 'right', mark: rootOf(right) }]
    : [...prove(right, at - half), { side: 'left', mark: rootOf(left) }];
}

// Work up from a leaf, using only the proof. A true proof ends at the root.
function follow(mark, steps) {
  return steps.reduce((at, step) =>
    (step.side === 'right' ? branchMark(at, step.mark) : branchMark(step.mark, at)), mark);
}

module.exports = { leafMark, rootOf, prove, follow };
