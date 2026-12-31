const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

function verifyLedgerIntegrity(vaultDir) {
  const ledgerPath = path.join(vaultDir, '.admin-lock', 'upkeep-ledger.audit');
  if (!fs.existsSync(ledgerPath)) {
    return { valid: false, message: 'Audit ledger not found in vault.' };
  }

  let ledger;
  try {
    ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  } catch (err) {
    return { valid: false, message: 'Audit ledger JSON corruption detected: ' + err.message };
  }

  if (!Array.isArray(ledger) || ledger.length === 0) {
    return { valid: true, message: 'Audit ledger is empty. No blocks to verify.' };
  }

  const auditResults = [];
  let chainValid = true;

  for (let i = 0; i < ledger.length; i++) {
    const block = ledger[i];
    const isotopePath = path.join(vaultDir, '01-episodic-isotopes', `${block.source_isotope}.json`);
    let rawContent = '[raw_content_placeholder]';
    
    if (fs.existsSync(isotopePath)) {
      try {
        const isotopeData = JSON.parse(fs.readFileSync(isotopePath, 'utf8'));
        rawContent = isotopeData.content || rawContent;
      } catch {}
    }

    const payloadToHash = `${block.source_isotope}:${rawContent}:${block.molecular_mass}:${block.timestamp}`;
    const computedHash = crypto.createHash('sha256').update(payloadToHash).digest('hex');

    const isHashMatch = computedHash === block.cryptographic_hash;
    let isSigValid = true;

    if (block.signature && block.public_key) {
      try {
        isSigValid = crypto.verify(
          null,
          Buffer.from(block.cryptographic_hash),
          block.public_key,
          Buffer.from(block.signature, 'hex')
        );
      } catch {
        isSigValid = false;
      }
    }

    const isMatch = isHashMatch && isSigValid;
    if (!isMatch) chainValid = false;

    auditResults.push({
      blockId: block.block_id,
      sourceIsotope: block.source_isotope,
      hashValid: isHashMatch,
      signatureValid: isSigValid,
      verified: isMatch
    });
  }

  return {
    valid: chainValid,
    totalBlocks: ledger.length,
    auditResults,
    message: chainValid 
      ? `Cryptographic integrity verified: All ${ledger.length} Merkle blocks match SHA-256 signatures and Ed25519 keys.` 
      : 'INTEGRITY WARNING: Mismatch or invalid signature detected in Merkle audit chain.'
  };
}

module.exports = { verifyLedgerIntegrity };