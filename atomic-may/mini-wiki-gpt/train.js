// Mini Wiki GPT: teaches a very small language model to write, one letter at a time.
//
//   node train.js                     practise on the 118 elements
//   node train.js simplewiki.xml      learn from a Wikipedia dump, or a .txt file
//
// Then use write.js to see what it learned. Add --help to see every option.

const fs = require('fs');
const os = require('os');
const { parseArgs } = require('util');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const { MiniGPT, seeded } = require('./model.js');
const { readArticles, practice, gather } = require('./text.js');

// These suit a small model on an ordinary computer.
const BATCH = 16; // pieces of text in one step
const FASTEST = 3e-3; // the biggest step size, reached after the warm-up
const WARM_UP = 50; // steps
const FADE = 0.05; // how strongly unused weights shrink
const LONGEST = 1; // slopes steeper than this are shortened, so one odd batch can't do harm
const CHECK_EVERY = 100; // steps between checks on unseen text
const CHECKS = 48; // pieces of unseen text in a check
const PATIENCE = 3; // checks without getting better before it stops, as it is only memorising

// Moves every weight a little way downhill (AdamW). It remembers the average slope of each
// weight, and the average of its square.
class Adam {
  constructor(model) {
    this.model = model;
    this.mean = new Float32Array(model.count);
    this.square = new Float32Array(model.count);
    this.fades = new Uint8Array(model.count);
    model.split(this.fades).forEach((table, n) => table.fill(model.sizes[n][1] > 1 ? 1 : 0));
    this.steps = 0;
  }

  step(slopes, rate) {
    const { mean, square, fades } = this;
    const { weights } = this.model;
    this.steps++;
    const fixMean = 1 - 0.9 ** this.steps;
    const fixSquare = 1 - 0.99 ** this.steps;
    for (let i = 0; i < weights.length; i++) {
      mean[i] = 0.9 * mean[i] + 0.1 * slopes[i];
      square[i] = 0.99 * square[i] + 0.01 * slopes[i] * slopes[i];
      const move = mean[i] / fixMean / (Math.sqrt(square[i] / fixSquare) + 1e-8);
      weights[i] = weights[i] * (1 - rate * FADE * fades[i]) - rate * move;
    }
  }
}

// Shares each batch among the processors. The weights and slopes are in shared memory.
class Team {
  constructor(model, texts, size = Math.min(os.cpus().length, BATCH)) {
    const share = numbers => {
      const shared = new Uint16Array(new SharedArrayBuffer(2 * numbers.length));
      shared.set(numbers);
      return shared;
    };
    const shared = Object.fromEntries(Object.entries(texts).map(([name, text]) => [name, share(text)]));
    this.workers = Array.from({ length: size }, () => {
      const slopes = new Float32Array(new SharedArrayBuffer(4 * model.count));
      const thread = new Worker(__filename, {
        workerData: { shape: model.shape, weights: model.weights, slopes, texts: shared }
      });
      return { thread, slopes };
    });
  }

  // Learns from pieces of a text that start at these places. Returns the average loss and slopes.
  async learn(name, starts) {
    const losses = await Promise.all(this.workers.map(({ thread }, w) => new Promise((done, fail) => {
      thread.removeAllListeners();
      thread.once('message', done);
      thread.once('error', fail);
      thread.postMessage({ name, starts: starts.filter((_, i) => i % this.workers.length === w) });
    })));
    const [{ slopes }, ...others] = this.workers;
    for (let i = 0; i < slopes.length; i++) {
      for (const other of others) slopes[i] += other.slopes[i];
      slopes[i] /= starts.length;
    }
    return { loss: losses.reduce((a, b) => a + b, 0) / starts.length, slopes };
  }

  stop() {
    return Promise.all(this.workers.map(({ thread }) => thread.terminate()));
  }
}

function work() {
  const { shape, weights, slopes, texts } = workerData;
  const model = new MiniGPT(shape, weights);
  const tables = model.split(slopes);
  parentPort.on('message', ({ name, starts }) => {
    slopes.fill(0);
    let loss = 0;
    for (const at of starts) {
      const piece = [...texts[name].subarray(at, at + shape.block + 1)];
      loss += model.learn(piece.slice(0, -1), piece.slice(1), tables);
    }
    parentPort.postMessage(loss);
  });
}

function shorten(slopes) {
  let sum = 0;
  for (let i = 0; i < slopes.length; i++) sum += slopes[i] * slopes[i];
  const scale = LONGEST / Math.sqrt(sum);
  if (scale < 1) for (let i = 0; i < slopes.length; i++) slopes[i] *= scale;
}

// Warms up, then slows down smoothly to a tenth of the fastest.
function rateAt(step, steps) {
  if (step < WARM_UP) return (FASTEST * (step + 1)) / WARM_UP;
  const along = (step - WARM_UP) / Math.max(1, steps - WARM_UP);
  return FASTEST * (0.1 + 0.45 * (1 + Math.cos(Math.PI * along)));
}

