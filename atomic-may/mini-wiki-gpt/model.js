const fs = require('fs');

// A small GPT that reads and writes one letter at a time. Each layer looks back over the
// earlier letters (attention), then thinks about each one alone (up and down).

const TINY = 1e-5; // stops norm dividing by zero

// Random numbers from 0 to 1 that repeat for the same seed (mulberry32).
function seeded(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function dot(a, ai, b, bi, n) {
  let sum = 0;
  for (let i = 0; i < n; i++) sum += a[ai + i] * b[bi + i];
  return sum;
}

// Adds scale times x to y.
function addTo(y, yi, x, xi, n, scale) {
  for (let i = 0; i < n; i++) y[yi + i] += scale * x[xi + i];
}

// Adds x times w to y. x has n rows and a columns, and w has a rows and b columns.
function mul(y, x, w, n, a, b) {
  for (let t = 0; t < n; t++) {
    for (let i = 0; i < a; i++) {
      const v = x[t * a + i];
      if (v !== 0) addTo(y, t * b, w, i * b, b, v);
    }
  }
}

// Adds the slopes of x and w, given dy, the slopes of y.
function mulBack(dx, dw, dy, x, w, n, a, b) {
  for (let t = 0; t < n; t++) {
    for (let i = 0; i < a; i++) {
      const v = x[t * a + i];
      dx[t * a + i] += dot(dy, t * b, w, i * b, b);
      if (v !== 0) addTo(dw, i * b, dy, t * b, b, v);
    }
  }
}

// Turns n scores into chances that add up to 1.
function softmax(row, at, n) {
  let top = -Infinity;
  let sum = 0;
  for (let i = 0; i < n; i++) top = Math.max(top, row[at + i]);
  for (let i = 0; i < n; i++) sum += row[at + i] = Math.exp(row[at + i] - top);
  for (let i = 0; i < n; i++) row[at + i] /= sum;
}

function spread(x, at, c) {
  let mean = 0;
  let squares = 0;
  for (let i = 0; i < c; i++) mean += x[at + i];
  mean /= c;
  for (let i = 0; i < c; i++) squares += (x[at + i] - mean) ** 2;
  return [mean, 1 / Math.sqrt(squares / c + TINY)];
}

// Gives each row an average of 0 and a spread of 1, then scales each column by gain.
function norm(x, gain, c) {
  const out = new Float32Array(x.length);
  for (let at = 0; at < x.length; at += c) {
    const [mean, scale] = spread(x, at, c);
    for (let i = 0; i < c; i++) out[at + i] = (x[at + i] - mean) * scale * gain[i];
  }
  return out;
}

function normBack(dx, dgain, dy, x, gain, c) {
  for (let at = 0; at < x.length; at += c) {
    const [mean, scale] = spread(x, at, c);
    let sum = 0;
    let along = 0;
    for (let i = 0; i < c; i++) {
      const h = (x[at + i] - mean) * scale;
      dgain[i] += dy[at + i] * h;
      sum += dy[at + i] * gain[i];
      along += dy[at + i] * gain[i] * h;
    }
    for (let i = 0; i < c; i++) {
      const h = (x[at + i] - mean) * scale;
      dx[at + i] += scale * (dy[at + i] * gain[i] - sum / c - (h * along) / c);
    }
  }
}

class MiniGPT {
  // block is how many letters it can look back over, width is how many numbers describe each
  // letter, and heads is how many places it can look at once.
  constructor({ letters, block, width, heads, layers }, memory) {
    this.shape = { letters, block, width, heads, layers };
    this.letters = [...letters];
    this.number = new Map(this.letters.map((letter, n) => [letter, n]));
    const c = width;
    this.sizes = [['letters', this.letters.length, c], ['places', block, c]];
    for (let n = 1; n <= layers; n++) {
      this.sizes.push(
        [`layer ${n} norm 1`, 1, c],
        [`layer ${n} look`, c, 3 * c], // a query, a key and a value for every head
        [`layer ${n} join`, c, c], // joins the heads
        [`layer ${n} norm 2`, 1, c],
        [`layer ${n} up`, c, 4 * c],
        [`layer ${n} down`, 4 * c, c]
      );
    }
    this.sizes.push(['last norm', 1, c]);
    this.count = this.sizes.reduce((sum, [, rows, cols]) => sum + rows * cols, 0);
    this.weights = memory || new Float32Array(this.count);
    this.tables = this.split(this.weights);
  }

  static create(shape, random) {
    const model = new MiniGPT(shape, new Float32Array(new SharedArrayBuffer(4 * new MiniGPT(shape).count)));
    model.tables.forEach((table, n) => {
      for (let i = 0; i < table.length; i++) {
        table[i] = model.sizes[n][1] === 1
          ? 1
          : 0.02 * Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
      }
    });
    return model;
  }

  // Views of one long list of numbers, one for each table.
  split(list) {
    let at = 0;
    return this.sizes.map(([, rows, cols]) => list.subarray(at, (at += rows * cols)));
  }

  // Turns text into numbers, leaving out letters the model doesn't know.
  encode(text) {
    return [...text].filter(letter => this.number.has(letter)).map(letter => this.number.get(letter));
  }

  // Scores every possible next letter after each letter of the input.
  forward(input) {
    const { width: c, layers } = this.shape;
    const n = input.length;
    const known = this.letters.length;
    let x = new Float32Array(n * c);
    input.forEach((letter, t) => {
      addTo(x, t * c, this.tables[0], letter * c, c, 1);
      addTo(x, t * c, this.tables[1], t * c, c, 1);
    });
    const kept = []; // what each layer needs for the way back
    for (let l = 0; l < layers; l++) {
      const [norm1, look, join, norm2, up, down] = this.tables.slice(2 + 6 * l);
      const normed1 = norm(x, norm1, c);
      const qkv = new Float32Array(n * 3 * c);
      mul(qkv, normed1, look, n, c, 3 * c);
      const { heads, att } = this.attend(qkv, n);
      const mid = x.slice();
      mul(mid, heads, join, n, c, c);

      const normed2 = norm(mid, norm2, c);
      const wide = new Float32Array(n * 4 * c);
      mul(wide, normed2, up, n, c, 4 * c);
      for (let i = 0; i < wide.length; i++) if (wide[i] < 0) wide[i] = 0;
      kept.push({ before: x, normed1, qkv, att, heads, mid, normed2, wide });
      x = mid.slice();
      mul(x, wide, down, n, 4 * c, c);
    }
    const final = norm(x, this.tables[this.tables.length - 1], c);
    const scores = new Float32Array(n * known);
    for (let t = 0; t < n; t++) {
      for (let v = 0; v < known; v++) scores[t * known + v] = dot(final, t * c, this.tables[0], v * c, c);
    }
    return { scores, kept, last: x, final };
  }

  // Mixes the values of earlier letters, by how well their keys match each query.
  attend(qkv, n) {
    const { width: c, heads: count } = this.shape;
    const size = c / count;
    const heads = new Float32Array(n * c);
    const att = new Float32Array(count * n * n);
    for (let h = 0; h < count; h++) {
      const [q, k, v] = [h * size, c + h * size, 2 * c + h * size];
      for (let t = 0; t < n; t++) {
        const row = (h * n + t) * n;
        for (let u = 0; u <= t; u++) { // only this letter and earlier ones
          att[row + u] = dot(qkv, t * 3 * c + q, qkv, u * 3 * c + k, size) / Math.sqrt(size);
        }
        softmax(att, row, t + 1);
        for (let u = 0; u <= t; u++) addTo(heads, t * c + q, qkv, u * 3 * c + v, size, att[row + u]);
      }
    }
    return { heads, att };
  }

  attendBack(dheads, qkv, att, n) {
    const { width: c, heads: count } = this.shape;
    const size = c / count;
    const dqkv = new Float32Array(n * 3 * c);
    const slopes = new Float64Array(n);
    for (let h = 0; h < count; h++) {
      const [q, k, v] = [h * size, c + h * size, 2 * c + h * size];
      for (let t = 0; t < n; t++) {
        const row = (h * n + t) * n;
        let mean = 0;
        for (let u = 0; u <= t; u++) {
          slopes[u] = dot(dheads, t * c + q, qkv, u * 3 * c + v, size);
          mean += att[row + u] * slopes[u];
          addTo(dqkv, u * 3 * c + v, dheads, t * c + q, size, att[row + u]);
        }
        for (let u = 0; u <= t; u++) {
          const slope = (att[row + u] * (slopes[u] - mean)) / Math.sqrt(size);
          addTo(dqkv, t * 3 * c + q, qkv, u * 3 * c + k, size, slope);
          addTo(dqkv, u * 3 * c + k, qkv, t * 3 * c + q, size, slope);
        }
      }
    }
    return dqkv;
  }

  // Returns the average loss for guessing each target letter, and adds the slope of every
  // weight to slopes, which has one list for each table.
  learn(input, target, slopes) {
    const { width: c, layers } = this.shape;
    const n = input.length;
    const known = this.letters.length;
    const lastTable = this.tables.length - 1;
    const { scores, kept, last, final } = this.forward(input);
    const dfinal = new Float32Array(n * c);
    let loss = 0;
    for (let t = 0; t < n; t++) {
      softmax(scores, t * known, known);
      loss -= Math.log(Math.max(scores[t * known + target[t]], 1e-30)) / n;
      for (let v = 0; v < known; v++) {
        const slope = (scores[t * known + v] - (v === target[t] ? 1 : 0)) / n;
        addTo(dfinal, t * c, this.tables[0], v * c, c, slope);
        addTo(slopes[0], v * c, final, t * c, c, slope);
      }
    }
    const dx = new Float32Array(n * c);
    normBack(dx, slopes[lastTable], dfinal, last, this.tables[lastTable], c);

    for (let l = layers - 1; l >= 0; l--) {
      const [norm1, look, join, norm2, up, down] = this.tables.slice(2 + 6 * l);
      const [dnorm1, dlook, djoin, dnorm2, dup, ddown] = slopes.slice(2 + 6 * l);
      const { before, normed1, qkv, att, heads, mid, normed2, wide } = kept[l];
      const dwide = new Float32Array(n * 4 * c);
      mulBack(dwide, ddown, dx, wide, down, n, 4 * c, c);
      for (let i = 0; i < wide.length; i++) if (wide[i] <= 0) dwide[i] = 0;
      const dnormed2 = new Float32Array(n * c);
      mulBack(dnormed2, dup, dwide, normed2, up, n, c, 4 * c);
      normBack(dx, dnorm2, dnormed2, mid, norm2, c);

      const dheads = new Float32Array(n * c);
      mulBack(dheads, djoin, dx, heads, join, n, c, c);
      const dnormed1 = new Float32Array(n * c);
      mulBack(dnormed1, dlook, this.attendBack(dheads, qkv, att, n), normed1, look, n, c, 3 * c);
      normBack(dx, dnorm1, dnormed1, before, norm1, c);
    }
    input.forEach((letter, t) => {
      addTo(slopes[0], letter * c, dx, t * c, c, 1);
      addTo(slopes[1], t * c, dx, t * c, c, 1);
    });
    return loss;
  }

  // Picks the next letter. A low heat plays safe, and a high one takes chances.
  next(text, heat, random) {
    const { scores } = this.forward(text.slice(-this.shape.block));
    const known = this.letters.length;
    const row = scores.slice(-known).map(score => score / heat);
    softmax(row, 0, known);
    let pick = random();
    for (let i = 0; i < known; i++) if ((pick -= row[i]) < 0) return i;
    return known - 1;
  }

  save(path) {
    const { buffer, byteOffset, byteLength } = this.weights;
    const weights = Buffer.from(buffer, byteOffset, byteLength).toString('base64');
    // Write a new file first, so that stopping halfway can't spoil the last good one.
    fs.writeFileSync(`${path}.new`, JSON.stringify({ ...this.shape, weights }));
    fs.renameSync(`${path}.new`, path);
  }

  static load(path) {
    if (!fs.existsSync(path)) throw new Error(`There is no model called ${path} yet. Make one with: node train.js`);
    try {
      const { weights, ...shape } = JSON.parse(fs.readFileSync(path, 'utf8'));
      const bytes = Uint8Array.from(Buffer.from(weights, 'base64'));
      const model = new MiniGPT(shape, new Float32Array(bytes.buffer));
      if (model.weights.length === model.count && model.weights.every(Number.isFinite)) return model;
    } catch {}
    throw new Error(`${path} is not a model I can read.`);
  }
}

module.exports = { MiniGPT, seeded };
