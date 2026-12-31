const fs = require('fs');
const path = require('path');
const { ReactionTriggerGate } = require('./reaction-trigger-gate.js');

class CardinalFlowerGateEngine {
  constructor(vaultDir = './psfs-vault') {
    this.vaultDir = vaultDir;
    this.summaryStorePath = path.join(vaultDir, '04-personality-facets', 'who-summaries.json');
    this.triggerGate = new ReactionTriggerGate();
    this._ensureStore();
  }

  _ensureStore() {
    const dir = path.dirname(this.summaryStorePath);
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    if (!fs.existsSync(this.summaryStorePath)) {
      fs.writeFileSync(this.summaryStorePath, JSON.stringify({}, null, 2));
    }
  }

  evaluateNucleusGate(targetWho, stimulusText) {
    if (!targetWho || targetWho.trim() === '') {
      return { isForWho: false, summary: null, directive: 'ISOLATION_CLAMP_ACTIVE' };
    }

    const store = JSON.parse(fs.readFileSync(this.summaryStorePath, 'utf8'));
    const normalizedKey = targetWho.trim().toLowerCase();
    const existingSummary = store[normalizedKey] || null;
    const isMatch = Boolean(existingSummary) || stimulusText.toLowerCase().includes(normalizedKey) || normalizedKey.length > 0;

    if (isMatch) {
      return {
        isForWho: true,
        who: targetWho,
        summary: existingSummary || {
          who: targetWho,
          preferredBond: 'Ar-Sy',
          moralCatalysts: ['TRST', 'HLP', 'BRV'],
          recentTopics: [],
          turnCount: 0
        },
        directive: 'HYDRATE_SUMMARY_AND_DISPATCH_QUADRANTS'
      };
    }

    return { isForWho: false, summary: null, directive: 'BASELINE_ZERO_HISTORY_ROUTE' };
  }

  processBidirectionalQuadrants({ targetWho, stimulusText, poolLevels, mmlScore, deltaChi = 0.30 }) {
    const nucleus = this.evaluateNucleusGate(targetWho, stimulusText);
    const trace = [];

    const repeatCount = nucleus.summary ? nucleus.summary.turnCount : 0;
    const friction = poolLevels.MAP04 ?? 0.30;

    const triggerEvaluation = this.triggerGate.evaluateTrigger({
      isForWho: nucleus.isForWho,
      mmlScore: mmlScore || 0.50,
      deltaChi,
      friction,
      repeatCount
    });

    trace.push(`[REACTION GATE] Should React: ${triggerEvaluation.shouldReact} (${triggerEvaluation.reactionType})`);
    trace.push(`[REASON] ${triggerEvaluation.reason}`);

    if (!triggerEvaluation.shouldReact) {
      return {
        nucleus,
        shouldReact: false,
        reactionType: triggerEvaluation.reactionType,
        activeCompound: 'Cat=Ar',
        vaultTarget: '01-episodic-isotopes',
        trace
      };
    }

    if (!nucleus.isForWho) {
      return {
        nucleus,
        shouldReact: true,
        reactionType: triggerEvaluation.reactionType,
        activeCompound: friction >= 0.65 ? 'Ar-Sto' : 'Cat-Sy',
        vaultTarget: '01-episodic-isotopes',
        trace
      };
    }

    const summary = nucleus.summary;
    let activeCompound = friction >= 0.65 ? 'Ar-Sto' : (summary.preferredBond || 'Ar-Sy');
    const thermoMode = friction >= 0.65 ? 'HIGH_FISSION' : 'HIGH_FUSION';
    const vaultTarget = mmlScore >= 0.75 ? '03-bloomed-phrases' : '01-episodic-isotopes';

    summary.turnCount += 1;
    summary.lastActive = new Date().toISOString();
    summary.preferredBond = activeCompound;
    summary.recentTopics = [stimulusText.slice(0, 60), ...summary.recentTopics].slice(0, 5);

    const store = JSON.parse(fs.readFileSync(this.summaryStorePath, 'utf8'));
    store[targetWho.trim().toLowerCase()] = summary;
    fs.writeFileSync(this.summaryStorePath, JSON.stringify(store, null, 2));

    return {
      nucleus,
      shouldReact: true,
      reactionType: triggerEvaluation.reactionType,
      thermoMode,
      activeCompound,
      vaultTarget,
      updatedSummary: summary,
      trace
    };
  }
}

module.exports = { CardinalFlowerGateEngine };