// Teaches a new model, and saves it each time it does better on text it hasn't seen.
// Setting signal.stopped to true ends it early.
async function train(articles, { file, steps, block, width, heads, layers, seed }, say = console.log, signal = {}) {
  const random = seeded(seed);
  const text = gather(articles, random);
  const model = MiniGPT.create({ letters: text.letters, block, width, heads, layers }, random);
  const seen = model.encode(text.seen);
  const unseen = model.encode(text.unseen);
  if (seen.length < 2 * block + 2 || unseen.length < block + 2) {
    throw new Error('That is too little text to learn from. Give it at least a few pages.');
  }
  say(`Articles: ${articles.length}. Letters to read: ${(seen.length + unseen.length).toLocaleString('en')}. ` +
    `The model has ${model.count.toLocaleString('en')} weights and knows ${model.letters.length} different letters.`);
  say('Loss is how surprised it is by the next letter, so lower is better.');

  const fixed = Array.from({ length: CHECKS }, (_, i) => Math.floor((i * (unseen.length - block - 1)) / CHECKS));
  const adam = new Adam(model);
  const team = new Team(model, { seen, unseen });
  const began = Date.now();
  let best = Infinity;
  let worse = 0; // checks since the best one
  let losses = [];
  try {
    for (let step = 1; step <= steps; step++) {
      const starts = Array.from({ length: BATCH }, () => Math.floor(random() * (seen.length - block)));
      const { loss, slopes } = await team.learn('seen', starts);
      losses.push(loss);
      shorten(slopes);
      adam.step(slopes, rateAt(step - 1, steps));

      if (step % CHECK_EVERY === 0 || step === steps || signal.stopped) {
        const check = await team.learn('unseen', fixed);
        const better = check.loss < best;
        worse = better ? 0 : worse + 1;
        if (better) {
          best = check.loss;
          model.save(file);
        }
        const average = losses.reduce((a, b) => a + b, 0) / losses.length;
        const left = Math.round(((Date.now() - began) / step) * (steps - step) / 1000);
        say(`step ${String(step).padStart(5)} of ${steps}   loss ${average.toFixed(3)}   ` +
          `on unseen text ${check.loss.toFixed(3)}   ${left} seconds left${better ? '   saved' : ''}`);
        losses = [];
      }
      if (signal.stopped || worse === PATIENCE) break;
    }
  } finally {
    await team.stop();
  }
  const why = signal.stopped ? 'Stopped early. ' : worse === PATIENCE ? 'It has stopped getting better. ' : '';
  say(`\n${why}The best model is in ${file}. ` +
    `Its loss on unseen text is ${best.toFixed(3)}.`);
  return best;
}

const HELP = `node train.js [options] [file]

Learns from a Wikipedia dump (.xml) or a .txt file, or practises on the 118 elements.

  --model FILE     where to save it (wiki-gpt.json)
  --steps N        how many steps to learn for (1500)
  --articles N     the most articles to read from a wiki (500)
  --block N        how many letters it can look back over (64)
  --width N        how many numbers describe each letter (64)
  --heads N        how many places it can look at once (4)
  --layers N       how many layers it has (2)
  --seed N         repeat a particular run (1)`;

async function main() {
  const numbers = { steps: 1500, articles: 500, block: 64, width: 64, heads: 4, layers: 2, seed: 1 };
  const options = { model: { type: 'string', default: 'wiki-gpt.json' }, help: { type: 'boolean', short: 'h' } };
  for (const name of Object.keys(numbers)) options[name] = { type: 'string', default: String(numbers[name]) };
  const { values, positionals } = parseArgs({ options, allowPositionals: true });
  if (values.help) return console.log(HELP);
  for (const name of Object.keys(numbers)) {
    numbers[name] = Number(values[name]);
    if (!Number.isInteger(numbers[name]) || numbers[name] < 1) {
      throw new Error(`--${name} should be a whole number, 1 or more.`);
    }
  }
  if (numbers.width % numbers.heads !== 0) throw new Error('--width must divide evenly by --heads.');
  if (positionals.length > 1) throw new Error('Give one file at a time.');
  if (fs.existsSync(values.model)) {
    throw new Error(`${values.model} already exists. Delete it, or choose another name with --model.`);
  }
  const articles = positionals.length ? await readArticles(positionals[0], numbers.articles) : practice();
  const signal = {};
  process.once('SIGINT', () => { signal.stopped = true; });
  console.log('Press Ctrl+C to stop early.');
  await train(articles, { ...numbers, file: values.model }, console.log, signal);
}

if (!isMainThread && workerData?.shape) {
  work();
} else if (require.main === module) {
  main().catch(error => {
    console.error(error.message);
    process.exitCode = 1;
  });
}

module.exports = { train, Adam, Team };
