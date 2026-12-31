// Casper.corpus.go turns this project, and your own text, into chats that Casper can train on.
//
//	go run Casper.corpus.go                    write the corpus into Casper's data folder
//	go run Casper.corpus.go notes.txt          the same, with your own text added
//	go run Casper.corpus.go -show 8            print 8 chats and write nothing
//	go run Casper.corpus.go -mix OWNER/NAME    blend it into a dataset he has already downloaded
//
// Run it from the project folder. Then, in Casper:
//
//	/train chat 60 local/casper-corpus         a new brain that knows only this corpus
//	/train chat 30                             after -mix with his chat dataset: the same brain
//	                                           goes on learning, and keeps its small talk
//
// Your own text can be plain paragraphs, "Q:" and "A:" lines, or lines such as
// "cat = a small animal that purrs". Everything stays on this computer.
//
// The form: each turn starts with U (you) or B (the bot). Character 1 goes between turns and
// character 2 between chats. Casper looks in his data folder before he downloads anything, so a
// file with the right name there is all he needs.
package main

import (
	"encoding/csv"
	"errors"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"unicode"
	"unicode/utf8"
)

const (
	turnMark = "\x01"
	chatMark = "\x02"
	corpus   = "local/casper-corpus"
	rows     = 5000 // Casper's usual -MaxRows, which is part of the file name
	fewest   = 40   // Casper refuses a dataset with fewer chats than this
)

// Corpus keeps chats in order, without repeats.
type Corpus struct {
	chats []string
	seen  map[string]bool
}

// add stores one chat, given as turns that start with U or B.
func (c *Corpus) add(turns ...string) {
	for i, turn := range turns {
		turns[i] = turn[:1] + strings.TrimSpace(clean(turn[1:]))
	}
	chat := strings.Join(turns, turnMark)
	if !c.seen[chat] {
		c.seen[chat] = true
		c.chats = append(c.chats, chat)
	}
}

// ask stores the same answer under every way of asking for it.
func (c *Corpus) ask(answer string, questions ...string) {
	for _, question := range questions {
		c.add("U"+question, "B"+answer)
	}
}

// clean drops control characters, which would break the file's form.
func clean(text string) string {
	return strings.Map(func(r rune) rune {
		if unicode.IsControl(r) && r != '\n' && r != '\t' {
			return -1
		}
		return r
	}, text)
}

func capital(text string) string {
	first, size := utf8.DecodeRuneInString(text)
	return string(unicode.ToUpper(first)) + text[size:]
}

func an(word string) string {
	if strings.ContainsRune("aeiou", rune(word[0])) {
		return "an " + word
	}
	return "a " + word
}

// ---- what the project knows

// classes are the word types, each with its folder in english/ and what it does.
var classes = []struct{ folder, name, does string }{
	{"nouns", "noun", "names a person, place, thing or idea"},
	{"pronouns", "pronoun", "stands in for a noun"},
	{"determiners", "determiner", "comes before a noun to say which one or how many"},
	{"adjectives", "adjective", "describes a noun"},
	{"verbs", "verb", "shows an action or a state"},
	{"adverbs", "adverb", "says how, when, how often or how much"},
	{"prepositions", "preposition", "links a noun to the rest of the sentence"},
	{"conjunctions", "conjunction", "joins words or sentences"},
	{"interjections", "interjection", "is a short cry, greeting or reply"},
}

func (c *Corpus) words(project string) error {
	kinds := map[string][]string{}
	for _, class := range classes {
		c.ask(capital(an(class.name))+" "+class.does+".",
			"What is "+an(class.name)+"?", "What does "+an(class.name)+" do?")
		files, err := filepath.Glob(filepath.Join(project, "english", class.folder, "*.txt"))
		if err != nil {
			return err
		}
		if len(files) == 0 {
			return fmt.Errorf("no word lists in %s", filepath.Join(project, "english", class.folder))
		}
		for _, file := range files {
			text, err := os.ReadFile(file)
			if err != nil {
				return err
			}
			for _, word := range strings.Fields(string(text)) {
				if had := kinds[word]; len(had) == 0 || had[len(had)-1] != class.name {
					kinds[word] = append(had, class.name)
				}
			}
		}
	}
	list := make([]string, 0, len(kinds))
	for word := range kinds {
		list = append(list, word)
	}
	sort.Strings(list)
	for _, word := range list {
		names := make([]string, len(kinds[word]))
		for i, name := range kinds[word] {
			names[i] = an(name)
		}
		c.ask(fmt.Sprintf("%q can be %s.", word, strings.Join(names, " or ")),
			fmt.Sprintf("What kind of word is %q?", word), "What class is the word "+word+"?")
	}
	return nil
}

