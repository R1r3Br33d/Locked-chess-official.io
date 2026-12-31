const fs = require('fs');
const path = require('path');
const readline = require('readline');
const EventEmitter = require('events');

class WikiCorpusIngestor extends EventEmitter {
  constructor(vaultDir, psfs, memoryEtcher) {
    super();
    this.vaultDir = vaultDir;
    this.psfs = psfs;
    this.memoryEtcher = memoryEtcher;
    this.bloomedDir = path.join(vaultDir, '03-bloomed-phrases');
    this.indexPath = path.join(this.bloomedDir, 'wiki-knowledge-index.json');
    this._ensureIndex();
  }

  _ensureIndex() {
    if (!fs.existsSync(this.bloomedDir)) fs.mkdirSync(this.bloomedDir, { recursive: true });
    if (!fs.existsSync(this.indexPath)) {
      fs.writeFileSync(this.indexPath, JSON.stringify({ articles: {} }, null, 2));
    }
  }

  evaluateArticleMass(title, text) {
    const cleanText = text
      .replace(/\{\{[^\}]+\}\}/g, '')
      .replace(/\[\[(?:[^\]]*\|)?([^\]]+)\]\]/g, '$1')
      .replace(/<\/?[^>]+(>|$)/g, '')
      .trim();
    const wordCount = cleanText.split(/\s+/).length;

    const rootSignals = {
      Ar: /\b(architecture|algorithm|protocol|compiler|schema|system|engineering|mathematics|logic)\b/i,
      Sto: /\b(stoic|ethics|law|constitution|security|cryptography|resilience|defense|governance)\b/i,
      Em: /\b(psychology|empathy|community|biology|medicine|care|sociology|humanities)\b/i,
      Cat: /\b(chemistry|physics|energy|kinetic|innovation|discovery|invention|dynamics)\b/i,
      Sy: /\b(thermodynamics|philosophy|ecology|synthesis|linguistics|astronomy|systems theory)\b/i
    };

    const matchedRoots = [];
    for (const [root, regex] of Object.entries(rootSignals)) {
      if (regex.test(title) || regex.test(cleanText.slice(0, 1200))) {
        matchedRoots.push(root);
      }
    }

    const activeRoots = matchedRoots.length > 0 ? matchedRoots : ['Sy'];
    const bondFormula = activeRoots.length >= 2
      ? `${activeRoots[0]}-${activeRoots[1]}`
      : `${activeRoots[0]}-Sy`;

    const catalystMap = {
      Ar: ['OBD', 'CLN'],
      Sto: ['TRST', 'BRV'],
      Em: ['KND', 'LOY'],
      Cat: ['FRD', 'CHE'],
      Sy: ['HLP', 'REV']
    };
    const moralCatalysts = catalystMap[activeRoots[0]] || ['HLP', 'TRST'];

    const lengthFactor = Math.min(0.45, wordCount / 1500);
    const domainBonus = Math.min(0.30, matchedRoots.length * 0.12);
    const mmlScore = Number(Math.min(0.99, 0.30 + lengthFactor + domainBonus).toFixed(2));

    return {
      title,
      abstract: cleanText.slice(0, 650),
      wordCount,
      activeRoots,
      bondFormula,
      moralCatalysts,
      mmlScore
    };
  }

  async ingestMediaWikiXmlDump(xmlPath, { topicFilter = '', maxArticles = 250, minMass = 0.75 } = {}) {
    if (!fs.existsSync(xmlPath)) {
      throw new Error(`MediaWiki XML dump not found at: ${xmlPath}`);
    }

    const fileStream = fs.createReadStream(xmlPath, { encoding: 'utf8' });
    const rl = readline.createInterface({ input: fileStream, crlfDelay: Infinity });
    const filterRegex = topicFilter ? new RegExp(topicFilter, 'i') : null;

    const indexData = JSON.parse(fs.readFileSync(this.indexPath, 'utf8'));
    let scanned = 0;
    let crystallized = 0;
    let absorbed = 0;

    let inPage = false;
    let inText = false;
    let currentTitle = '';
    let currentTextBuffer = [];

    for await (const line of rl) {
      if (crystallized >= maxArticles) break;

      if (line.includes('<page>')) {
        inPage = true;
        currentTitle = '';
        currentTextBuffer = [];
        continue;
      }

      if (line.includes('</page>')) {
        inPage = false;
        scanned++;

        if (currentTitle && currentTextBuffer.length > 0) {
          const fullText = currentTextBuffer.join('\n');
          
          if (!filterRegex || filterRegex.test(currentTitle) || filterRegex.test(fullText.slice(0, 800))) {
            const evalData = this.evaluateArticleMass(currentTitle, fullText);

            if (evalData.mmlScore >= minMass) {
              const content = `[WIKI:${evalData.title}] ${evalData.abstract}`;
              const sparkId = this.psfs.ingestSpark(
                content,
                ['WIKIPEDIA', evalData.bondFormula, ...evalData.activeRoots]
              );

              const compileResult = this.memoryEtcher.etchAndCompileMemory(
                sparkId,
                content,
                evalData.mmlScore,
                evalData.moralCatalysts
              );

              indexData.articles[currentTitle.toLowerCase()] = {
                title: evalData.title,
                abstract: evalData.abstract,
                bondFormula: evalData.bondFormula,
                mmlScore: evalData.mmlScore,
                blockId: compileResult.blockId || null,
                indexedAt: new Date().toISOString()
              };

              crystallized++;
              if (crystallized % 10 === 0) {
                this.emit('progress', { scanned, crystallized, absorbed, latestTitle: currentTitle });
              }
            } else {
              absorbed++;
            }
          }
        }
        continue;
      }

      if (inPage) {
        if (line.includes('<title>')) {
          currentTitle = line.replace(/.*<title>(.*?)<\/title>.*/, '$1').trim();
        }
        if (line.includes('<text')) {
          inText = true;
          const match = line.match(/<text[^>]*>(.*?)<\/text>/);
          if (match) {
            currentTextBuffer.push(match[1]);
            inText = false;
          } else {
            const openMatch = line.match(/<text[^>]*>(.*)/);
            if (openMatch) currentTextBuffer.push(openMatch[1]);
          }
          continue;
        }
        if (inText) {
          if (line.includes('</text>')) {
            inText = false;
            currentTextBuffer.push(line.replace(/(.*?)<\/text>.*/, '$1'));
          } else {
            currentTextBuffer.push(line);
          }
        }
      }
    }

    fs.writeFileSync(this.indexPath, JSON.stringify(indexData, null, 2));
    return { scanned, crystallized, absorbed, indexPath: this.indexPath };
  }

  async ingestJsonlArchive(archivePath, options = {}) {
    return this.ingestMediaWikiXmlDump(archivePath, options);
  }

  queryKnowledge(promptText, limit = 2) {
    if (!fs.existsSync(this.indexPath)) return [];
    const indexData = JSON.parse(fs.readFileSync(this.indexPath, 'utf8'));
    const keywords = promptText
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, '')
      .split(/\s+/)
      .filter(w => w.length > 3);

    if (keywords.length === 0) return [];

    const scored = Object.values(indexData.articles).map(entry => {
      let hits = 0;
      const hay = `${entry.title} ${entry.abstract}`.toLowerCase();
      keywords.forEach(kw => {
        if (entry.title.toLowerCase().includes(kw)) hits += 3;
        else if (hay.includes(kw)) hits += 1;
      });
      return { ...entry, hits };
    });

    return scored
      .filter(item => item.hits > 0)
      .sort((a, b) => b.hits - a.hits)
      .slice(0, limit);
  }
}

module.exports = { WikiCorpusIngestor };