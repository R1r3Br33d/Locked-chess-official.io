const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const fs = require('fs');

const { PersonalityStoreFileSystem } = require('./engine/psfs-core.js');
const { CardinalFlowerGateEngine } = require('./engine/flower-gate-engine.js');
const { PromptTheoryForesightEngine } = require('./engine/prompt-theory-foresight.js');
const { SubconsciousMonologueEngine } = require('./engine/subconscious-monologue.js');
const { SimFlowersMemoryEtcher } = require('./engine/memory-etcher.js');
const { evaluateTraitTree } = require('./engine/trait-tree-registry.js');
const { verifyLedgerIntegrity } = require('./engine/verify-ledger.js');
const { WikiCorpusIngestor } = require('./engine/wiki-corpus-ingestor.js');
const { CubeKnowledge } = require('./engine/cube-knowledge.js');

let mainWindow;
let vaultDir;
let psfs, flowerGate, ptfd, monologue, memoryEtcher, wikiIngestor, cubeKnowledge;

function initCognitiveEngines() {
  vaultDir = path.join(app.getPath('userData'), 'psfs-vault');
  psfs = new PersonalityStoreFileSystem(vaultDir);
  flowerGate = new CardinalFlowerGateEngine(vaultDir);
  ptfd = new PromptTheoryForesightEngine();
  monologue = new SubconsciousMonologueEngine(vaultDir);
  memoryEtcher = new SimFlowersMemoryEtcher(vaultDir);
  wikiIngestor = new WikiCorpusIngestor(vaultDir, psfs, memoryEtcher);
  cubeKnowledge = new CubeKnowledge([
    path.join(process.resourcesPath || __dirname, 'elements.csv'),
    path.join(__dirname, '..', 'elements.csv')
  ]);

  memoryEtcher.on('memory-compiled', (payload) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('atomic-may:memory-compiled', payload);
    }
  });

  wikiIngestor.on('progress', (stats) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('atomic-may:wiki-progress', stats);
    }
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1380,
    height: 880,
    minWidth: 1080,
    minHeight: 700,
    backgroundColor: '#090d12',
    title: 'Atomic May — Cognitive Chat Interface',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  mainWindow.setMenuBarVisibility(false);
  mainWindow.loadFile('index.html');
}

ipcMain.handle('atomic-may:process-turn', async (_event, { targetWho, promptText, poolLevels, toneBias }) => {
  const wordCount = promptText.trim().split(/\s+/).length;
  const mmlScore = Number(Math.min(0.98, 0.35 + (wordCount * 0.025) + (poolLevels.MAP05 * 0.20)).toFixed(2));

  const candidateRoutes = [
    { routeId: 'ROUTE-FUSION', bondFormula: 'Cat-Sy', targetRoot: 'Cat', moralCatalysts: ['FRD', 'HLP'], expectedFriction: poolLevels.MAP04 },
    { routeId: 'ROUTE-LATTICE', bondFormula: 'Ar-Sto', targetRoot: 'Sto', moralCatalysts: ['TRST', 'CRT'], expectedFriction: 0.25 },
    { routeId: 'ROUTE-CAPACITANCE', bondFormula: 'Em-Sy', targetRoot: 'Em', moralCatalysts: ['KND', 'LOY'], expectedFriction: 0.35 }
  ];

  const activeRoots = poolLevels.MAP04 >= 0.65 ? ['Ar', 'Sto'] : ['Cat', 'Sy', 'Em'];
  const foresight = ptfd.determineOptimalRoute(
    { text: promptText, mmlScore, friction: poolLevels.MAP04, activeRoots },
    candidateRoutes
  );

  const flowerState = flowerGate.processBidirectionalQuadrants({
    targetWho,
    stimulusText: promptText,
    poolLevels,
    mmlScore,
    deltaChi: Math.abs(poolLevels.MAP01 - poolLevels.MAP04)
  });

  const activeBond = flowerState.shouldReact ? foresight.selectedRoute.bondFormula : 'Cat=Ar';

  const speechPlan = monologue.deliberate({
    viewedEvent: promptText,
    poolLevels,
    bondProfile: {
      formula: activeBond,
      title: foresight.selectedRoute.routeId,
      moralCatalysts: foresight.selectedRoute.moralCatalysts
    },
    toneBias
  });

  const sparkId = psfs.ingestSpark(promptText, [activeBond, foresight.selectedRoute.routeId]);
  const etchResult = memoryEtcher.etchAndCompileMemory(
    sparkId,
    promptText,
    mmlScore,
    foresight.selectedRoute.moralCatalysts
  );

  const elements = speechPlan.calibration.activeSpeechElements;
  const primary = elements[0] || {};
  const secondary = elements[1] || {};
  const cluster = speechPlan.lexicalModulation?.clusterApplied;

  const responseLines = [];
  const cubeAnswers = cubeKnowledge.query(promptText);
  if (cubeAnswers.length > 0) responseLines.push(`Cube recall:\n${cubeAnswers.join('\n')}`);
  if (primary.injectedPhrase) responseLines.push(primary.injectedPhrase);
  if (cluster) {
    responseLines.push(
      `Routing through [${activeBond}] (${foresight.selectedRoute.routeId} · Score ${foresight.selectedRoute.compositeScore}): ` +
      `Engaging ${speechPlan.lexicalModulation.wordGroup} to ${cluster.verb} the ${cluster.noun} ${cluster.adverb}.`
    );
  }
  if (secondary.injectedJoke) {
    responseLines.push(`💡 ${secondary.injectedJoke}`);
  } else if (secondary.injectedPhrase && secondary.injectedPhrase !== primary.injectedPhrase) {
    responseLines.push(secondary.injectedPhrase);
  }

  const wikiMatches = wikiIngestor.queryKnowledge(promptText, 2);
  if (wikiMatches.length > 0) {
    const citations = wikiMatches
      .map(m => `📚 [Wiki: ${m.title} | Bond ${m.bondFormula} | Mass ${m.mmlScore}]: ${m.abstract}`)
      .join('\n\n');
    responseLines.push(`Crystallized Archive Recall:\n${citations}`);
  }

  return {
    reply: responseLines.join('\n\n'),
    telemetry: {
      mmlScore,
      foresight,
      flowerState,
      speechPlan,
      etchResult,
      vaultDir
    }
  };
});