func (c *Corpus) elements(project string) error {
	file, err := os.Open(filepath.Join(project, "elements.csv"))
	if err != nil {
		return err
	}
	defer file.Close()
	table, err := csv.NewReader(file).ReadAll()
	if err != nil {
		return err
	}
	at := map[string]int{}
	for i, title := range table[0] {
		at[title] = i
	}
	for _, need := range []string{"number", "symbol", "name"} {
		if _, ok := at[need]; !ok {
			return fmt.Errorf("elements.csv has no %q column", need)
		}
	}
	for _, row := range table[1:] {
		number, symbol, name := row[at["number"]], row[at["symbol"]], row[at["name"]]
		low := strings.ToLower(name)
		c.ask(fmt.Sprintf("The symbol for %s is %s.", low, symbol),
			"What is the symbol for "+low+"?")
		c.ask(fmt.Sprintf("%s is %s, element number %s.", symbol, low, number),
			"Which element is "+symbol+"?")
		c.ask(fmt.Sprintf("%s is element number %s.", name, number),
			"What number is "+low+"?")
	}
	return nil
}

// junctions are the joining words, with what each one instructs.
var junctions = []struct{ name, words, instruct string }{
	{"JOIN", "and", "take both sides"},
	{"JOIN", "nor", "take neither side"},
	{"CHOOSE", "or", "pick a side"},
	{"TURN", "but yet although though whereas",
		"take both sides, though this side goes against the other"},
	{"REASON", "because since as", "this side is the cause of the other"},
	{"RESULT", "so", "this side is the result of the other"},
	{"CONDITION", "if provided", "when this side is true, so is the other"},
	{"CONDITION", "unless", "when this side is not true, the other is"},
	{"TIME", "when while", "both sides happen together"},
	{"TIME", "after once", "this side happens first"},
	{"TIME", "before", "this side happens second"},
	{"TIME", "until", "the other side stops when this side starts"},
	{"HOLD", "that whether", "this whole side fills a hand of the verb before it"},
}

func (c *Corpus) joiners() {
	for _, rule := range junctions {
		for _, word := range strings.Fields(rule.words) {
			c.ask(fmt.Sprintf("%q is a %s junction: %s.", word, rule.name, rule.instruct),
				fmt.Sprintf("What does %q instruct?", word), "What does the word "+word+" do?",
				fmt.Sprintf("Which junction is %q?", word))
		}
	}
}

// facts are single answers: the questions, split by |, and then the answer.
var facts = [][2]string{
	{"What is a string?|Define a string.", "A string is characters in a row. The order counts."},
	{"What is a character?", "A character is one letter, digit, mark or space."},
	{"What is a word?|Define a word.", "A word is letters in a row that carry a meaning."},
	{"What is a phrase?|Define a phrase.", "A phrase is words in a row with no verb to hold them."},
	{"What is a clause?|Define a clause.", "A clause is a verb with words in its hands."},
	{"What is a sentence?|Define a sentence.",
		"A sentence is one or more complete clauses with an end mark. Its charge is 0."},
	{"What is a text?", "A text is sentences in a row."},
	{"How do I define something?|What is a definition?",
		"Say what kind of thing it is, and then what sets it apart. A cat is an animal that purrs."},
	{"What is a circular definition?",
		"It is a definition that leads back to its own word, so it explains nothing."},
	{"What is an ionic bond between words?|What is an ionic word bond?",
		"One word gives and the other takes, like a verb and its noun: chases and cat."},
	{"What is a covalent bond between words?|What is a covalent word bond?",
		"Two words share the same thing, like small and mouse."},
	{"What is the charge of a sentence?|How do I know a sentence is complete?",
		"Count the verb's hands and take away the words it holds. At 0 the sentence is complete."},
	{"What is a junction?", "A junction is a joining word. It has two sides and one instruction."},
	{"What if a junction has an empty side?", "An empty side adds 1 to the charge. A word is missing."},
	{"What is first person?|What is 1st person?", "First person is the one who speaks: I or we."},
	{"What is second person?|What is 2nd person?", "Second person is the one spoken to: you."},
	{"What is third person?|What is 3rd person?",
		"Third person is anyone else: he, she, it, they or a name."},
	{"What is point of view?", "Point of view is who tells it: first, second or third person."},
	{"What is a rung of DNA?|What are the rungs of DNA?",
		"A rung is a pair of letters. A always meets T, and G always meets C."},
	{"What does A pair with in DNA?", "A pairs with T, held by 2 bonds."},
	{"What does T pair with in DNA?", "T pairs with A, held by 2 bonds."},
	{"What does G pair with in DNA?", "G pairs with C, held by 3 bonds."},
	{"What does C pair with in DNA?", "C pairs with G, held by 3 bonds."},
	{"What does maternal mean?", "Maternal means from the mother."},
	{"What does paternal mean?", "Paternal means from the father."},
	{"What is XX?", "XX is two X chromosomes, one from each parent. It is usually a daughter."},
	{"What is XY?", "XY is an X from the mother and a Y from the father. It is usually a son."},
	{"What does a mother give, X or Y?", "A mother with XX always gives an X."},
	{"What does a father give, X or Y?", "A father with XY gives an X or a Y, half the time each."},
}

