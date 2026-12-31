const fs = require('fs');
const path = require('path');

// Finds the text to learn from: Wikipedia articles, a plain text file, or the 118 elements.

const MOST_LETTERS = 160; // rarer letters are left out, or a wiki would need thousands
const SHORTEST = 200; // letters in the shortest wiki article worth reading

const ENTITIES = {
  amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '–', mdash: '—',
  minus: '−', times: '×', deg: '°', hellip: '…'
};

function unescape(text) {
  return text.replace(/&(?:#(\d+)|#x([0-9a-f]+)|(\w+));/gi, (whole, decimal, hex, name) => {
    if (name) return ENTITIES[name.toLowerCase()] ?? whole;
    const code = decimal ? parseInt(decimal, 10) : parseInt(hex, 16);
    return code <= 0x10ffff ? String.fromCodePoint(code) : '';
  });
}

// Replaces each outermost pair of marks, and all that is between them.
function nested(text, open, close, replace) {
  let out = '';
  let depth = 0;
  let start = 0;
  for (let i = 0; i < text.length;) {
    if (text.startsWith(open, i)) {
      if (depth === 0) {
        out += text.slice(start, i);
        start = i + open.length;
      }
      depth++;
      i += open.length;
    } else if (depth > 0 && text.startsWith(close, i)) {
      depth--;
      if (depth === 0) {
        out += replace(text.slice(start, i));
        start = i + close.length;
      }
      i += close.length;
    } else {
      i++;
    }
  }
  return depth === 0 ? out + text.slice(start) : out; // a mark that never closes drops the rest
}

// What a reader sees of a link: nothing for pictures and categories.
function linkText(link) {
  if (/^\s*(file|image|category)\s*:/i.test(link)) return '';
  return link.slice(link.lastIndexOf('|') + 1).replace(/^:/, '');
}

// Turns wiki markup into plain sentences.
function clean(markup) {
  let text = markup
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<ref[^<>]*\/>/gi, '')
    .replace(/<(ref|gallery|math|timeline)\b[^<>]*>[\s\S]*?<\/\1>/gi, '');
  text = nested(text, '{{', '}}', () => '');
  text = nested(text, '{|', '|}', () => '');
  text = nested(text, '[[', ']]', linkText);
  text = text
    .replace(/\[(?:https?:)?\/\/[^\s\]]*\s*([^\]]*)\]/g, '$1')
    .replace(/<\/?[a-z][^<>]*>/gi, '');
  return unescape(text)
    .replace(/^=+\s*(.*?)\s*=+\s*$/gm, '$1')
    .replace(/^[*#:;]+\s*/gm, '')
    .replace(/'{2,}/g, '')
    .replace(/__[A-Z]+__/g, '')
    .replace(/\(\s*[,;]*\s*\)/g, '')
    .replace(/[ \t\u00a0]+/g, ' ')
    .replace(/ ?\n\s*/g, '\n')
    .trim();
}

// Reads one page of a dump. Returns nothing for talk pages, redirects and very short pages.
function readPage(xml) {
  const inside = pattern => unescape((xml.match(pattern) || ['', ''])[1]);
  if (inside(/<ns>(.*?)<\/ns>/) !== '0' || /<redirect\b/.test(xml)) return null;
  const text = clean(inside(/<text(?:\s[^>]*[^>/])?>([\s\S]*?)<\/text>/));
  return text.length < SHORTEST ? null : `${inside(/<title>(.*?)<\/title>/)}\n${text}`;
}

// Reads articles one at a time, so that a huge dump doesn't fill the memory.
async function readDump(file, most) {
  const articles = [];
  let waiting = '';
  for await (const chunk of fs.createReadStream(file, 'utf8')) {
    const pages = (waiting + chunk).split('</page>');
    waiting = pages.pop();
    for (const page of pages) {
      const article = readPage(page.slice(page.indexOf('<page>')));
      if (article) articles.push(article);
      if (articles.length === most) return articles;
    }
  }
  if (articles.length === 0) throw new Error('I found no Wikipedia articles in that file.');
  return articles;
}

async function readArticles(file, most) {
  if (!fs.existsSync(file)) throw new Error(`I can't find ${file}.`);
  if (/\.xml$/i.test(file)) return readDump(file, most);
  if (/\.txt$/i.test(file)) return [fs.readFileSync(file, 'utf8')];
  throw new Error('The file should end in .xml or .txt. Unpack a .bz2 file first.');
}

// Writes one short article for each element, so there is always something to learn.
function practice() {
  const file = path.join(__dirname, '..', '..', 'elements.csv');
  const [head, ...rows] = fs.readFileSync(file, 'utf8').trim().split(/\r?\n/).map(line => line.split(','));
  return rows.map(row => {
    const { name, symbol, number, grams_per_unit: grams, cube_place: place } =
      Object.fromEntries(head.map((column, i) => [column, row[i]]));
    return `${name}\n${name} is a chemical element. Its symbol is ${symbol} and its number is ${number}. ` +
      `One mole of ${name.toLowerCase()} weighs ${grams} grams. On the cube, ${name.toLowerCase()} is at ${place}.`;
  });
}

// Mixes the articles, lists the letters they use, and keeps back a tenth to check the model with.
function gather(articles, random) {
  const mixed = [...articles];
  for (let i = mixed.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [mixed[i], mixed[j]] = [mixed[j], mixed[i]];
  }
  const all = [...`${mixed.join('\n\n')}\n\n`];
  const counts = new Map();
  for (const letter of all) counts.set(letter, (counts.get(letter) || 0) + 1);
  const letters = [...counts].sort((a, b) => b[1] - a[1]).slice(0, MOST_LETTERS).map(([letter]) => letter);
  const cut = Math.floor(all.length * 0.9);
  return { letters: letters.sort().join(''), seen: all.slice(0, cut), unseen: all.slice(cut) };
}

module.exports = { clean, readArticles, practice, gather };
