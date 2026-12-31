const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const EventEmitter = require('events');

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
  }

  _ensureStructure() {
    const amberDir = path.join(this.vaultDir, '05-archive-amber');
    const lockDir = path.dirname(this.ledgerPath);
    if (!fs.existsSync(amberDir)) fs.mkdirSync(amberDir, { recursive: true });
    if (!fs.existsSync(lockDir)) fs.mkdirSync(lockDir, { recursive: true });
    if (!fs.existsSync(this.ledgerPath)) fs.writeFileSync(this.ledgerPath, JSON.stringify([], null, 2));
  }

  _initKeyPair() {
    if (!fs.existsSync(this.privateKeyPath) || !fs.existsSync(this.publicKeyPath)) {
      const { privateKey, publicKey } = crypto.generateKeyPairSync('ed25519', {
        privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
        publicKeyEncoding: { type: 'spki', format: 'pem' }
      });
      fs.writeFileSync(this.privateKeyPath, privateKey);
      fs.writeFileSync(this.publicKeyPath, publicKey);
    }
  }

  etchAndCompileMemory(isotopeId, rawContent, mmlScore, moralCatalysts = ['TRST', 'CRT']) {
    if (mmlScore < 0.75) {
      return {
        status: 'SLOW_MEMORY_ABSORBED',
        message: `Isotope ${isotopeId} retained in episodic buffer (Mass ${mmlScore} < 0.75 threshold).`
      };
    }

    const timestamp = new Date().toISOString();
    const blockId = `BLOCK-${Date.now()}`;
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
      timestamp
    };

    const ledger = JSON.parse(fs.readFileSync(this.ledgerPath, 'utf8'));
    ledger.push(compiledBlock);
    fs.writeFileSync(this.ledgerPath, JSON.stringify(ledger, null, 2));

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

  _awardScoutLawXP(catalysts) {
    const store = fs.existsSync(this.summaryStorePath)
      ? JSON.parse(fs.readFileSync(this.summaryStorePath, 'utf8'))
      : {};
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