func (c *Corpus) facts() {
	for _, fact := range facts {
		c.ask(fact[1], strings.Split(fact[0], "|")...)
	}
}

// people and acts make the point of view lessons: the same act told by someone else.
var people = []struct{ subject, own, how string }{
	{"I", "my", "in first person"},
	{"you", "your", "in second person"},
	{"he", "his", "in third person, as he"},
	{"she", "her", "in third person, as she"},
	{"they", "their", "in third person, as they"},
}

var acts = [][3]string{ // the verb, the verb after he or she, and the thing
	{"walk", "walks", "dog"}, {"read", "reads", "book"}, {"carry", "carries", "bag"},
	{"wash", "washes", "hands"}, {"open", "opens", "door"}, {"love", "loves", "family"},
	{"fix", "fixes", "bike"}, {"write", "writes", "name"}, {"help", "helps", "friend"},
	{"guard", "guards", "king"}, {"clean", "cleans", "room"}, {"miss", "misses", "home"},
}

// tell writes one act as one person: She walks her dog.
func tell(person, act int) string {
	who, verb := people[person], acts[act][0]
	if who.subject == "he" || who.subject == "she" {
		verb = acts[act][1]
	}
	return capital(who.subject) + " " + verb + " " + who.own + " " + acts[act][2] + "."
}

func (c *Corpus) views() {
	for act := range acts {
		for from := range people {
			for to := range people {
				if from != to {
					c.ask(tell(to, act), fmt.Sprintf("Say %q %s.", tell(from, act), people[to].how))
				}
			}
		}
	}
}

// ---- your own text

var (
	meaning  = regexp.MustCompile(`^([A-Za-z][A-Za-z' -]{0,59}?)\s*=\s*(\S.*)$`)
	opening  = regexp.MustCompile(`(?s)^(.{10,200}?[.!?]["']?)\s+(\S.{20,})$`)
	link     = regexp.MustCompile(`!?\[([^\]]*)\]\([^)]*\)`)
	turnLine = regexp.MustCompile(`(?i)^(q|question|you|user|a|answer|bot|casper)\s*:\s*(.*)$`)
)

// plain takes the marks of Markdown off, and leaves out its code, tables, headings and pictures.
func plain(text string) string {
	var kept []string
	code := false
	for _, line := range strings.Split(text, "\n") {
		trimmed := strings.TrimSpace(line)
		if strings.HasPrefix(trimmed, "```") {
			code = !code
			trimmed = ""
		} else if code || strings.HasPrefix(trimmed, "|") || strings.HasPrefix(trimmed, "#") {
			trimmed = ""
		}
		trimmed = link.ReplaceAllString(trimmed, "$1")
		kept = append(kept, strings.NewReplacer("**", "", "`", "").Replace(trimmed))
	}
	return strings.Join(kept, "\n")
}

// convert turns a text into chats, one for each paragraph, question or meaning.
func (c *Corpus) convert(text string) {
	text = strings.ReplaceAll(strings.TrimPrefix(text, "\ufeff"), "\r\n", "\n")
	var turns, prose []string
	finish := func() {
		if len(turns) > 1 {
			c.add(turns...)
		}
		whole := strings.Join(prose, " ")
		if found := opening.FindStringSubmatch(whole); found != nil {
			c.add("U"+found[1], "B"+found[2])
		} else if utf8.RuneCountInString(whole) > 20 {
			c.add("B" + whole)
		}
		turns, prose = nil, nil
	}
	for _, line := range append(strings.Split(text, "\n"), "") {
		line = strings.Join(strings.Fields(clean(line)), " ")
		if line == "" {
			finish()
		} else if found := turnLine.FindStringSubmatch(line); found != nil && found[2] != "" {
			who := "B"
			if strings.ContainsAny(strings.ToLower(found[1])[:1], "quy") {
				who = "U"
			}
			if who == "U" && len(turns) > 0 && turns[len(turns)-1][0] == 'B' && len(prose) == 0 &&
				strings.EqualFold(found[1][:1], "q") {
				finish() // a new Q starts a new chat
			}
			turns = append(turns, who+found[2])
		} else if len(turns) > 0 {
			turns[len(turns)-1] += " " + line
		} else if found := meaning.FindStringSubmatch(line); found != nil {
			c.ask(capital(found[1])+" means: "+found[2], "What does "+found[1]+" mean?",
				"Define "+found[1]+".")
		} else {
			prose = append(prose, line)
		}
	}
}

