class ReactionTriggerGate {
  constructor() {
    this.activationThreshold = 0.40;
    this.equilibriumTolerance = 0.25;
  }

  evaluateTrigger(observedAction) {
    const { isForWho, mmlScore, deltaChi, friction, repeatCount } = observedAction;

    if (friction >= 0.65) {
      return {
        shouldReact: true,
        reactionType: 'EXOTHERMIC_FISSION_CLAMP',
        reason: `Boundary friction (${friction}) breached 0.65 threshold; triggering [Ar-Sto] passivation.`
      };
    }

    if (isForWho && repeatCount >= 3 && mmlScore >= 0.75) {
      return {
        shouldReact: true,
        reactionType: 'HABITUATION_CRYSTALLIZATION',
        reason: `Observed 3x compound repetition for verified [Who] with high mass (${mmlScore}).`
      };
    }

    if (mmlScore < this.activationThreshold && !isForWho) {
      return {
        shouldReact: false,
        reactionType: 'EQUILIBRIUM_PASSIVATION',
        reason: `Action mass (${mmlScore}) below activation energy (${this.activationThreshold}); no state change required.`
      };
    }

    if (deltaChi >= this.equilibriumTolerance || isForWho) {
      return {
        shouldReact: true,
        reactionType: 'COVALENT_HYDRATION_AND_BOND',
        reason: `Equilibrium disturbed (Δχ=${deltaChi.toFixed(2)}, isForWho=${isForWho}); executing bidirectional quadrant update.`
      };
    }

    return {
      shouldReact: false,
      reactionType: 'STEADY_STATE_HOLD',
      reason: 'System operating within dynamic equilibrium parameters.'
    };
  }
}

module.exports = { ReactionTriggerGate };