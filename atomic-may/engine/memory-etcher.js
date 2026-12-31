const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const EventEmitter = require('events');
const { blockMark, readTree, writeTree, treePath } = require('./ledger-tree.js');
const { checkBlock } = require('./verify-ledger.js');

class SimFlowersMemoryEtcher extends EventEmitter {
  constructor(vaultDir = './psfs-vault') {
    super();
    this.vaultDir = vaultDir;
    this.ledgerPath = path.join(vaultDir, '.admin-lock', 'upkeep-ledger.audit');
    this.summaryStorePath = path.join(vaultDir, '04-personality-facets', 'who-summaries.json');
    this.privateKeyPath = path.join(vaultDir, '.admin-lock', 'ed25519-private.pem');
    this.publicKeyPath = path.join(vaultDir, '.admin-lock', 'ed25519-public.pem');
    
    this._ensureStructure();
    this._initKeyPair();
    try {
      this._initTree();
    } catch {
      // Damaged files shouldn't stop the app from opening. Verify Ledger reports them.
    }
  }

  _ensureStructure() {
    const amberDir = path.join(this.vaultDir, '05-archive-amber');
    const lockDir = path.dirname(this.ledgerPath);
    if (!fs.existsSync(amberDir)) fs.mkdirSync(amberDir, { recursive: true });
    if (!fs.existsSync(lockDir)) fs.mkdirSync(lockDir, { recursive: true });
    if (!fs.existsSync(this.ledgerPath)) fs.writeFileSync(this.ledgerPath, JSON.stringify([], null, 2));
  }

  _initKeyPair() {
    if (fs.existsSync(this.privateKeyPath) && !fs.existsSync(this.publicKeyPath)) {
      try {
        const publicKey = crypto.createPublicKey(fs.readFileSync(this.privateKeyPath, 'utf8'));
        fs.writeFileSync(this.publicKeyPath, publicKey.export({ type: 'spki', format: 'pem' }));
      } catch {
        // The private key is damaged, so a new pair is made below.
      }
    }
    if (!fs.existsSync(this.privateKeyPath) || !fs.existsSync(this.publicKeyPath)) {
      const { privateKey, publicKey } = crypto.generateKeyPairSync('ed25519', {
        privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
        publicKeyEncoding: { type: 'spki', format: 'pem' }
      });
      fs.writeFileSync(this.privateKeyPath, privateKey);
      fs.writeFileSync(this.publicKeyPath, publicKey);
    }
  }

  _initTree() {
    const lockDir = path.dirname(this.ledgerPath);
    const ledger = JSON.parse(fs.readFileSync(this.ledgerPath, 'utf8'));
    if (!Array.isArray(ledger)) return;

    if (!fs.existsSync(treePath(lockDir))) {
      // Only a new ledger, or one from before there was a tree, gets a new tree. Otherwise
      // the tree was deleted, and making another would hide that.
      const neverHadTree = ledger.length > 0
        ? ledger.every(block => block?.leaf_index === undefined)
        : !this._readStore().global_scout_ledger;     // XP is awarded with the first block
      if (neverHadTree) writeTree(lockDir, ledger.map(blockMark));
      return;
    }

    // If the app was closed after saving a block but before its leaf, add the leaf now.
    const tree = readTree(lockDir);
    const last = ledger[ledger.length - 1];
    if (tree.marks && ledger.length === tree.marks.length + 1) {
      const mark = blockMark(last);
      const { hashValid, signatureValid } = checkBlock(this.vaultDir, last);
      if (hashValid && signatureValid && !tree.marks.some(leaf => leaf.equals(mark))) {
        writeTree(lockDir, [...tree.marks, mark]);
      }
    }
  }

  etchAndCompileMemory(isotopeId, rawContent, mmlScore, moralCatalysts = ['TRST', 'CRT']) {
    if (mmlScore < 0.75) {
      return {
        status: 'SLOW_MEMORY_ABSORBED',
        message: `Isotope ${isotopeId} retained in episodic buffer (Mass ${mmlScore} < 0.75 threshold).`
      };
    }

    const ledger = JSON.parse(fs.readFileSync(this.ledgerPath, 'utf8'));
    const timestamp = new Date().toISOString();
    const baseId = `BLOCK-${Date.now()}`;
    let blockId = baseId;
    for (let n = 2; ledger.some(block => block?.block_id === blockId); n++) blockId = `${baseId}-${n}`;
    const payloadToHash = `${isotopeId}:${rawContent}:${mmlScore}:${timestamp}`;
    const cryptographicSeal = crypto.createHash('sha256').update(payloadToHash).digest('hex');

    const privateKey = fs.readFileSync(this.privateKeyPath, 'utf8');
    const signature = crypto.sign(null, Buffer.from(cryptographicSeal), privateKey).toString('hex');
    const publicKeyPem = fs.readFileSync(this.publicKeyPath, 'utf8');

    const compiledBlock = {
      block_id: blockId,
      source_isotope: isotopeId,
      cryptographic_hash: cryptographicSeal,
      signature,
      public_key: publicKeyPem,
      molecular_mass: mmlScore,
      awarded_catalysts: moralCatalysts,
      timestamp,
      leaf_index: ledger.length
    };

    ledger.push(compiledBlock);
    fs.writeFileSync(this.ledgerPath, JSON.stringify(ledger, null, 2));

    // Add to the last signed tree, not to a tree of the ledger as it is now. If someone changed
    // the ledger, the next message must not hide it.
    const lockDir = path.dirname(this.ledgerPath);
    const tree = readTree(lockDir);
    if (tree.marks) writeTree(lockDir, [...tree.marks, blockMark(compiledBlock)]);

    const xpTotals = this._awardScoutLawXP(moralCatalysts);

    const compileEventPayload = {
      blockId,
      cryptographicSeal,
      signature,
      awardedCatalysts: moralCatalysts,
      xpTotals,
      timestamp
    };

    this.emit('memory-compiled', compileEventPayload);

    return {
      status: 'CRYPTOGRAPHIC_COMPILE_SUCCESS',
      ...compileEventPayload
    };
  }

  _readStore() {
    return fs.existsSync(this.summaryStorePath)
      ? JSON.parse(fs.readFileSync(this.summaryStorePath, 'utf8'))
      : {};
  }

  _awardScoutLawXP(catalysts) {
    const store = this._readStore();
    const globalKey = 'global_scout_ledger';
    if (!store[globalKey]) {
      store[globalKey] = {
        TRST: 100, LOY: 125, HLP: 125, FRD: 100,
        CRT: 150, KND: 150, OBD: 100, CHE: 100,
        THR: 100, BRV: 150, CLN: 100, REV: 100
      };
    }

    catalysts.forEach(cat => {
      const normalized = cat.toUpperCase();
      if (store[globalKey][normalized] !== undefined) {
        store[globalKey][normalized] += 25;
      }
    });

    fs.writeFileSync(this.summaryStorePath, JSON.stringify(store, null, 2));
    return store[globalKey];
  }
}

module.exports = { SimFlowersMemoryEtcher };