func (c *Corpus) files(names []string) error {
	for _, name := range names {
		text, err := os.ReadFile(name)
		if err != nil {
			return err
		}
		if !utf8.Valid(text) || strings.ContainsRune(string(text), 0) {
			return fmt.Errorf("%s is not plain text in UTF-8", name)
		}
		before, body := len(c.chats), string(text)
		if strings.EqualFold(filepath.Ext(name), ".md") {
			body = plain(body)
		}
		c.convert(body)
		fmt.Printf("  %-28s %5d chats\n", filepath.Base(name), len(c.chats)-before)
	}
	return nil
}

// ---- saving

// dataFile is where Casper looks for a dataset before he downloads it.
func dataFile(folder, dataset string) string {
	name := regexp.MustCompile(`[^\w.-]`).ReplaceAllString(dataset, "_")
	return filepath.Join(folder, "data", fmt.Sprintf("%s.%d.txt", name, rows))
}

// save writes to a spare file first, so a stop halfway can't leave half a corpus.
func save(file, text string) error {
	if err := os.MkdirAll(filepath.Dir(file), 0o755); err != nil {
		return err
	}
	if err := os.WriteFile(file+".new", []byte(text), 0o644); err != nil {
		return err
	}
	return os.Rename(file+".new", file)
}

// mix puts the corpus after the chats that are already in a file, and keeps the first original.
func (c *Corpus) mix(file string) (int, error) {
	old, err := os.ReadFile(file)
	if errors.Is(err, os.ErrNotExist) {
		return 0, fmt.Errorf("Casper has not downloaded that dataset yet: %s is not there", file)
	}
	if err != nil {
		return 0, err
	}
	if _, err := os.Stat(file + ".old"); errors.Is(err, os.ErrNotExist) {
		if err := save(file+".old", string(old)); err != nil {
			return 0, err
		}
	}
	var kept []string
	for _, chat := range strings.Split(string(old), chatMark) {
		if chat != "" && !c.seen[chat] {
			kept = append(kept, chat)
		}
	}
	return len(kept), save(file, strings.Join(append(kept, c.chats...), chatMark))
}

func (c *Corpus) show(count int) {
	if count > len(c.chats) {
		count = len(c.chats)
	}
	for i := 0; i < count; i++ {
		chat := c.chats[i*len(c.chats)/count]
		for _, turn := range strings.Split(chat, turnMark) {
			who := "Casper"
			if turn[0] == 'U' {
				who = "You"
			}
			fmt.Printf("  %-8s%s\n", who, turn[1:])
		}
		fmt.Println()
	}
}

func run() error {
	home, err := os.UserHomeDir()
	if err != nil {
		home = "."
	}
	folder := flag.String("casper", filepath.Join(home, ".casper"), "Casper's own folder")
	project := flag.String("project", ".", "the folder of this project")
	blend := flag.String("mix", "", "blend into a dataset he has already downloaded")
	show := flag.Int("show", 0, "print this many chats and write nothing")
	flag.Parse()

	c := &Corpus{seen: map[string]bool{}}
	count := func(name string, build func() error) error {
		before := len(c.chats)
		if err := build(); err != nil {
			return fmt.Errorf("%w (run this from the project folder, or use -project)", err)
		}
		fmt.Printf("  %-28s %5d chats\n", name, len(c.chats)-before)
		return nil
	}
	steps := []struct {
		name  string
		build func() error
	}{
		{"word classes", func() error { return c.words(*project) }},
		{"elements", func() error { return c.elements(*project) }},
		{"junctions", func() error { c.joiners(); return nil }},
		{"facts", func() error { c.facts(); return nil }},
		{"points of view", func() error { c.views(); return nil }},
	}
	for _, step := range steps {
		if err := count(step.name, step.build); err != nil {
			return err
		}
	}
	if err := c.files(flag.Args()); err != nil {
		return err
	}
	fmt.Printf("  %-28s %5d chats\n\n", "in all", len(c.chats))
	if *show > 0 {
		c.show(*show)
		return nil
	}
	if len(c.chats) < fewest {
		return fmt.Errorf("only %d chats. Casper needs at least %d", len(c.chats), fewest)
	}
	if *blend != "" {
		file := dataFile(*folder, *blend)
		kept, err := c.mix(file)
		if err != nil {
			return err
		}
		fmt.Printf("  Mixed with %d older chats: %s\n  The original is kept next to it, as .old\n",
			kept, file)
		fmt.Printf("\n  In Casper, type:  /train chat 30 %s\n", *blend)
		return nil
	}
	file := dataFile(*folder, corpus)
	if err := save(file, strings.Join(c.chats, chatMark)); err != nil {
		return err
	}
	fmt.Printf("  Saved: %s\n\n  In Casper, type:  /train chat 60 %s\n", file, corpus)
	return nil
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "  "+err.Error())
		os.Exit(1)
	}
}
