const MAP_WORD_GROUPS = {
  Ar: {
    mapCoordinate: 'MAP02',
    sensorName: 'Structural Rigidity & Scope',
    rootName: 'Architect',
    wordGroup: 'Lattice & Schema Lexicon',
    lexicalClusters: [
      { noun: 'blueprint', verb: 'architect', adjective: 'modular', adverb: 'precisely' },
      { noun: 'octet', verb: 'parse', adjective: 'load-bearing', adverb: 'structurally' },
      { noun: 'daemon', verb: 'compile', adjective: 'strict', adverb: 'deterministically' }
    ],
    modulatingRule: 'WHEN MAP-02 >= 0.75 -> Inject architectural noun-verb pairs; strip emotional softening.'
  },
  Sto: {
    mapCoordinate: 'MAP04',
    sensorName: 'Boundary Friction & Stress',
    rootName: 'Stoic',
    wordGroup: 'Fortitude & Clamp Lexicon',
    lexicalClusters: [
      { noun: 'barrier', verb: 'clamp', adjective: 'steadfast', adverb: 'resolutely' },
      { noun: 'shield', verb: 'isolate', adjective: 'impervious', adverb: 'calmly' },
      { noun: 'entropy', verb: 'neutralize', adjective: 'resilient', adverb: 'stoically' }
    ],
    modulatingRule: 'WHEN MAP-04 >= 0.65 -> Enforce thermal passivation and clamp exclamatory modifiers.'
  },
  Em: {
    mapCoordinate: 'MAP03',
    sensorName: 'Affective Charge & Resonance',
    rootName: 'Empath',
    wordGroup: 'Capacitance & Bond Lexicon',
    lexicalClusters: [
      { noun: 'resonance', verb: 'sustain', adjective: 'covalent', adverb: 'harmoniously' },
      { noun: 'capacitance', verb: 'validate', adjective: 'warm', adverb: 'empathically' },
      { noun: 'sync', verb: 'bond', adjective: 'persistent', adverb: 'mutually' }
    ],
    modulatingRule: 'WHEN MAP-03 >= 0.70 -> Activate capacitive word groups and validate user effort.'
  },
  Cat: {
    mapCoordinate: 'MAP01',
    sensorName: 'Token Flux & Input Velocity',
    rootName: 'Catalyst',
    wordGroup: 'Kinetic & Spark Lexicon',
    lexicalClusters: [
      { noun: 'velocity', verb: 'accelerate', adjective: 'kinetic', adverb: 'rapidly' },
      { noun: 'spark', verb: 'launch', adjective: 'dynamic', adverb: 'instantly' },
      { noun: 'surge', verb: 'prototype', adjective: 'energetic', adverb: 'brilliantly' }
    ],
    modulatingRule: 'WHEN MAP-01 high AND friction low -> Inject kinetic verbs and spark terminology.'
  },
  Sy: {
    mapCoordinate: 'MAP05',
    sensorName: 'Cross-Domain Synthesis',
    rootName: 'Synthesist',
    wordGroup: 'Polymathic & Nexus Lexicon',
    lexicalClusters: [
      { noun: 'nexus', verb: 'hybridize', adjective: 'polymathic', adverb: 'holistically' },
      { noun: 'matrix', verb: 'bridge', adjective: 'thermodynamic', adverb: 'systemically' },
      { noun: 'equilibrium', verb: 'unify', adjective: 'unified', adverb: 'cohesively' }
    ],
    modulatingRule: 'WHEN MAP-05 >= 0.75 -> Bridge cross-domain concepts using polymathic vocabulary.'
  }
};

function resolveLexicalCluster(activeRootKey, mapSensors = {}) {
  const group = MAP_WORD_GROUPS[activeRootKey];
  if (!group) return null;

  const intensity = mapSensors[group.mapCoordinate] ?? 0.50;
  const index = intensity > 0.70 ? 2 : intensity > 0.40 ? 1 : 0;

  return {
    rootName: group.rootName,
    wordGroup: group.wordGroup,
    selectedCluster: group.lexicalClusters[index],
    ruleApplied: group.modulatingRule
  };
}

module.exports = { MAP_WORD_GROUPS, resolveLexicalCluster };