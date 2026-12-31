const fs = require('fs');
const path = require('path');

class PersonalityStoreFileSystem {
  constructor(vaultDir = './psfs-vault') {
    this.vaultDir = vaultDir;
    this.tiers = [
      '01-episodic-isotopes',
      '02-correlative-notations',
      '03-bloomed-phrases',
      '04-personality-facets',
      '05-archive-amber',
      '.admin-lock'
    ];
    this._initVault();
  }

  _initVault() {
    this.tiers.forEach(tier => {
      const dir = path.join(this.vaultDir, tier);
      if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    });
  }

  ingestSpark(content, tags = []) {
    const folder = path.join(this.vaultDir, '01-episodic-isotopes');
    const baseId = `GISO-${Date.now()}`;
    let sparkId = baseId;     // two messages can arrive in the same millisecond
    for (let n = 2; fs.existsSync(path.join(folder, `${sparkId}.json`)); n++) sparkId = `${baseId}-${n}`;
    const record = {
      id: sparkId,
      content,
      tags,
      createdAt: new Date().toISOString()
    };
    const outPath = path.join(folder, `${sparkId}.json`);
    fs.writeFileSync(outPath, JSON.stringify(record, null, 2));
    return sparkId;
  }
}

module.exports = { PersonalityStoreFileSystem };