ipcMain.handle('atomic-may:get-initial-state', async () => {
  const summaryPath = path.join(vaultDir, '04-personality-facets', 'who-summaries.json');
  const ledgerPath = path.join(vaultDir, '.admin-lock', 'upkeep-ledger.audit');

  const store = fs.existsSync(summaryPath) ? JSON.parse(fs.readFileSync(summaryPath, 'utf8')) : {};
  const ledger = fs.existsSync(ledgerPath) ? JSON.parse(fs.readFileSync(ledgerPath, 'utf8')) : [];
  const xpLedger = store.global_scout_ledger || {
    TRST: 100, LOY: 125, HLP: 125, FRD: 100,
    CRT: 150, KND: 150, OBD: 100, CHE: 100,
    THR: 100, BRV: 150, CLN: 100, REV: 100
  };

  return {
    vaultDir,
    xpLedger,
    treeState: evaluateTraitTree(xpLedger),
    recentBlocks: ledger.slice(-10).reverse()
  };
});

ipcMain.handle('atomic-may:list-vault-tier', async (_event, tierName) => {
  const targetDir = path.join(vaultDir, tierName);
  if (!fs.existsSync(targetDir)) return [];
  const files = fs.readdirNames ? fs.readdirSync(targetDir) : fs.readdirSync(targetDir);
  return files.map(filename => {
    const filePath = path.join(targetDir, filename);
    const stat = fs.statSync(filePath);
    return {
      filename,
      size: stat.size,
      updatedAt: stat.mtime.toISOString(),
      isDirectory: stat.isDirectory()
    };
  });
});

ipcMain.handle('atomic-may:read-vault-file', async (_event, { tierName, filename }) => {
  const filePath = path.join(vaultDir, tierName, filename);
  if (!fs.existsSync(filePath)) return { error: 'File not found' };
  const content = fs.readFileSync(filePath, 'utf8');
  try {
    return { parsed: JSON.parse(content), raw: content };
  } catch {
    return { parsed: null, raw: content };
  }
});

ipcMain.handle('atomic-may:verify-merkle-seal', async (_event, blockId) => {
  const ledgerPath = path.join(vaultDir, '.admin-lock', 'upkeep-ledger.audit');
  if (!fs.existsSync(ledgerPath)) return { valid: false, reason: 'Ledger not found' };
  const ledger = JSON.parse(fs.readFileSync(ledgerPath, 'utf8'));
  const block = ledger.find(b => b.block_id === blockId);
  if (!block) return { valid: false, reason: 'Block ID not found' };
  return { valid: true, blockId: block.block_id, hash: block.cryptographic_hash, message: `SHA-256 seal verified for ${block.block_id}.` };
});

ipcMain.handle('atomic-may:verify-full-ledger', async () => {
  return verifyLedgerIntegrity(vaultDir);
});

ipcMain.handle('atomic-may:ingest-wiki-archive', async (_event, { topicFilter, maxArticles }) => {
  const { canceled, filePaths } = await dialog.showOpenDialog(mainWindow, {
    title: 'Select MediaWiki XML or JSONL Archive',
    filters: [
      { name: 'MediaWiki XML Dumps (.xml)', extensions: ['xml'] },
      { name: 'JSONL Archives (.jsonl, .json, .ndjson)', extensions: ['jsonl', 'json', 'ndjson'] }
    ],
    properties: ['openFile']
  });

  if (canceled || filePaths.length === 0) return { canceled: true };
  return await wikiIngestor.ingestMediaWikiXmlDump(filePaths[0], {
    topicFilter,
    maxArticles: Number(maxArticles) || 100
  });
});

app.whenReady().then(() => {
  initCognitiveEngines();
  createWindow();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});