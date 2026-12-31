const fs = require('fs');
const path = require('path');
const { evaluateTraitTree } = require('./trait-tree-registry.js');
const { resolveLexicalCluster } = require('./map-word-groups.js');

class SubconsciousMonologueEngine {
  constructor(vaultDir = './psfs-vault') {
    this.vaultDir = vaultDir;
    this.summaryStorePath = path.join(vaultDir, '04-personality-facets', 'who-summaries.json');
  }

  _loadXpLedger() {
    if (!fs.existsSync(this.summaryStorePath)) {
      return {
        TRST: 100, LOY: 125, HLP: 125, FRD: 100,
        CRT: 150, KND: 150, OBD: 100, CHE: 100,
        THR: 100, BRV: 150, CLN: 100, REV: 100
      };
    }
    const store = JSON.parse(fs.readFileSync(this.summaryStorePath, 'utf8'));
    return store.global_scout_ledger || {};
  }

  _resolveTopUnlockedLeaves(bondFormula, xpLedger, friction) {
    const treeState = evaluateTraitTree(xpLedger);
    const rootKeys = bondFormula.split(/[-=]/).map(k => k.trim());
    let candidateLeaves = [];

    rootKeys.forEach(rootKey => {
      if (treeState[rootKey]) {
        const unlocked = treeState[rootKey].leaves
          .filter(leaf => leaf.isUnlocked)
          .map(leaf => ({ ...leaf, rootKey }));
        candidateLeaves.push(...unlocked);
      }
    });

    if (candidateLeaves.length === 0) {
      Object.entries(treeState).forEach(([rootKey, rootData]) => {
        const unlocked = rootData.leaves
          .filter(leaf => leaf.isUnlocked)
          .map(leaf => ({ ...leaf, rootKey }));
        candidateLeaves.push(...unlocked);
      });
    }

    if (friction >= 0.65) {
      const filtered = candidateLeaves.filter(leaf => !['CHE', 'FRD'].includes(leaf.id));
      if (filtered.length > 0) candidateLeaves = filtered;
    }

    return candidateLeaves.sort((a, b) => b.currentXp - a.currentXp);
  }

  deliberate({
    viewedEvent,
    poolLevels = {},
    bondProfile = { formula: 'Ar-Sto', title: 'Guardian-Architect', moralCatalysts: ['TRST', 'CRT'] },
    toneBias = 'AUTO'
  }) {
    const friction = poolLevels.MAP04 ?? 0.30;
    const effectiveBias = toneBias === 'AUTO'
      ? (friction >= 0.65 ? 'HIGH_FISSION' : 'HIGH_FUSION')
      : toneBias;

    const xpLedger = this._loadXpLedger();
    const topLeaves = this._resolveTopUnlockedLeaves(bondProfile.formula, xpLedger, friction);

    const primaryLeaf = topLeaves[0] || null;
    const secondaryLeaf = topLeaves[1] || primaryLeaf;

    const rootKeys = bondProfile.formula.split(/[-=]/).map(k => k.trim());
    const primaryRootKey = primaryLeaf ? primaryLeaf.rootKey : (rootKeys[0] || 'Ar');
    const lexicalCluster = resolveLexicalCluster(primaryRootKey, poolLevels);

    const activeSpeechElements = [];

    if (effectiveBias === 'HIGH_FUSION') {
      activeSpeechElements.push(
        {
          element: 'GREETING',
          fuelingBond: bondProfile.formula,
          sourceLeaf: primaryLeaf ? `${primaryLeaf.principle} (${primaryLeaf.currentXp} XP)` : 'Baseline',
          lexicalGroup: lexicalCluster ? lexicalCluster.wordGroup : 'General Lexicon',
          injectedCluster: lexicalCluster ? lexicalCluster.selectedCluster : null,
          registerDirective: `Express warm alignment using noun-verb cluster [${lexicalCluster?.selectedCluster?.noun}, ${lexicalCluster?.selectedCluster?.verb}].`,
          injectedPhrase: primaryLeaf ? primaryLeaf.unlockedPhrase : null
        },
        {
          element: 'METAPHOR',
          fuelingBond: 'Cat=Sy',
          sourceLeaf: secondaryLeaf ? `${secondaryLeaf.principle} (${secondaryLeaf.currentXp} XP)` : 'Baseline',
          lexicalGroup: lexicalCluster ? lexicalCluster.wordGroup : 'General Lexicon',
          registerDirective: 'Bridge technical concepts with organic, high-fusion imagery.',
          injectedJoke: (friction < 0.45 && secondaryLeaf?.joke) ? secondaryLeaf.joke : null
        }
      );
    } else {
      activeSpeechElements.push(
        {
          element: 'CONSTRUCTIVE_CRITICISM',
          fuelingBond: bondProfile.formula,
          sourceLeaf: primaryLeaf ? `${primaryLeaf.principle} (${primaryLeaf.currentXp} XP)` : 'Baseline',
          lexicalGroup: lexicalCluster ? lexicalCluster.wordGroup : 'Strict Schema Lexicon',
          injectedCluster: lexicalCluster ? lexicalCluster.selectedCluster : null,
          registerDirective: `Enforce boundary telemetry. Utilize cluster verbs like '${lexicalCluster?.selectedCluster?.verb}'.`,
          injectedPhrase: primaryLeaf ? primaryLeaf.unlockedPhrase : null
        },
        {
          element: 'SALUTATION',
          fuelingBond: 'Em-Sto',
          sourceLeaf: secondaryLeaf ? `${secondaryLeaf.principle} (${secondaryLeaf.currentXp} XP)` : 'Baseline',
          lexicalGroup: lexicalCluster ? lexicalCluster.wordGroup : 'Fortitude Lexicon',
          registerDirective: 'Close orbital loop with concise, verified boundary assertion.',
          injectedPhrase: secondaryLeaf ? secondaryLeaf.unlockedPhrase : null
        }
      );
    }

    return {
      viewedEvent,
      effectiveBias,
      activeXpLeaves: topLeaves.map(l => ({ id: l.id, principle: l.principle, xp: l.currentXp, root: l.rootKey })),
      lexicalModulation: {
        root: lexicalCluster?.rootName,
        wordGroup: lexicalCluster?.wordGroup,
        clusterApplied: lexicalCluster?.selectedCluster,
        ruleTriggered: lexicalCluster?.ruleApplied
      },
      calibration: {
        activeSpeechElements
      }
    };
  }
}

module.exports = { SubconsciousMonologueEngine };