const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { prove, follow } = require('./merkle-tree.js');
const { blockMark, readTree } = require('./ledger-tree.js');

function readLedger(vaultDir) {
  const ledgerPath = path.join(vaultDir, '.admin-lock', 'upkeep-ledger.audit');
  if (!fs.existsSync(ledgerPath)) return { problem: 'Audit ledger not found in vault.' };
  try {
    const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
    if (Array.isArray(ledger)) return { ledger };
    return { problem: 'The audit ledger is not a list of blocks.' };
  } catch (err) {
    return { problem: 'Audit ledger JSON corruption detected: ' + err.message };
  }
}

// Does the saved message still match the block, and did this vault's own key sign it?
function checkBlock(vaultDir, block) {
  let hashValid = false;
  let signatureValid = false;
  try {
    const isotopePath = path.join(vaultDir, '01-episodic-isotopes', `${block.source_isotope}.json`);
    const { content } = JSON.parse(fs.readFileSync(isotopePath, 'utf8'));
    const payloadToHash = `${block.source_isotope}:${content}:${block.molecular_mass}:${block.timestamp}`;
    hashValid = crypto.createHash('sha256').update(payloadToHash).digest('hex') === block.cryptographic_hash;
  } catch {}
  try {
    const publicKey = fs.readFileSync(path.join(vaultDir, '.admin-lock', 'ed25519-public.pem'), 'utf8');
    signatureValid = crypto.verify(
      null,
      Buffer.from(block.cryptographic_hash),
      publicKey,
      Buffer.from(block.signature, 'hex')
    );
  } catch {}
  return { hashValid, signatureValid };
}

function verifyLedgerIntegrity(vaultDir) {
  const { ledger, problem } = readLedger(vaultDir);
  if (problem) return { valid: false, message: problem };

  const tree = readTree(path.join(vaultDir, '.admin-lock'));
  const sealed = new Set((tree.marks || []).map(mark => mark.toString('hex')));
  const found = new Set();

  const auditResults = ledger.map(block => {
    const mark = blockMark(block).toString('hex');
    const { hashValid, signatureValid } = checkBlock(vaultDir, block);
    const inTree = sealed.has(mark) && !found.has(mark);    // a copy of a block doesn't count
    found.add(mark);
    return {
      blockId: block?.block_id,
      sourceIsotope: block?.source_isotope,
      hashValid,
      signatureValid,
      inTree,
      verified: hashValid && signatureValid && inTree
    };
  });

  const problems = [];
  const report = (count, text) => { if (count > 0) problems.push(`${text}: ${count}.`); };
  report(auditResults.filter(r => !r.hashValid).length, 'Messages edited or missing');
  report(auditResults.filter(r => !r.signatureValid).length, "Blocks not signed with this vault's key");
  if (tree.problem) {
    problems.push(tree.problem);
  } else {
    // A changed block is one the tree doesn't know, in place of one that has gone.
    const unknown = auditResults.filter(r => !r.inTree).length;
    const gone = [...sealed].filter(mark => !found.has(mark)).length;
    const changed = Math.min(unknown, gone);
    report(changed, 'Blocks changed');
    report(gone - changed, 'Blocks removed');
    report(unknown - changed, 'Blocks added');
    const inOrder = ledger.every((block, i) => tree.marks[i] && blockMark(block).equals(tree.marks[i]));
    if (unknown + gone === 0 && !inOrder) problems.push('The blocks are in a different order.');
  }

  let message = `The ledger has changed since it was sealed. ${problems.join(' ')}`;
  if (problems.length === 0) {
    message = ledger.length === 0
      ? 'Nothing has been sealed yet.'
      : `Sealed messages checked: ${ledger.length}. All match the signed tree. Root: ${tree.root.slice(0, 16)}...`;
  }
  return { valid: problems.length === 0, message, root: tree.root, totalBlocks: ledger.length, auditResults };
}

// Check one block, and give the proof that leads from it to the signed root.
function verifyBlock(vaultDir, blockId) {
  const { ledger, problem } = readLedger(vaultDir);
  if (problem) return { valid: false, reason: problem };
  const block = ledger.find(b => b?.block_id === blockId);
  if (!block) return { valid: false, reason: 'Block ID not found' };
  const tree = readTree(path.join(vaultDir, '.admin-lock'));
  if (tree.problem) return { valid: false, reason: tree.problem };

  const { hashValid, signatureValid } = checkBlock(vaultDir, block);
  if (!hashValid) return { valid: false, reason: 'The message was edited or is missing.' };
  if (!signatureValid) return { valid: false, reason: "The block is not signed with this vault's key." };

  const mark = blockMark(block);
  const at = tree.marks.findIndex(leaf => leaf.equals(mark));
  const steps = at < 0 ? [] : prove(tree.marks, at);
  if (follow(mark, steps).toString('hex') !== tree.root) {
    return { valid: false, reason: 'The block is not in the signed tree.' };
  }
  return {
    valid: true,
    blockId,
    hash: block.cryptographic_hash,
    root: tree.root,
    proof: steps.map(step => ({ side: step.side, mark: step.mark.toString('hex') })),
    message: `${blockId} is in the signed tree.`
  };
}

module.exports = { verifyLedgerIntegrity, verifyBlock, checkBlock };
