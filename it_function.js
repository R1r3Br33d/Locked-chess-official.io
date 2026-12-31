// It Function for the web page: the 26 letters of it_function.py, step for step.
// The word lists and rules come from it_words.js, which tree_page.py writes from the Python files.
// Each part names the Python function it follows. Change both together.
const ItFunction = D => {
'use strict';
const own = (table, key) => Object.prototype.hasOwnProperty.call(table, key) ? table[key] : undefined;
const sets = {};
const within = (name, word) => (sets[name] ??= new Set(D[name])).has(word);
const ends = (word, list) => list.some(end => word.endsWith(end));
const fail = message => { throw new Error(message); };

// ---- sentence_sorter.py
const LISTS = new Map();
for (const [place, words] of D.lists) for (const word of words.split(' ')) {
  if (!LISTS.has(word)) LISTS.set(word, []);
  LISTS.get(word).push(place.split('/'));
}
const allowed = word => LISTS.get(word) || [];

function split(sentence) {
  const parts = [];
  for (const [token] of sentence.replace(/\u2019/g, "'").matchAll(/[\p{L}\p{N}_]+(?:['-][\p{L}\p{N}_]+)*|[^\p{L}\p{N}_\s]/gu)) {
    const low = token.toLowerCase(), short = own(D.contractions, low);
    if (short) { parts.push(...short.split(' ')); continue; }
    if (low.endsWith("'s") && within('isShort', low.slice(0, -2))) { parts.push(token.slice(0, -2), 'is'); continue; }
    const ending = D.endings.find(([end]) => low.endsWith(end) && low.length > end.length);
    if (ending) parts.push(token.slice(0, -ending[0].length), ending[1]); else parts.push(token);
  }
  return parts;
}

function bases(word) {
  const found = [];
  if (own(D.irregular, word)) found.push([D.irregular[word], ['verbs']]);
  if (own(D.plurals, word)) found.push([D.plurals[word], ['nouns']]);
  for (const [ending, types] of [['s', ['nouns', 'verbs']], ['ed', ['verbs']], ['ing', ['verbs']], ['er', ['adjectives']], ['est', ['adjectives']]]) {
    if (!word.endsWith(ending) || word.length <= ending.length + 1) continue;
    const stem = word.slice(0, -ending.length);
    found.push([stem, types]);
    if (ending === 's') {
      if (stem.endsWith('ie')) found.push([stem.slice(0, -2) + 'y', types]);
      else if (stem.endsWith('e')) found.push([stem.slice(0, -1), types]);
      continue;
    }
    found.push([stem + 'e', types]);
    if (stem.endsWith('i')) found.push([stem.slice(0, -1) + 'y', types]);
    if (stem.length > 2 && stem.at(-1) === stem.at(-2)) found.push([stem.slice(0, -1), types]);
  }
  return found;
}

function choices(text) {
  const low = text.toLowerCase(), found = [...allowed(low)];
  const has = c => found.some(f => f[0] === c[0] && f[1] === c[1]);
  for (const [base, types] of bases(low)) found.push(...allowed(base).filter(c => types.includes(c[0]) && !has(c)));
  if (low.endsWith('ly') && !found.length) {
    const stem = low.slice(0, -2);
    for (const base of [stem, stem.endsWith('i') ? stem.slice(0, -1) + 'y' : stem]) if (allowed(base).some(c => c[0] === 'adjectives')) return [['adverbs', 'manner']];
  }
  return found;
}

const make = (text, type, group, guessed = false) => ({text, type, group, guessed, low: text.toLowerCase()});
const kindsOf = options => new Set(options.map(c => c[0]));
const some = (set, ...names) => names.some(name => set.has(name));
const every = (set, ...names) => names.every(name => set.has(name));
const only = (set, name) => set.size === 1 && set.has(name);

function label(sentence) {
  const texts = split(sentence), done = [];
  const options = texts.map(t => /^[\p{L}\p{N}]/u.test(t) ? choices(t) : [['mark', '']]);
  texts.forEach((text, i) => done.push(decide(i, text, texts, options, done, sentence)));
  return done;
}

function decide(i, text, texts, options, done, sentence) {
  const low = text.toLowerCase(), here = options[i], types = kindsOf(here);
  const before = done.length && done.at(-1).type !== 'mark' ? done.at(-1) : null, prev = before && before.type;
  const after = i + 1 < texts.length ? kindsOf(options[i + 1]) : new Set(['mark']);
  const phrase = !after.size || some(after, 'nouns', 'adjectives', 'determiners', 'pronouns');
  const inPhrase = prev === 'determiners' || prev === 'adjectives';
  const word = (kind, group) => make(text, kind, group || (here.find(c => c[0] === kind) || ['', ''])[1]);
  const verbAhead = () => {
    for (const later of options.slice(i + 1)) { const kinds = kindsOf(later); if (kinds.has('mark')) return false; if (kinds.has('verbs')) return true; }
    return false;
  };
  if (only(types, 'mark')) return make(text, 'mark', '');
  if (/^\p{Nd}+$/u.test(text)) return make(text, 'determiners', 'numbers');
  if (low.endsWith("'s")) return make(text, 'determiners', 'possessives');
  if (!here.length) return guess(text, i, done, before, after, inPhrase);
  if (low === 'to') {
    const next = i + 1 < texts.length ? texts[i + 1].toLowerCase() : '';
    return allowed(next).some(c => c[0] === 'verbs') || !after.size ? make(text, 'particle', 'purpose') : word('prepositions');
  }
  if (low === 'that' && phrase && prev === 'verbs' && verbAhead() && some(after, 'determiners', 'pronouns')) return word('conjunctions');
  if (low === 'so' && some(after, 'adjectives', 'adverbs')) return make(text, 'adverbs', 'degree');
  if (low === 'no') return word(only(after, 'mark') ? 'interjections' : 'determiners');
  if (['when', 'where', 'how', 'why'].includes(low)) {
    const asks = sentence.trimEnd().endsWith('?') && !before;
    return word(asks || !types.has('conjunctions') ? 'adverbs' : 'conjunctions');
  }
  if (every(types, 'determiners', 'pronouns')) {
    let noun = !after.size || some(after, 'nouns', 'adjectives');
    if (after.has('determiners') && ['this', 'that', 'these', 'those'].includes(low)) noun = options[i + 1].some(c => c[1] === 'numbers');
    return word(noun ? 'determiners' : 'pronouns');
  }
  if (every(types, 'prepositions', 'conjunctions')) return word(verbAhead() && holdsClause(i, options) ? 'conjunctions' : 'prepositions');
  if (every(types, 'adverbs', 'conjunctions')) return word(only(after, 'mark') ? 'adverbs' : 'conjunctions');
  if (types.has('prepositions')) {
    if (types.has('verbs') && ['pronouns', 'nouns', 'particle'].includes(prev)) return word('verbs');
    return phrase ? word('prepositions') : word('adverbs', types.has('adverbs') ? null : 'place');
  }
  if (every(types, 'determiners', 'nouns')) {
    let counts = some(after, 'nouns', 'adjectives') || !after.size;
    if (prev === 'determiners' && after.has('verbs') && i + 2 < texts.length) counts = counts || kindsOf(options[i + 2]).has('verbs');
    return word(counts ? 'determiners' : 'nouns');
  }
  if (every(types, 'adjectives', 'adverbs')) {
    const describes = inPhrase || after.has('nouns') || before && before.group === 'being' || prev === 'adverbs' && done.length > 1 && done.at(-2).group === 'being';
    return word(describes ? 'adjectives' : 'adverbs');
  }
  if (types.has('verbs') && some(types, 'nouns', 'adjectives')) {
    const other = types.has('adjectives') ? 'adjectives' : 'nouns';
    if (inPhrase || prev === 'prepositions') return word(other);
    if (other === 'adjectives' && before && before.group === 'being') return word('adjectives');
    if ([null, 'pronouns', 'nouns', 'particle', 'verbs', 'adverbs'].includes(prev)) {
      if (prev === 'verbs' && before.group !== 'helping' && before.group !== 'being') return word(types.has('nouns') ? 'nouns' : other);
      return word('verbs');
    }
    return word(other);
  }
  if (only(types, 'verbs') && inPhrase && here[0][1] !== 'being' && here[0][1] !== 'helping') return some(after, 'nouns', 'adjectives') ? make(text, 'adjectives', 'quality') : make(text, 'nouns', 'things');
  if (types.has('adjectives') && !some(after, 'nouns', 'adjectives') && after.size) {
    const one = i + 1 < texts.length && texts[i + 1].toLowerCase() === 'one';
    if ((prev === 'determiners' || prev === 'prepositions') && !one) return make(text, 'nouns', 'things');
  }
  return make(text, here[0][0], here[0][1]);
}

function holdsClause(i, options) {
  let subject = false;
  for (const later of options.slice(i + 1)) {
    const kinds = kindsOf(later);
    if (!kinds.size || some(kinds, 'nouns', 'pronouns')) {
      if (subject && later.some(c => c[1] === 'subject')) return false;
      subject = true;
    } else if (kinds.has('verbs')) return subject;
  }
  return false;
}

function guess(text, i, done, before, after, inPhrase) {
  const low = text.toLowerCase(), prev = before && before.type, big = /^\p{Lu}/u.test(text);
  const say = (kind, group) => make(text, kind, group, true);
  if (big && i > 0) return say('nouns', 'people');
  if (low.endsWith('ly')) return say('adverbs', 'manner');
  if (inPhrase) return some(after, 'nouns', 'adjectives') ? say('adjectives', 'quality') : say('nouns', 'things');
  const negated = before && before.low === 'not' && done.length > 1 && done.at(-2).group === 'helping';
  if (prev === 'particle' || negated || before && before.group === 'helping') return say('verbs', 'action');
  if (prev === 'nouns' || prev === 'pronouns' || prev === 'adverbs' && ends(low, ['ed', 's'])) return say('verbs', 'action');
  if (big && (after.has('verbs') || !after.size)) return say('nouns', 'people');
  return say('nouns', 'things');
}

// ---- word_bonds.py
const hands = word => own(D.hands, word);
function baseVerb(word) {
  if (word.group === 'being') return 'be';
  if (['has', 'had'].includes(word.low)) return 'have';
  if (['does', 'did', 'done'].includes(word.low)) return 'do';
  return [word.low, ...bases(word.low).map(b => b[0]), ...own(D.past, word.low) ? [D.past[word.low]] : []].find(hands) || null;
}

// ---- word_engine.py
const ODD = new Map(D.odd.map(([root, suffix, word]) => [root + '+' + suffix, word]));
const roots = word => own(D.roots, word);
const VOWELS = 'aeiou';
const syllables = word => Math.max(1, (word.replace(/([^aeiouyl])e$/, '$1').match(/[aeiouy]+/g) || []).length);
const afterConsonant = word => word.length > 1 && !VOWELS.includes(word.at(-2));

function withoutFront(verb) {
  for (const front of D.inFront) if (verb.startsWith(front) && (roots(verb.slice(front.length)) || []).includes('verb')) return verb.slice(front.length);
  return verb;
}

function doubles(root, suffix) {
  if (!['able', 'ed', 'en', 'er', 'est', 'ing', 'ish', 'y'].includes(suffix)) return false;
  if (within('stressed', root)) return !(suffix === 'able' && root.endsWith('fer'));
  return /^(?:[^aeiou]*|[^aeiou]*qu)[aeiou][bdfgklmnprstvz]$/.test(withoutFront(root));
}

function addSuffix(root, suffix, kind) {
  if (ODD.has(root + '+' + suffix)) return ODD.get(root + '+' + suffix);
  const base = withoutFront(root);
  if (suffix === 'ed' && ODD.has(base + '+ed')) return root.slice(0, root.length - base.length) + ODD.get(base + '+ed');
  if (suffix === 's') {
    if (/[^aeiou]man$/.test(root) && !ends(root, ['german', 'norman'])) return root.slice(0, -3) + 'men';
    if (root.endsWith('sis')) return root.slice(0, -2) + 'es';
    if (/^[^aeiou]*u?[aeiou]z$/.test(root)) return root + 'zes';
    if (ends(root, ['s', 'x', 'z', 'sh', 'ch']) && !within('hardCh', root)) return root + 'es';
    if (within('esAfterO', base)) return root + 'es';
    if (root.endsWith('y') && afterConsonant(root)) return root.slice(0, -1) + 'ies';
    return root + 's';
  }
  if ((suffix === 'er' || suffix === 'est') && kind === 'adjective') {
    const long = syllables(root);
    if (long > 2 || long === 2 && !ends(root, ['y', 'ow', 'le', 'er', 'et'])) return (suffix === 'er' ? 'more ' : 'most ') + root;
  }
  if (suffix === 'er' && kind === 'verb' && !within('stressed', root) && (syllables(root) > 1 || within('latin', root) || root === 'act') && /ate$|ct$|[^aeiou]it$|(ib|ec)ute$/.test(root)) return root.replace(/e$/, '') + 'or';
  if (suffix === 'able' && root.endsWith('ate') && syllables(root) > 2) return root.slice(0, -3) + 'able';
  if (suffix === 'tion' || suffix === 'ive') {
    let [ending, change] = (suffix === 'ive' ? [...D.ive, ...D.tion] : D.tion).find(([end]) => root.endsWith(end)) || ['', 'ation'];
    if (!ending && ends(root, ['e', 'y'])) { ending = root.at(-1); change = ending === 'e' ? 'ation' : 'iation'; }
    if (suffix === 'ive') change = change.replace(/ion$/, 'ive');
    return root.slice(0, root.length - ending.length) + change;
  }
  return (VOWELS + 'y').includes(suffix[0]) ? beforeVowel(root, suffix) : beforeConsonant(root, suffix);
}

function beforeVowel(root, suffix) {
  if (doubles(root, suffix)) return root + root.at(-1) + suffix;
  if (root.endsWith('ic') && ['ed', 'er', 'ing', 'y'].includes(suffix) && syllables(root) > 1) return root + 'k' + suffix;
  for (const [ending, change] of own(D.changes, suffix) || []) if (root.endsWith(ending)) return root.slice(0, -ending.length) + change;
  if (root.endsWith('ie') && suffix === 'ing') return root.slice(0, -2) + 'ying';
  if (root.endsWith('e')) {
    if (suffix[0] === 'e') return root + suffix.slice(1);
    if (ends(root, ['ee', 'oe', 'ye']) && suffix !== 'y') return root + suffix;
    if (ends(root, ['ce', 'ge']) && 'ao'.includes(suffix[0]) && suffix !== 'al') return root + suffix;
    return root.slice(0, -1) + suffix;
  }
  if (root.endsWith('y') && afterConsonant(root)) {
    if (['ic', 'ist', 'ity', 'ize'].includes(suffix) && syllables(root) > 2) return root.slice(0, -1) + suffix;
    if (!'iy'.includes(suffix[0]) && !(suffix === 'er' && syllables(root) === 1)) return root.slice(0, -1) + 'i' + suffix;
  }
  return root + suffix;
}

function beforeConsonant(root, suffix) {
  if (suffix === 'ly') {
    if (ends(root, ['true', 'due'])) return root.slice(0, -1) + 'ly';
    if (root.endsWith('le') && afterConsonant(root.slice(0, -1))) return root.slice(0, -1) + 'y';
    if (root.endsWith('ll')) return root + 'y';
    if (root.endsWith('ic')) return root + 'ally';
  }
  if (root.endsWith('y') && afterConsonant(root) && syllables(root) > 1 && ['ful', 'less', 'ly', 'ment', 'ness'].includes(suffix)) return root.slice(0, -1) + 'i' + suffix;
  return root.endsWith(suffix[0].repeat(2)) ? root + '-' + suffix : root + suffix;
}

function addPrefix(prefix, word, rootOnly = false) {
  let front = '';
  if (word.startsWith('more ') || word.startsWith('most ')) { front = word.slice(0, 5); word = word.slice(5); }
  const first = word[0], is = (...names) => names.includes(prefix);
  let joined = prefix + word;
  if (is('in', 'con', 'en') && 'bmp'.includes(first)) joined = prefix.slice(0, -1) + 'm' + word;
  else if (is('in', 'con') && 'lr'.includes(first)) joined = prefix.slice(0, -1) + first + word;
  else if (is('ex') && !rootOnly) joined = 'ex-' + word;
  else if (is('ex') && first === 's') joined = 'ex' + word.slice(1);
  else if (is('ex') && 'djlmrv'.includes(first)) joined = 'e' + word;
  else if (is('sub') && rootOnly && first === 'p') joined = 'sup' + word;
  else if (is('sub') && rootOnly && word.startsWith('sp')) joined = 'su' + word;
  else if (is('trans') && first === 's') joined = 'tran' + word;
  else if (prefix.at(-1) === first && 'io'.includes(first)) joined = prefix + '-' + word;
  return front + joined;
}

const fit = (part, table, kinds) => { const use = table[part].find(u => kinds.includes(u[0])); return use ? [use, true] : [table[part][0], !kinds.length]; };

function build(prefixes, root, suffixes) {
  let kinds = roots(root) || [], text = root, fine = true;
  const apply = (part, table) => { const [use, fits] = fit(part, table, kinds); fine &&= fits; kinds = use[1]; return use; };
  const waiting = [...prefixes].reverse(), later = [...suffixes], fronts = [];
  while (waiting.length || later.length) {
    if (waiting.length && !(later.length && waits(waiting[0], kinds, later))) { const prefix = waiting.shift(); fronts.push([prefix, apply(prefix, D.prefixes)[0] === 'root']); continue; }
    const suffix = later.shift();
    text = addSuffix(text, suffix, apply(suffix, D.suffixes)[0]);
  }
  for (const [prefix, rootOnly] of fronts) text = addPrefix(prefix, text, rootOnly);
  return {text, fine};
}

function waits(prefix, kinds, later) {
  const takes = D.prefixes[prefix].map(u => u[0]), both = takes.filter(k => kinds.includes(k)), patient = within('patient', prefix);
  if (both.includes('adjective') || both.includes('root')) return false;
  const wanted = patient || !kinds.length ? ['adjective'] : takes.filter(k => !kinds.includes(k));
  if (both.length && !patient) return false;
  for (const suffix of later) {
    kinds = fit(suffix, D.suffixes, kinds)[0][1];
    if (wanted.some(k => takes.includes(k) && kinds.includes(k)) && suffix !== 'ing') return true;
  }
  return false;
}

const spelled = new Map();
function spellings(word, suffix) {
  const key = word + '+' + suffix;
  if (spelled.has(key)) return spelled.get(key);
  const found = D.odd.filter(([, end, odd]) => end === suffix && odd === word).map(odd => odd[0]), tries = new Set();
  for (const tail of D.tails) for (let cut = Math.max(1, word.length - suffix.length - 3); cut < word.length; cut++) tries.add(word.slice(0, cut) + tail);
  const changes = suffix === 'tion' ? D.tion : suffix === 'ive' ? [...D.ive, ...D.tion.map(([end, change]) => [end, change.replace(/ion$/, 'ive')])] : own(D.changes, suffix) || [];
  for (const [ending, change] of changes) if (word.endsWith(change)) tries.add(word.slice(0, -change.length) + ending);
  if (suffix === 'able') tries.add(word.slice(0, -4) + 'ate');
  for (const root of [...tries].sort((a, b) => a.length - b.length || (a < b ? -1 : 1))) if (root.length > 1 && !found.includes(root) && D.suffixes[suffix].some(use => addSuffix(root, suffix, use[0]) === word)) found.push(root);
  spelled.set(key, found);
  return found;
}

function* suffixSplits(word, most = 4, after = null) {
  yield [word, []];
  if (!most) return;
  for (const suffix of Object.keys(D.suffixes)) {
    const follows = own(D.follows, suffix);
    if (after && follows && !follows.includes(after)) continue;
    for (const base of spellings(word, suffix)) if (base !== word) for (const [root, before] of suffixSplits(base, most - 1, suffix)) yield [root, [...before, suffix]];
  }
}

function* prefixSplits(word, most = 2) {
  yield [[], word];
  if (!most) return;
  for (const prefix of Object.keys(D.prefixes)) for (let cut = 1; cut < Math.min(prefix.length + 2, word.length - 1); cut++) for (const rest of [word.slice(cut), 's' + word.slice(cut)]) {
    if (word === addPrefix(prefix, rest) || word === addPrefix(prefix, rest, true)) for (const [before, root] of prefixSplits(rest, most - 1)) yield [[prefix, ...before], root];
  }
}

// compares lists the way Python compares tuples
function order(a, b) {
  if (!Array.isArray(a)) return a < b ? -1 : a > b ? 1 : 0;
  for (let i = 0; i < Math.min(a.length, b.length); i++) { const way = order(a[i], b[i]); if (way) return way; }
  return a.length - b.length;
}
const least = list => list.reduce((a, b) => order(b, a) < 0 ? b : a);

const apart = new Map();
function takeApart(word) {
  if (!apart.has(word)) apart.set(word, takeApartNow(word));
  return apart.get(word);
}
function takeApartNow(word) {
  const whole = {prefixes: [], root: word, suffixes: []}, as = best => ({prefixes: best[1][0], root: best[1][1], suffixes: best[1][2]});
  let best = [];
  for (const [prefixes, core] of prefixSplits(word)) for (const [root, suffixes] of suffixSplits(core)) {
    const known = roots(root);
    if (!known) continue;
    const built = build(prefixes, root, suffixes);
    if (built.text === word && built.fine && (prefixes.length || !(known.length === 1 && known[0] === 'root'))) best.push([[prefixes.length, -suffixes.length, -root.length], [prefixes, root, suffixes]]);
  }
  if (best.length && !within('common', word)) return as(least(best));
  if (roots(word) || LISTS.has(word)) return whole;
  best = [];
  for (const [prefixes, core] of prefixSplits(word, 1)) for (const [root, suffixes] of suffixSplits(core, 3)) {
    if (root.length > 2 && /[aeiouy]/.test(root) && suffixes.every(s => within('clear', s)) && (suffixes.length || prefixes.every(p => within('clearFront', p)) && root.length > 3)
      && prefixes.length + suffixes.length && natural(root, suffixes) && build(prefixes, root, suffixes).text === word) best.push([[-suffixes.length, prefixes.length, root.length], [prefixes, root, suffixes]]);
  }
  return best.length ? as(least(best)) : whole;
}

function natural(root, suffixes) {
  if (!/[aeiouy]/.test(root.replace(/e$/, '')) || /[^bdfgkpstz]le$/.test(root)) return false;
  if (suffixes[0] === 's' && ends(root, ['s', 'i', 'u'])) return false;
  if (/([^aeiouls])\1$|[^aeiouy](?:[cvz]|[^lrsn]l)$|[uvjq]$/.test(root)) return false;
  if (/[aeiouy][cv]$/.test(root) && !root.endsWith('ic')) return false;
  return !/[^aeiou]{4}/.test(root);
}

// ---- point_of_view.py
const PERSON = ['person', 'number', 'subject', 'object', 'own', 'owned', 'self', 'be', 'was', 'have'];
const PEOPLE = Object.fromEntries(Object.entries(D.people).map(([name, row]) => [name, Object.fromEntries(PERSON.map((key, i) => [key, row[i]]))]));
const ROLES = ['subject', 'object', 'own', 'owned', 'self'];
const who = low => own(D.who, low);
const shaky = word => word.type === 'adjectives' || word.type === 'nouns';

function conjugate(verb, old, now, past) {
  if (['am', 'is', 'are'].includes(verb)) return PEOPLE[now].be;
  if (['was', 'were'].includes(verb)) return PEOPLE[now].was;
  if (['have', 'has'].includes(verb)) return PEOPLE[now].have;
  const solo = name => within('solo', name);
  if (['do', 'does'].includes(verb)) return solo(now) ? 'does' : 'do';
  if (within('modals', verb) || solo(old) === solo(now)) return verb;
  if (solo(old)) {
    if (!verb.endsWith('s') || verb.endsWith('ss')) return verb;
    const known = bases(verb).map(b => b[0]).filter(base => hands(base) || allowed(base).some(c => c[0] === 'verbs'));
    if (known.length) return verb.endsWith('ies') ? known.at(-1) : known[0];
    if (verb.endsWith('ies') && verb.length > 4) return verb.slice(0, -3) + 'y';
    return /(?:s|x|z|ch|sh|o)es$/.test(verb) ? verb.slice(0, -2) : verb.slice(0, -1);
  }
  if (within('unchanged', verb) && past || own(D.past, verb) || own(D.irregular, verb)) return verb;
  if (verb.endsWith('ed') && !hands(verb) && verb.length > 4 && bases(verb).some(b => b[1].length === 1 && b[1][0] === 'verbs')) return verb;
  return addSuffix(verb, 's');
}

function join(words, short) {
  words = words.filter(Boolean);
  if (!short || words.length !== 2) return words.join(' ');
  const [first, second] = words;
  if (second === 'not') return first === 'am' ? 'am not' : own(D.shortNot, first) || first + "n't";
  return first + (own(D.short, second) || ' ' + second);
}

class Story {
  constructor(text) {
    this.text = text.replace(/\u2019/g, "'");
    this.tokens = [...this.text.matchAll(/[\p{L}\p{N}_]+(?:['-][\p{L}\p{N}_]+)*|[^\p{L}\p{N}_\s]/gu)].map(m => ({text: m[0], start: m.index, end: m.index + m[0].length}));
    this.parts = []; this.phrase = [];
    let group = [];
    this.tokens.forEach((token, number) => {
      group.push(...split(token.text).map(word => [word, number]));
      if ('.!?'.includes(token.text) || number === this.tokens.length - 1) {
        label(group.map(g => g[0]).join(' ')).slice(0, group.length).forEach((word, i) => this.parts.push({...word, token: group[i][1], first: i === 0, quoted: false, who: null, role: null}));
        group = [];
      }
    });
    let open = false;
    for (const part of this.parts) {
      if (['"', '\u201c', '\u201d'].includes(part.text)) { open = part.text === '\u201c' || part.text === '"' && !open; part.quoted = true; }
      part.quoted ||= open;
    }
    this.past = this.parts.some(({low}) => own(D.past, low) && !hands(low) || within('pastCues', low) || ['was', 'were', 'did'].includes(low));
    this.parts.forEach((part, i) => {
      if (!who(part.low) || part.quoted) return;
      part.who = who(part.low); part.role = this.role(i);
      const after = this.near(i, 1);
      if (part.role === 'subject' && after !== null && this.turned(i) === null && shaky(this.parts[after])) Object.assign(this.parts[after], {type: 'verbs', group: 'action'});
    });
    this.main = this.findMain();
  }
  near(i, step) {
    const P = this.parts;
    for (i += step; i >= 0 && i < P.length && P[i].type === 'adverbs' && P[i].group !== 'question';) i += step;
    return i >= 0 && i < P.length && P[i].type !== 'mark' ? i : null;
  }
  turned(i) {
    const P = this.parts; let at = i - 1;
    if (at < 0 || P[at].low === 'not' && at < 1) return null;
    if (P[at].low === 'not') at--;
    const verb = P[at];
    if (verb.type !== 'verbs' || !['being', 'helping'].includes(verb.group) && !['do', 'does', 'did', 'have', 'has', 'had'].includes(verb.low)) return null;
    const before = this.near(at, -1);
    if (before !== null && (['nouns', 'determiners'].includes(P[before].type) || P[before].type === 'pronouns' && P[before].group !== 'question')) return null;
    return at;
  }
  role(i) {
    const P = this.parts, part = P[i], roles = ROLES.filter(role => PEOPLE[part.who][role].toLowerCase() === part.low), same = (...names) => roles.length === names.length && names.every(name => roles.includes(name));
    if (roles.length === 1) return roles[0];
    if (same('own', 'owned')) return part.type === 'determiners' ? 'own' : 'owned';
    if (same('object', 'own')) return part.type === 'determiners' ? 'own' : 'object';
    const after = this.near(i, 1), before = i - 1;
    if (this.turned(i) !== null) return 'subject';
    if (after === null || P[after].type !== 'verbs') {
      const starts = part.first || ['mark', 'conjunctions'].includes(P.at(before).type), joined = i + 2 < P.length && P[i + 1].low === 'and', acts = after !== null && shaky(P[after]);
      return starts && (joined || acts) ? 'subject' : 'object';
    }
    const low = before >= 0 ? P[before].low : null, verbs = low === null ? [] : [low, own(D.past, low) || low, ...bases(low).map(b => b[0])];
    if (verbs.some(verb => hands(verb) && hands(verb)[1] === 3)) return 'object';
    return verbs.some(verb => within('senses', verb)) && hands(P[after].low) && P[after].group !== 'helping' ? 'object' : 'subject';
  }
  findMain() {
    const people = this.parts.filter(part => part.who);
    for (const wanted of [['I', 'we'], ['you', 'you all']]) {
      const found = people.map(part => part.who).filter(name => wanted.includes(name));
      if (found.length) return found.includes('you all') ? 'you all' : found.includes('I') ? 'I' : found[0];
    }
    this.phrase = this.firstDoer();
    const named = people.filter(part => part.who !== 'it' || this.phrase.length);
    if (this.phrase.length) {
      const after = named.filter(part => part.token > this.phrase.at(-1).token && part.role !== 'object');
      for (const part of this.phrase) part.role = 'name';
      return after.length ? after[0].who : this.many() ? 'they all' : 'name';
    }
    const subjects = named.filter(part => part.role === 'subject'), doers = subjects.length ? subjects : named;
    return doers.length ? doers[0].who : null;
  }
  firstDoer() {
    const found = [];
    for (const part of this.parts) {
      if (part.quoted) return [];
      if (part.type === 'verbs') return found.length && found.at(-1).type === 'nouns' && part.group !== 'question' ? found : [];
      if (!['determiners', 'adjectives', 'nouns'].includes(part.type) || part.who) return [];
      found.push(part);
    }
    return [];
  }
  many() {
    const last = this.phrase.at(-1), verb = this.parts[this.parts.indexOf(last) + 1].low;
    if (['are', 'were', 'have', 'do'].includes(verb)) return true;
    if (['is', 'was', 'has', 'does'].includes(verb) || verb.endsWith('s') && !hands(verb)) return false;
    if (hands(verb) && !own(D.past, verb) && !within('unchanged', verb)) return true;
    return last.text === last.low && last.text !== last.text.toUpperCase() && /[^siu]s$/.test(last.low);
  }
  person() { return PEOPLE[this.main] ? PEOPLE[this.main].person : '3rd'; }
  targets() {
    if (this.main === null) return [];
    const names = ['I', 'he', 'she', 'it', 'name'].includes(this.main) ? ['I', 'you', 'he', 'she', 'they'] : ['we', 'they all'].includes(this.main) ? ['we', 'you all', 'they all'] : ['I', 'we', 'you', 'he', 'she', 'they'];
    return names.filter(name => PEOPLE[name].person !== this.person());
  }
  retell(target) {
    const P = this.parts, swap = {[this.main]: target}, plural = {'1st': 'we', '2nd': 'you all', '3rd': 'they all'}[PEOPLE[target].person];
    if (this.main === 'I') { swap.we = plural; swap.you = swap['you all'] = target === 'you' ? 'I' : 'they'; }
    else if (this.main === 'we') swap.you = swap['you all'] = target === 'you all' ? 'we' : 'they all';
    else if (this.main === 'you' || this.main === 'you all') swap.you = swap['you all'] = target;
    const words = P.map(part => part.text);
    let doing = null;
    for (const [i, part] of P.entries()) {
      if (part.type === 'conjunctions' || '.!?;'.includes(part.text)) { const after = this.near(i, 1); if (after === null || P[after].type !== 'verbs') doing = null; }
      if (part.role === 'name') {
        doing = this.main;
        words[i] = part === this.phrase[0] ? PEOPLE[target].subject : '';
        if (part === this.phrase.at(-1)) this.agree(words, i, PEOPLE[this.main] ? this.main : 'it', target);
        continue;
      }
      if (!own(swap, part.who) || part.quoted) continue;
      if (part.role === 'object' && doing === part.who && this.person() === '3rd') continue;
      words[i] = PEOPLE[swap[part.who]][part.role];
      if (part.role === 'subject') { doing = part.who; this.agree(words, i, part.who, swap[part.who]); }
    }
    return this.write(words);
  }
  agree(words, i, old, now) {
    const P = this.parts;
    if ([i - 1, i + 1].some(at => P[at] && ['and', 'or', 'nor'].includes(P[at].low)) && this.withPartner(i)) return;
    let at = this.turned(i);
    if (at !== null) { words[at] = conjugate(P[at].low, old, now, this.past); return; }
    at = this.near(i, 1);
    if (at !== null && P[at].type !== 'verbs') return;
    while (at !== null) {
      words[at] = conjugate(P[at].low, old, now, this.past);
      if (['helping', 'being'].includes(P[at].group) && this.helps(at)) return;
      at = this.nextVerb(at);
    }
  }
  withPartner(i) {
    const P = this.parts;
    for (const step of [-1, 1]) {
      const at = i + step;
      if (!(at > 0 && at < P.length - 1 && ['and', 'or', 'nor'].includes(P[at].low))) continue;
      let other = at + step;
      if (step > 0) while (other < P.length && ['determiners', 'adjectives'].includes(P[other].type)) other++;
      if (other < P.length && ['nouns', 'pronouns'].includes(P[other].type)) {
        if (step > 0) return other + 1 < P.length && P[other + 1].type === 'verbs';
        let start = other;
        while (start >= 0 && ['determiners', 'adjectives', 'nouns', 'pronouns'].includes(P[start].type)) start--;
        return start < 0 || ['mark', 'conjunctions'].includes(P[start].type);
      }
    }
    return false;
  }
  helps(at) { const after = this.near(at, 1); return after !== null && this.parts[after].type === 'verbs'; }
  nextVerb(at) {
    const P = this.parts;
    for (let i = at + 1; i < P.length; i++) {
      if (P[i].type === 'particle' || '.!?;'.includes(P[i].text) || P[i].type === 'verbs') return null;
      if (['and', 'or', 'but'].includes(P[i].low)) {
        const after = this.near(i, 1);
        if (after === null || P[after].who) return null;
        if (P[after].type === 'verbs' || i === at + 1 && hands(P[after].low)) return after;
      }
    }
    return null;
  }
  write(words) {
    let text = '', last = 0;
    this.tokens.forEach((token, number) => {
      const here = this.parts.map((part, i) => [part, words[i]]).filter(([part]) => part.token === number);
      let now = join(here.map(h => h[1]), token.text.includes("'"));
      if (here.every(([part, word]) => part.text === word)) now = token.text;
      else if (here[0][0].first && /^\p{Lu}/u.test(here[0][0].text)) now = now.slice(0, 1).toUpperCase() + now.slice(1);
      if (now) text += this.text.slice(last, token.start) + now;
      last = token.end;
    });
    text += this.text.slice(last);
    if (this.text.includes("n't")) text = text.replace(/(^|[^\p{L}\p{N}_])I am not(?![\p{L}\p{N}_])/gu, "$1I'm not").replace(/(^|[^\p{L}\p{N}_])([Aa])m not I(?![\p{L}\p{N}_])/gu, "$1$2ren't I");
    return text.replace(/(^|[^\p{L}\p{N}_])(I|me) and (you|him|her|them)(?![\p{L}\p{N}_])/gu, '$1$3 and $2');
  }
}

// ---- polarity.py
const realVerb = words => words.some(word => word.type === 'verbs');
function startsHeld(words, i) {
  if (words[i].type !== 'verbs' || !within('hold', baseVerb(words[i])) || i + 1 >= words.length) return false;
  const after = words[i + 1];
  const doer = within('subjects', after.low) || after.low === 'no' || ['determiners', 'nouns'].includes(after.type) || after.group === 'subject';
  let stop = words.findIndex((word, j) => j > i && ['mark', 'conjunctions'].includes(word.type));
  if (stop < 0) stop = words.length;
  return doer && realVerb(words.slice(i + 2, stop));
}

function clauses(text) {
  const words = label(text), found = [];
  let now = [], joiner = '';
  const close = (end = '') => {
    if (now.length) { found.push({joiner, words: now, end}); now = []; }
    else if (end && found.length) found[found.length - 1] = {...found.at(-1), end};
  };
  for (const [i, word] of words.entries()) {
    let stop = words.findIndex((other, j) => j > i && other.type === 'mark' && other.text !== ',');
    if (stop < 0) stop = words.length;
    const rest = words.slice(i + 1, stop);
    if (word.type === 'mark') {
      if (word.text !== ',') { close(word.text); joiner = ''; }
      else if (now.length === 1 && ['no', 'yes'].includes(now[0].low)) now = [];
      else if (realVerb(now) && realVerb(rest)) { close(','); joiner = ''; }
      continue;
    }
    if (word.type === 'conjunctions' || word.low === 'but') {
      const pair = word.low === 'nor' && now.some(w => w.low === 'neither'), fixed = word.low === 'but' && i && words[i - 1].low === 'nothing';
      const both = (realVerb(now) || !now.length) && realVerb(rest);
      if (!pair && !fixed && rest.length && (both || word.low === 'but' && now.length)) { close(); joiner = word.low; continue; }
    }
    now.push(word);
    if (startsHeld(words, i)) { close(); joiner = 'that'; }
  }
  close();
  return found;
}

function flips(clause) {
  const found = clause.joiner === 'nor' ? ['nor'] : [], lows = clause.words.map(word => word.low);
  lows.forEach((word, i) => {
    if (!within('flips', word) && !within('almost', word) || D.skips.some(([a, b]) => a === word && b === lows[i + 1])) return;
    if (word === 'nor' && lows.slice(0, i).includes('neither')) return;
    if (word === 'few' && i && ['a', 'the', 'quite'].includes(lows[i - 1])) return;
    found.push(word);
  });
  return found;
}

function isTag(clause) {
  const words = clause.words.filter(word => word.low !== 'not');
  return clause.end === '?' && words.length === 2 && words[0].type === 'verbs' && words[1].type === 'pronouns';
}

function signs(text) {
  const parts = clauses(text);
  return parts.map((clause, i) => {
    const after = parts.slice(i + 1), ending = [clause, ...after].map(c => c.end).find(end => end && end !== ',') || '';
    const tag = isTag(clause) && i > 0 && parts[i - 1].end === ',', tagged = after.length === 1 && isTag(after[0]) && clause.end === ',';
    return ending === '?' && !tag && !tagged ? 'open' : flips(clause).length % 2 ? 'minus' : 'plus';
  });
}

// ---- it_function.py
function labelled(it) {
  const words = label(it);
  words.forEach((word, i) => {
    let at = i + 1;
    while (at < words.length && words[at].type === 'adverbs') at++;
    if ((words[i].group === 'subject' || ['you', 'it'].includes(word.low)) && at < words.length && shaky(words[at]) && !realVerb(words)) words[at] = {...words[at], type: 'verbs', group: 'action'};
  });
  return words;
}

function write(words) { const text = words.join(' ').replace(/\s+([.,!?;:])/g, '$1'); return text.slice(0, 1).toUpperCase() + text.slice(1); }

function statement(it, letter) {
  const words = labelled(it);
  if (clauses(it).length !== 1 || words.at(-1).text === '?') fail(`${letter} works on one plain statement, such as: The king moved.`);
  const at = words.findIndex(word => word.type === 'verbs');
  if (at < 1 || ['adverbs', 'prepositions', 'conjunctions', 'mark'].includes(words[0].type)) fail(`${letter} needs a sentence that starts with its subject and has a verb.`);
  return [words, at];
}

const helpsItself = (words, at) => words[at].group === 'being' || within('modals', words[at].low) || ['have', 'has', 'had', 'do', 'does', 'did'].includes(words[at].low) && realVerb(words.slice(at + 1));

function plain(word) {
  const {low} = word, cut = takeApart(low);
  let known = bases(low).filter(([form, kinds]) => kinds.includes('verbs') && allowed(form).some(c => c[0] === 'verbs')).map(b => b[0]);
  if (!known.length && /..ie[ds]$/.test(low) && low.length > 4) known = [low.slice(0, -3) + 'y'];
  else if (!known.length && cut.suffixes.length === 1 && ['s', 'ed'].includes(cut.suffixes[0])) known = [cut.root];
  const base = baseVerb(word) || known[0] || low;
  if (base === low) return ['do', low];
  if (own(D.past, low) || low.endsWith('ed') || low === 'had' || low === 'did') return ['did', base];
  return [low.endsWith('s') ? 'does' : 'did', base];
}

const back = {};
for (const [past, verb] of Object.entries(D.past)) back[verb] ??= past;
function withHelper(helper, base) {
  if (helper === 'does') return own({have: 'has', do: 'does'}, base) || addSuffix(base, 's');
  if (helper === 'did') return own({have: 'had', do: 'did'}, base) || own(back, base) || (within('unchanged', base) ? base : addSuffix(base, 'ed'));
  return base;
}

function flip(it) {
  const [words, at] = statement(it, 'F'), turned = flips(clauses(it)[0]), texts = words.map(word => word.text);
  if (turned.length > 1) fail(`F can take out one flip, and this has ${turned.length}: ${turned.join(', ')}.`);
  if (turned.length) {
    const lows = words.map(word => word.low), spot = lows.indexOf(turned[0]);
    if (own(D.some, turned[0])) texts[spot] = D.some[turned[0]];
    else if (turned[0] === 'never') texts.splice(spot, 1);
    else if (turned[0] === 'not') {
      const before = lows.at(spot - 1), verb = words.findIndex((word, i) => i > spot && word.type === 'verbs');
      if (['do', 'does', 'did'].includes(before) && verb >= 0) { texts[verb] = withHelper(before, lows[verb]); texts.splice(spot - 1, 2); }
      else texts.splice(spot, 1);
    } else fail(`F does not know how to take "${turned[0]}" out.`);
    return write(texts);
  }
  if (helpsItself(words, at)) return write([...texts.slice(0, at + 1), 'not', ...texts.slice(at + 1)]);
  const [helper, base] = plain(words[at]);
  return write([...texts.slice(0, at), helper, 'not', base, ...texts.slice(at + 1)]);
}

function ask(it) {
  let [words, at] = statement(it, 'Q');
  const first = words[0], texts = [first.low !== 'i' && LISTS.has(first.low) ? first.low : first.text, ...words.slice(1).map(word => word.text)];
  while (words.at(-1).type === 'mark') { words = words.slice(0, -1); texts.pop(); }
  if (helpsItself(words, at)) return write([texts[at], ...texts.slice(0, at), ...texts.slice(at + 1), '?']);
  let [helper, base] = plain(words[at]);
  if (helper === 'do' && within('solo', words[at - 1].low)) helper = 'does';
  return write([helper, ...texts.slice(0, at), base, ...texts.slice(at + 1), '?']);
}

function retell(name) {
  return it => {
    const story = new Story(it);
    if (story.main === null) fail('There is nobody in it to follow.');
    return story.targets().includes(name) ? story.retell(name).trim() : it;
  };
}

function base(it) {
  return label(it.join(' ')).filter(word => word.type !== 'mark').map(word => {
    const cut = takeApart(word.low), known = bases(word.low).map(b => b[0]).filter(form => LISTS.has(form));
    return known.length || !(cut.suffixes.length === 1 && cut.suffixes[0] === 's') ? baseVerb(word) || known[0] || word.low : cut.root;
  });
}

function drop(it) { const first = new Map(); for (const word of it) if (!first.has(word.toLowerCase())) first.set(word.toLowerCase(), word); return [...first.values()]; }

const beats = word => syllables(word.toLowerCase().replace(/([aeiouy][^aeiouy]*[^aeiouytd])ed$/, '$1').replace(/([aeiouy][^aeiouy]*[^aeiouysxzcghl])es$/, '$1'));

function inWords(whole) {
  const parts = [];
  for (const group of D.groups) { const count = whole % 1000; whole = Math.floor(whole / 1000); if (count) parts.push(count + group); }
  return parts.reverse().join(' ');
}

function letterSum(it) {
  const low = [...it.join('').toLowerCase()], lost = [...new Set(low.filter(c => /\p{L}/u.test(c) && !own(D.numbers, c)))].sort();
  if (lost.length) fail(`L has no number for: ${lost.join(' ')}`);
  return low.reduce((sum, c) => sum + (own(D.numbers, c) || 0), 0);
}

// SHA-256 of a zero byte and the text, as in merkle_tree.py. It also works where the browser has no crypto.
function seal(text) {
  const primes = [], root = (n, power) => (n ** power % 1) * 2 ** 32 | 0;
  for (let n = 2; primes.length < 64; n++) if (primes.every(p => n % p)) primes.push(n);
  const K = primes.map(p => root(p, 1 / 3)), H = primes.slice(0, 8).map(p => root(p, 1 / 2));
  const data = [0, ...new TextEncoder().encode(text)], bits = data.length * 8;
  data.push(128); while (data.length % 64 !== 56) data.push(0);
  for (let i = 7; i >= 0; i--) data.push(Math.floor(bits / 256 ** i) % 256);
  const turn = (x, n) => x >>> n | x << 32 - n;
  for (let at = 0; at < data.length; at += 64) {
    const w = []; let [a, b, c, d, e, f, g, h] = H;
    for (let i = 0; i < 64; i++) {
      if (i < 16) w[i] = data[at + i * 4] << 24 | data[at + i * 4 + 1] << 16 | data[at + i * 4 + 2] << 8 | data[at + i * 4 + 3];
      else { const x = w[i - 15], y = w[i - 2]; w[i] = w[i - 16] + (turn(x, 7) ^ turn(x, 18) ^ x >>> 3) + w[i - 7] + (turn(y, 17) ^ turn(y, 19) ^ y >>> 10) | 0; }
      const one = h + (turn(e, 6) ^ turn(e, 11) ^ turn(e, 25)) + (e & f ^ ~e & g) + K[i] + w[i] | 0, two = (turn(a, 2) ^ turn(a, 13) ^ turn(a, 22)) + (a & b ^ a & c ^ b & c) | 0;
      [h, g, f, e, d, c, b, a] = [g, f, e, d + one | 0, c, b, a, one + two | 0];
    }
    [a, b, c, d, e, f, g, h].forEach((x, i) => { H[i] = H[i] + x | 0; });
  }
  return H.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('').slice(0, D.shown);
}

const asWords = it => label(it).filter(word => word.type !== 'mark').map(word => word.text);
const inKind = kind => it => labelled(it).filter(word => word.type === kind).map(word => word.text);
const RUN = {
  A: inKind('adjectives'), B: base, C: it => it.length, D: drop,
  E: number => own(D.elements, number) ? [D.elements[number]] : fail(`E takes a number from 1 to 118, and it is ${number}.`),
  F: flip,
  G: it => it.flatMap(word => own(D.leaves, takeApart(word.toLowerCase()).root) || []),
  H: it => seal(textOf(it)), I: retell('I'),
  J: it => labelled(it).filter(word => within('junctions', word.low)).map(word => word.text),
  K: it => label(it.join(' ')).filter(word => word.type !== 'mark').map(word => word.type === 'particle' ? 'verb' : word.type.replace(/s+$/, '')),
  L: letterSum, M: signs, N: inKind('nouns'),
  O: it => [...it].sort((a, b) => order(a.toLowerCase(), b.toLowerCase())),
  P: it => it.flatMap(word => { const cut = takeApart(word.toLowerCase()); return [...cut.prefixes, cut.root, ...cut.suffixes]; }),
  Q: ask, R: it => it.map(word => takeApart(word.toLowerCase()).root), S: it => it.reduce((sum, word) => sum + beats(word), 0),
  T: retell('they'), U: it => write(label(it).map(word => word.text)), V: inKind('verbs'), W: asWords,
  X: it => label(it.join(' ')).filter(word => ['nouns', 'verbs', 'adjectives', 'adverbs'].includes(word.type) && !['helping', 'being'].includes(word.group)).map(word => word.text),
  Y: retell('you'), Z: it => (inWords(it) || 'zero').split(' '),
};
const FUNCTIONS = Object.fromEntries(D.functions.map(([letter, name, takes, gives, does]) => [letter, {letter, name, takes, gives, does, run: RUN[letter]}]));

const fits = (gives, takes) => gives !== 'seal' && (takes === gives || takes === 'anything' || gives === 'sentence' && takes === 'words');
const article = kind => kind === 'words' || kind === 'anything' ? kind : 'a ' + kind;
const textOf = it => Array.isArray(it) ? it.join(', ') : String(it);

function readWiring(text) {
  const found = text.match(/[A-Za-z]/g);
  if (!found || /[^A-Za-z\s>,.\u2192-]/.test(text)) fail('Wire letters like this: F > Q');
  if (found.length > D.most) fail(`That is ${found.length} letters, and the most I can wire is ${D.most}.`);
  const wiring = found.map(letter => FUNCTIONS[letter.toUpperCase()]);
  wiring.forEach((two, i) => {
    const gives = i ? wiring[i - 1].gives : 'sentence', name = i ? wiring[i - 1].letter : 'it';
    if (!fits(gives, two.takes)) fail(`The wire ${name} > ${two.letter} does not fit: ${name} ${gives === 'seal' ? 'is the end' : 'gives ' + article(gives)}, and ${two.letter} takes ${article(two.takes)}.`);
  });
  return wiring;
}

// every step as [function, what comes out], and the message if one of them could not go on
function run(wiring, it) {
  const steps = [];
  try {
    if ([...it].length > D.longest) fail(`It is too long. The most is ${D.longest} letters.`);
    if (!asWords(it).length) fail('Type a sentence for it, such as: The king moved.');
    let kind = 'sentence';
    for (const step of wiring) {
      it = step.run(kind === 'sentence' && step.takes === 'words' ? asWords(it) : it);
      kind = step.gives;
      steps.push([step, it]);
    }
  } catch (problem) { return {steps, problem: problem.message}; }
  return {steps, problem: ''};
}

return {FUNCTIONS, fits, readWiring, run, textOf};
};
if (typeof module !== 'undefined') module.exports = ItFunction;
