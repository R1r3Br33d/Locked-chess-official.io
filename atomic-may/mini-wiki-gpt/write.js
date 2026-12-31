// Writes with a model made by train.js.
//
//   node write.js                  write something new
//   node write.js "Gold is"        carry on from your words
//
// It is thousands of times smaller than a big GPT, so it learns spelling and the shape of
// sentences, not facts. Whatever it writes is made up.

const { parseArgs } = require('util');
const { MiniGPT, seeded } = require('./model.js');

// Carries on from some words, one letter at a time.
function* write(model, words, { count, heat, random }) {
  let text = model.encode(words);
  if (text.length === 0) text = model.encode('\n\n'); // a new article follows a blank line
  if (text.length === 0) text = [0];
  for (let i = 0; i < count; i++) {
    const n = model.next(text, heat, random);
    text.push(n);
    yield model.letters[n];
  }
}

const HELP = `node write.js [options] [words]

Carries on from your words, or writes something new.

  --model FILE     the model to write with (wiki-gpt.json)
  --letters N      how many letters to write (500)
  --heat N         low plays safe, high takes chances (0.8)
  --seed N         repeat a particular piece of writing`;

function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      model: { type: 'string', default: 'wiki-gpt.json' },
      letters: { type: 'string', default: '500' },
      heat: { type: 'string', default: '0.8' },
      seed: { type: 'string', default: String(Date.now() % 1e9) },
      help: { type: 'boolean', short: 'h' }
    }
  });
  if (values.help) return console.log(HELP);
  const [count, heat, seed] = [values.letters, values.heat, values.seed].map(Number);
  if (!Number.isInteger(count) || count < 1) throw new Error('--letters should be a whole number, 1 or more.');
  if (!(heat > 0 && heat < Infinity)) throw new Error('--heat should be more than 0.');
  if (!Number.isInteger(seed)) throw new Error('--seed should be a whole number.');

  const model = MiniGPT.load(values.model);
  const words = positionals.join(' ');
  const unknown = [...new Set(words)].filter(letter => !model.number.has(letter));
  if (unknown.length) console.log(`(It has never seen these, so it ignores them: ${unknown.join(' ')})`);
  process.stdout.write(words);
  for (const letter of write(model, words, { count, heat, random: seeded(seed) })) process.stdout.write(letter);
  console.log("\n\n(Made up by the model. Don't trust its facts.)");
}

if (require.main === module) {
  try {
    main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

module.exports = { write };
