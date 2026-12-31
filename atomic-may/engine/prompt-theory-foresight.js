class PromptTheoryForesightEngine {
  constructor() {
    this.weights = {
      semantic: 0.35,
      thermo: 0.25,
      moral: 0.25,
      frictionPenalty: 0.15
    };
  }

  determineOptimalRoute(promptContext, candidateRoutes) {
    const { friction } = promptContext;
    const evaluationLog = [];

    let bestRoute = null;
    let maxScore = -Infinity;

    candidateRoutes.forEach(route => {
      const semanticScore = promptContext.activeRoots.includes(route.targetRoot) ? 0.95 : 0.60;

      let thermoScore = 1.0;
      if (friction >= 0.65 && route.targetRoot !== 'Sto' && route.targetRoot !== 'Ar') {
        thermoScore = 0.20;
      } else if (friction < 0.40 && (route.targetRoot === 'Cat' || route.targetRoot === 'Sy')) {
        thermoScore = 0.90;
      }

      const moralScore = route.moralCatalysts.length * 0.25;
      const projectedFriction = route.expectedFriction || friction;

      const rRoute = (
        (this.weights.semantic * semanticScore) +
        (this.weights.thermo * thermoScore) +
        (this.weights.moral * moralScore)
      ) - (this.weights.frictionPenalty * projectedFriction);

      evaluationLog.push({
        routeId: route.routeId,
        bondFormula: route.bondFormula,
        targetRoot: route.targetRoot,
        scores: { semantic: semanticScore, thermo: thermoScore, moral: moralScore, friction: projectedFriction },
        compositeScore: Number(rRoute.toFixed(4))
      });

      if (rRoute > maxScore) {
        maxScore = rRoute;
        bestRoute = { ...route, compositeScore: Number(rRoute.toFixed(4)) };
      }
    });

    return {
      selectedRoute: bestRoute,
      evaluationLog: evaluationLog.sort((a, b) => b.compositeScore - a.compositeScore)
    };
  }
}

module.exports = { PromptTheoryForesightEngine };