// Answers questions about the cube: elements, cube places and sums.
const fs = require('fs');

const OTHER_SPELLINGS = { aluminium: 'aluminum', caesium: 'cesium', sulphur: 'sulfur' };
const STEPS = ['kg', 'hg', 'dag', 'g', 'dg', 'cg', 'mg'];
const DECIMALS = 4;
const MAX_ANSWERS = 4;

// Two whole numbers with a sign between them. A minus needs spaces, and dates are left alone.
const SUM = /(?<![\d.+*/%-])(\d{1,12})(\s*[+*/%]\s*|\s+-\s+)(\d{1,12})(?!\d|\s*[-+*/%.]\s*\d)/g;

function solve(a, sign, b) {
  const [x, y] = [BigInt(a), BigInt(b)];
  if (sign === '+') return `${x + y}`;
  if (sign === '-') return `${x - y}`;
  if (sign === '*') return `${x * y}`;
  if (y === 0n) return null;
  if (sign === '%') return `${x % y}`;
  let decimals = '';
  let left = x % y;
  // Go past the usual length if every digit so far is 0.
  while (left && (decimals.length < DECIMALS || !(x / y || Number(decimals)))) {
    left *= 10n;
    decimals += left / y;
    left %= y;
  }
  return `${x / y}${decimals && `.${decimals}`}${left ? '... (it goes on)' : ''}`;
}

class CubeKnowledge {
  // csvPaths are tried in order: the packaged copy, then the one in the repository.
  constructor(csvPaths) {
    const csvPath = csvPaths.find(p => fs.existsSync(p));
    this.elements = [];
    if (!csvPath) {
      console.warn('Cube recall is off: elements.csv was not found.');
      return;
    }
    const [header, ...rows] = fs.readFileSync(csvPath, 'utf8').trim().split(/\r?\n/);
    const keys = header.split(',');
    this.elements = rows.map(row => {
      const values = row.split(',');
      return Object.fromEntries(keys.map((key, i) => [key, values[i]]));
    });
  }

  describe(e) {
    const weight = e.weight_type === 'measured'
      ? `One unit weighs ${e.grams_per_unit} g (${STEPS.filter(s => Number(e[s])).map(s => `${e[s]} ${s}`).join(' + ')}).`
      : `It is radioactive, with mass number ${e.grams_per_unit}.`;
    return `${e.name} (${e.symbol}) is element ${e.number}. ${weight} Cube place: ${e.cube_place}.`;
  }

  query(promptText) {
    const words = promptText.toLowerCase().match(/[a-z]+/g) || [];
    const names = new Set(words.map(word => OTHER_SPELLINGS[word] || word));
    const places = new Set([
      ...(promptText.match(/\b[A-H][1-8]\b/g) || []),
      ...[...promptText.matchAll(/\b(up|down|north|south|east|west)\s+([1-9])\b/gi)]
        .map(([, face, square]) => `${face[0].toUpperCase()}${face.slice(1).toLowerCase()} ${square}`)
    ]);
    const found = this.elements.filter(e => names.has(e.name.toLowerCase()) || places.has(e.cube_place));
    // "Lead" is usually the verb, so it needs a hint that the metal is meant.
    const elements = found.filter(e =>
      e.name !== 'Lead' || places.has(e.cube_place) || found.length > 1 || /\b(element|metal)\b/i.test(promptText));

    const sums = [...promptText.matchAll(SUM)].map(([, a, gap, b]) => {
      const sign = gap.trim();
      const answer = solve(a, sign, b);
      return answer === null ? `${a} ${sign} ${b} has no answer: nothing can be divided by 0.`
        : `${a} ${sign} ${b} = ${answer}`;
    });
    return [...sums, ...elements.map(e => this.describe(e))].slice(0, MAX_ANSWERS);
  }
}

module.exports = { CubeKnowledge };
