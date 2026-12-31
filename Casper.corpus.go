// Casper.corpus.go programs each of Casper's agents: it writes the lessons that each one learns.
//
//	go run Casper.corpus.go                    lessons for all five, in Casper's data folder
//	go run Casper.corpus.go -agent code        lessons for one agent
//	go run Casper.corpus.go notes.txt          the same, with your own text added to chat
//	go run Casper.corpus.go -show 8            print 8 lessons of each and write nothing
//	go run Casper.corpus.go -mix OWNER/NAME    blend them into a dataset he has already downloaded
//
// The agents and what they learn:
//
//	chat     word classes, elements, junctions, definitions, points of view and DNA
//	code     short functions in Python and PowerShell, each with an example of its answer
//	math     sums about the cube, chess, DNA, elements, weight and time, worked step by step
//	write    points of view, tenses, joined sentences and definitions
//	model    one brain for every subject: all of the above
//
// Run it from the project folder. It prints the line to type in Casper for each agent, such as
//
//	/train code 60 local/casper-code
//
// That makes a new brain which knows only these lessons. With -mix, the same brain goes on
// learning instead, and keeps what it knew.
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
	rows     = 5000 // Casper's usual -MaxRows, which is part of the file name
)

// agents are the ones with a brain of their own, and the dataset name of their lessons.
var agents = []struct{ name, dataset string }{
	{"chat", "local/casper-corpus"},
	{"code", "local/casper-code"},
	{"math", "local/casper-math"},
	{"write", "local/casper-write"},
	{"model", "local/casper-model"},
}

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

type element struct{ symbol, name string }

// readElements reads elements.csv, which must list the elements in order from number 1.
func readElements(project string) ([]element, error) {
	file, err := os.Open(filepath.Join(project, "elements.csv"))
	if err != nil {
		return nil, err
	}
	defer file.Close()
	table, err := csv.NewReader(file).ReadAll()
	if err != nil {
		return nil, err
	}
	if len(table) == 0 {
		return nil, errors.New("elements.csv is empty")
	}
	at := map[string]int{}
	for i, title := range table[0] {
		at[title] = i
	}
	for _, need := range []string{"number", "symbol", "name"} {
		if _, ok := at[need]; !ok {
			return nil, fmt.Errorf("elements.csv has no %q column", need)
		}
	}
	var list []element
	for i, row := range table[1:] {
		if row[at["number"]] != fmt.Sprint(i+1) {
			return nil, fmt.Errorf("elements.csv is out of order at number %s", row[at["number"]])
		}
		list = append(list, element{row[at["symbol"]], row[at["name"]]})
	}
	return list, nil
}

func (c *Corpus) elements(project string) error {
	table, err := readElements(project)
	if err != nil {
		return err
	}
	for i, e := range table {
		low := strings.ToLower(e.name)
		c.ask(fmt.Sprintf("The symbol for %s is %s.", low, e.symbol),
			"What is the symbol for "+low+"?")
		c.ask(fmt.Sprintf("%s is %s, element number %d.", e.symbol, low, i+1),
			"Which element is "+e.symbol+"?")
		c.ask(fmt.Sprintf("%s is element number %d.", e.name, i+1),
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

func (c *Corpus) table(list [][2]string) {
	for _, fact := range list {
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

var acts = [][4]string{ // the verb, the verb after he or she, the thing, and the past
	{"walk", "walks", "dog", "walked"}, {"read", "reads", "book", "read"},
	{"carry", "carries", "bag", "carried"}, {"wash", "washes", "hands", "washed"},
	{"open", "opens", "door", "opened"}, {"love", "loves", "family", "loved"},
	{"fix", "fixes", "bike", "fixed"}, {"write", "writes", "name", "wrote"},
	{"help", "helps", "friend", "helped"}, {"guard", "guards", "king", "guarded"},
	{"clean", "cleans", "room", "cleaned"}, {"miss", "misses", "home", "missed"},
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

// ---- the code agent

// recipe is one small function in two languages. Both calls must give the same answer.
type recipe struct{ task, python, pythonCall, shell, shellCall, gives string }

var recipes = []recipe{
	{"add two numbers", "def add(a, b):\n    return a + b", "add(2, 3)",
		"function Add-Two($a, $b) {\n    $a + $b\n}", "Add-Two 2 3", "5"},
	{"subtract one number from another", "def subtract(a, b):\n    return a - b", "subtract(9, 4)",
		"function Get-Difference($a, $b) {\n    $a - $b\n}", "Get-Difference 9 4", "5"},
	{"multiply two numbers", "def multiply(a, b):\n    return a * b", "multiply(6, 7)",
		"function Get-Product($a, $b) {\n    $a * $b\n}", "Get-Product 6 7", "42"},
	{"divide one number by another", "def divide(a, b):\n    return a / b", "divide(9, 2)",
		"function Get-Quotient($a, $b) {\n    $a / $b\n}", "Get-Quotient 9 2", "4.5"},
	{"find the remainder of a division", "def remainder(a, b):\n    return a % b", "remainder(17, 5)",
		"function Get-Remainder($a, $b) {\n    $a % $b\n}", "Get-Remainder 17 5", "2"},
	{"double a number", "def double(n):\n    return n * 2", "double(21)",
		"function Get-Double($n) {\n    $n * 2\n}", "Get-Double 21", "42"},
	{"halve a number", "def half(n):\n    return n / 2", "half(5)",
		"function Get-Half($n) {\n    $n / 2\n}", "Get-Half 5", "2.5"},
	{"square a number", "def square(n):\n    return n * n", "square(12)",
		"function Get-Square($n) {\n    $n * $n\n}", "Get-Square 12", "144"},
	{"find the larger of two numbers", "def larger(a, b):\n    return max(a, b)", "larger(3, 8)",
		"function Get-Larger($a, $b) {\n    [Math]::Max($a, $b)\n}", "Get-Larger 3 8", "8"},
	{"find the smaller of two numbers", "def smaller(a, b):\n    return min(a, b)", "smaller(3, 8)",
		"function Get-Smaller($a, $b) {\n    [Math]::Min($a, $b)\n}", "Get-Smaller 3 8", "3"},
	{"find the distance of a number from zero", "def distance(n):\n    return abs(n)", "distance(-7)",
		"function Get-Distance($n) {\n    [Math]::Abs($n)\n}", "Get-Distance -7", "7"},
	{"check if a number is even", "def is_even(n):\n    return n % 2 == 0", "is_even(10)",
		"function Test-Even($n) {\n    $n % 2 -eq 0\n}", "Test-Even 10", "True"},
	{"check if a number is odd", "def is_odd(n):\n    return n % 2 == 1", "is_odd(10)",
		"function Test-Odd($n) {\n    $n % 2 -eq 1\n}", "Test-Odd 10", "False"},
	{"check if a year is a leap year",
		"def is_leap(y):\n    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)", "is_leap(2028)",
		"function Test-Leap($y) {\n    [DateTime]::IsLeapYear($y)\n}", "Test-Leap 2028", "True"},
	{"multiply all the numbers from 1 to n",
		"def factorial(n):\n    total = 1\n    for i in range(1, n + 1):\n        total *= i\n    return total",
		"factorial(5)",
		"function Get-Factorial($n) {\n    $total = 1\n    foreach ($i in 1..$n) { $total *= $i }\n    $total\n}",
		"Get-Factorial 5", "120"},
	{"count down from a number",
		"def count_down(n):\n    return \" \".join(str(i) for i in range(n, 0, -1))", "count_down(4)",
		"function Get-CountDown($n) {\n    $n..1 -join ' '\n}", "Get-CountDown 4", "4 3 2 1"},
	{"add up a list of numbers", "def total(numbers):\n    return sum(numbers)", "total([2, 4, 6])",
		"function Get-Total($numbers) {\n    ($numbers | Measure-Object -Sum).Sum\n}",
		"Get-Total 2, 4, 6", "12"},
	{"find the average of a list", "def average(numbers):\n    return sum(numbers) / len(numbers)",
		"average([1, 2])",
		"function Get-Average($numbers) {\n    ($numbers | Measure-Object -Average).Average\n}",
		"Get-Average 1, 2", "1.5"},
	{"find the largest number in a list", "def largest(numbers):\n    return max(numbers)",
		"largest([3, 9, 4])",
		"function Get-Largest($numbers) {\n    ($numbers | Measure-Object -Maximum).Maximum\n}",
		"Get-Largest 3, 9, 4", "9"},
	{"find the smallest number in a list", "def smallest(numbers):\n    return min(numbers)",
		"smallest([3, 9, 4])",
		"function Get-Smallest($numbers) {\n    ($numbers | Measure-Object -Minimum).Minimum\n}",
		"Get-Smallest 3, 9, 4", "3"},
	{"count the items in a list", "def count(items):\n    return len(items)", "count([7, 7, 7])",
		"function Get-Count($items) {\n    $items.Count\n}", "Get-Count 7, 7, 7", "3"},
	{"say hello to someone", "def hello(name):\n    return \"Hello, \" + name + \"!\"", "hello(\"Casper\")",
		"function Get-Hello($name) {\n    \"Hello, $name!\"\n}", "Get-Hello Casper", "Hello, Casper!"},
	{"join two words with a space", "def join(a, b):\n    return a + \" \" + b", "join(\"chess\", \"king\")",
		"function Join-Words($a, $b) {\n    \"$a $b\"\n}", "Join-Words chess king", "chess king"},
	{"count the letters in a word", "def letters(word):\n    return len(word)", "letters(\"queen\")",
		"function Get-Letters($word) {\n    $word.Length\n}", "Get-Letters queen", "5"},
	{"count the words in a text", "def words(text):\n    return len(text.split())", "words(\"the king is safe\")",
		"function Get-Words($text) {\n    (-split $text).Count\n}", "Get-Words 'the king is safe'", "4"},
	{"count the vowels in a word",
		"def vowels(word):\n    return sum(c in \"aeiou\" for c in word.lower())", "vowels(\"titanium\")",
		"function Get-Vowels($word) {\n    ($word -replace '[^aeiou]').Length\n}",
		"Get-Vowels titanium", "4"},
	{"turn a word around", "def turn(word):\n    return word[::-1]", "turn(\"rook\")",
		"function Get-Turned($word) {\n    -join $word[-1..-$word.Length]\n}", "Get-Turned rook", "koor"},
	{"check if a word reads the same both ways",
		"def is_mirror(word):\n    return word == word[::-1]", "is_mirror(\"level\")",
		"function Test-Mirror($word) {\n    $word -eq -join $word[-1..-$word.Length]\n}",
		"Test-Mirror level", "True"},
	{"make a text upper case", "def loud(text):\n    return text.upper()", "loud(\"check\")",
		"function Get-Loud($text) {\n    $text.ToUpper()\n}", "Get-Loud check", "CHECK"},
	{"make a text lower case", "def quiet(text):\n    return text.lower()", "quiet(\"MATE\")",
		"function Get-Quiet($text) {\n    $text.ToLower()\n}", "Get-Quiet MATE", "mate"},
	{"find the first letter of a word", "def first(word):\n    return word[0]", "first(\"bishop\")",
		"function Get-First($word) {\n    $word[0]\n}", "Get-First bishop", "b"},
	{"find the last letter of a word", "def last(word):\n    return word[-1]", "last(\"bishop\")",
		"function Get-Last($word) {\n    $word[-1]\n}", "Get-Last bishop", "p"},
	{"repeat a word", "def repeat(word, times):\n    return word * times", "repeat(\"ha\", 3)",
		"function Get-Repeat($word, $times) {\n    $word * $times\n}", "Get-Repeat ha 3", "hahaha"},
	{"check if a text holds a word", "def holds(text, word):\n    return word in text",
		"holds(\"my red kite\", \"red\")",
		"function Test-Holds($text, $word) {\n    $text.Contains($word)\n}",
		"Test-Holds 'my red kite' red", "True"},
	{"find the area of a rectangle", "def area(width, height):\n    return width * height", "area(4, 5)",
		"function Get-Area($width, $height) {\n    $width * $height\n}", "Get-Area 4 5", "20"},
	{"find the distance around a rectangle",
		"def around(width, height):\n    return 2 * (width + height)", "around(4, 5)",
		"function Get-Around($width, $height) {\n    2 * ($width + $height)\n}", "Get-Around 4 5", "18"},
	{"turn Celsius into Fahrenheit", "def fahrenheit(c):\n    return c * 9 / 5 + 32", "fahrenheit(1)",
		"function Get-Fahrenheit($c) {\n    $c * 9 / 5 + 32\n}", "Get-Fahrenheit 1", "33.8"},
	{"turn Fahrenheit into Celsius", "def celsius(f):\n    return (f - 32) * 5 / 9", "celsius(45.5)",
		"function Get-Celsius($f) {\n    ($f - 32) * 5 / 9\n}", "Get-Celsius 45.5", "7.5"},
	{"turn kilograms into grams", "def grams(kg):\n    return kg * 1000", "grams(3)",
		"function Get-Grams($kg) {\n    $kg * 1000\n}", "Get-Grams 3", "3000"},
	{"find the other side of a DNA ladder",
		"def other_side(dna):\n    pairs = {\"A\": \"T\", \"T\": \"A\", \"G\": \"C\", \"C\": \"G\"}\n    return \"\".join(pairs[x] for x in dna)",
		"other_side(\"CAT\")",
		"function Get-OtherSide($dna) {\n    $pairs = @{ A = 'T'; T = 'A'; G = 'C'; C = 'G' }\n    -join ($dna.ToCharArray() | ForEach-Object { $pairs[\"$_\"] })\n}",
		"Get-OtherSide CAT", "GTA"},
	{"count the bonds in a DNA ladder",
		"def bonds(dna):\n    return sum(2 if x in \"AT\" else 3 for x in dna)", "bonds(\"CAT\")",
		"function Get-Bonds($dna) {\n    2 * $dna.Length + ($dna -replace '[AT]').Length\n}",
		"Get-Bonds CAT", "7"},
	{"find the charge of a sentence", "def charge(hands, held):\n    return hands - held", "charge(3, 2)",
		"function Get-Charge($hands, $held) {\n    $hands - $held\n}", "Get-Charge 3 2", "1"},
	{"check if a knight can make a move",
		"def knight(across, up):\n    return sorted([abs(across), abs(up)]) == [1, 2]", "knight(-2, 1)",
		"function Test-Knight($across, $up) {\n    [Math]::Abs($across * $up) -eq 2\n}",
		"Test-Knight -2 1", "True"},
	{"find the color of a chess square",
		"def color(file, rank):\n    return \"dark\" if (file + rank) % 2 == 0 else \"light\"", "color(1, 1)",
		"function Get-SquareColor($file, $rank) {\n    if (($file + $rank) % 2) { 'light' } else { 'dark' }\n}",
		"Get-SquareColor 1 1", "dark"},
}

var codeFacts = [][2]string{
	{"What is a function?|What does a function do?",
		"A function is a named piece of code. You give it values, and it gives back an answer."},
	{"What is a variable?|What does a variable do?", "A variable is a name that holds a value."},
	{"What is a loop?|What does a loop do?", "A loop repeats the same code, once for each item."},
	{"What is a list?|What is an array?", "A list holds many values in order. Count them from 0."},
	{"What is a parameter?", "A parameter is a value that you give to a function."},
	{"What does return do?", "It ends the function and gives back the answer."},
	{"What does if do in code?", "The code under if runs only when the test is true."},
	{"What does else do in code?", "The code under else runs when the test is false."},
	{"What is a comment in code?", "A comment is a note for people. The computer skips it."},
	{"What is a bug?", "A bug is a mistake in the code that makes it do the wrong thing."},
	{"How do I start a comment?", "Start it with #. That works in Python and in PowerShell."},
	{"How do I test my code?", "Run it with a value whose answer you already know, and compare."},
}

func (c *Corpus) code() {
	c.table(codeFacts)
	for _, r := range recipes {
		for _, way := range [][3]string{
			{"Python", r.python, r.pythonCall}, {"PowerShell", r.shell, r.shellCall},
		} {
			c.ask(way[1]+"\n\n"+way[2]+" gives "+r.gives,
				"Write a "+way[0]+" function to "+r.task+".",
				"How do I "+r.task+" in "+way[0]+"?",
				"Show me "+way[0]+" code to "+r.task+".")
			c.ask("It is a "+way[0]+" function to "+r.task+".", "What does this do?\n"+way[1])
		}
	}
}

// ---- the math agent

// some writes a number of things: 1 rook, 2 rooks.
func some(count int, thing string) string {
	if count == 1 {
		return "1 " + thing
	}
	return fmt.Sprintf("%d %ss", count, thing)
}

// solve stores a problem with its steps, and always ends with the answer.
func (c *Corpus) solve(question, steps string, answer int) {
	c.ask(fmt.Sprintf("%s. The answer is %d.", steps, answer), question)
}

func (c *Corpus) math(project string) error {
	for n := 1; n <= 6; n++ {
		c.solve(fmt.Sprintf("How many small squares are on %s of the cube?", some(n, "face")),
			fmt.Sprintf("Each face has 9 squares, so %d x 9 = %d", n, n*9), n*9)
	}
	for n := 1; n <= 18; n++ {
		c.solve(fmt.Sprintf("How many squares are in %s of three?", some(n, "row")),
			fmt.Sprintf("%d x 3 = %d", n, n*3), n*3)
	}
	for at := 1; at <= 9; at++ {
		for gc := 1; gc <= 9; gc++ {
			c.solve(fmt.Sprintf("A DNA ladder has %s and %s. How many bonds?",
				some(at, "A-T rung"), some(gc, "G-C rung")),
				fmt.Sprintf("%d x 2 = %d and %d x 3 = %d, so %d + %d = %d",
					at, at*2, gc, gc*3, at*2, gc*3, at*2+gc*3), at*2+gc*3)
		}
	}
	for hands := 1; hands <= 3; hands++ {
		for held := 0; held <= hands; held++ {
			c.solve(fmt.Sprintf("A verb has %s and holds %s. What is the charge?",
				some(hands, "hand"), some(held, "word")),
				fmt.Sprintf("%d - %d = %d", hands, held, hands-held), hands-held)
		}
	}
	for _, piece := range []struct {
		name  string
		value int
	}{{"queen", 9}, {"rook", 5}, {"bishop", 3}, {"knight", 3}} {
		for count := 1; count <= 3; count++ {
			for pawns := 1; pawns <= 8; pawns++ {
				worth := count * piece.value
				c.solve(fmt.Sprintf("How many points are %s and %s worth?",
					some(count, piece.name), some(pawns, "pawn")),
					fmt.Sprintf("%d x %d = %d, and %d + %d = %d",
						count, piece.value, worth, worth, pawns, worth+pawns), worth+pawns)
			}
		}
	}
	for _, unit := range []struct {
		small, big string
		times      int
	}{
		{"gram", "kilogram", 1000}, {"gram", "hectogram", 100}, {"gram", "dekagram", 10},
		{"decigram", "gram", 10}, {"centigram", "gram", 100}, {"milligram", "gram", 1000},
		{"second", "minute", 60}, {"minute", "hour", 60}, {"hour", "day", 24}, {"day", "week", 7},
	} {
		for n := 1; n <= 12; n++ {
			c.solve(fmt.Sprintf("How many %ss are in %s?", unit.small, some(n, unit.big)),
				fmt.Sprintf("%d x %d = %d", n, unit.times, n*unit.times), n*unit.times)
		}
	}
	table, err := readElements(project)
	if err != nil {
		return err
	}
	for i, e := range table {
		c.ask(fmt.Sprintf("%s is element number %d, so it has %s.", e.name, i+1, some(i+1, "proton")),
			"How many protons does "+strings.ToLower(e.name)+" have?")
		if i >= 10 {
			less := table[i-10]
			c.solve(fmt.Sprintf("How many more protons does %s have than %s?",
				strings.ToLower(e.name), strings.ToLower(less.name)),
				fmt.Sprintf("%d - %d = 10", i+1, i-9), 10)
		}
	}
	return nil
}

// ---- the writing agent

// joined are two halves that belong together: what happened first, and what came of it.
var joined = [][2]string{
	{"it rained", "we stayed home"}, {"the dog barked", "the cat ran away"},
	{"the king was in check", "the rook moved"}, {"she was tired", "she went to bed"},
	{"the shop was closed", "he came back later"}, {"they practiced every day", "they won the game"},
	{"the sun came out", "the snow melted"}, {"I forgot my key", "I waited outside"},
	{"the road was icy", "the bus was late"}, {"the soup was hot", "he let it cool"},
	{"the light went out", "she found a candle"}, {"we were hungry", "we made lunch"},
}

// against are two halves where the second one is a surprise.
var against = [][2]string{
	{"it was cold", "she went for a swim"}, {"he was scared", "he told the truth"},
	{"the queen was lost", "they won the game"}, {"the book was long", "I finished it"},
	{"the hill was steep", "we reached the top"}, {"they were late", "nobody was angry"},
	{"the kite was old", "it flew well"}, {"the test was hard", "she passed it"},
}

// meanings are a word, the kind of thing it is, and what sets it apart.
var meanings = [][3]string{
	{"cat", "small animal", "purrs"}, {"dog", "animal", "barks"}, {"bird", "animal", "has feathers"},
	{"fish", "animal", "breathes in water"}, {"tree", "tall plant", "has a trunk"},
	{"river", "long stream", "runs to the sea"}, {"king", "chess piece", "must never be taken"},
	{"knight", "chess piece", "jumps over others"}, {"rook", "chess piece", "moves in straight lines"},
	{"bishop", "chess piece", "moves along diagonals"}, {"teacher", "person", "helps others learn"},
	{"baker", "person", "makes bread"}, {"clock", "machine", "shows the time"},
	{"furnace", "machine", "melts metal"}, {"key", "small tool", "opens a lock"},
	{"hammer", "tool", "drives nails"}, {"boat", "vehicle", "floats on water"},
	{"bus", "vehicle", "carries many people"}, {"kitchen", "room", "is used for cooking"},
	{"library", "building", "lends books"}, {"verb", "word", "shows an action or a state"},
	{"noun", "word", "names a person, place, thing or idea"},
	{"purse", "small bag", "holds coins"}, {"map", "picture", "shows where places are"},
}

func (c *Corpus) writing() {
	c.views()
	for act := range acts {
		for person := range people {
			said, who := tell(person, act), people[person]
			c.ask(capital(who.subject)+" "+acts[act][3]+" "+who.own+" "+acts[act][2]+".",
				fmt.Sprintf("Say %q in the past.", said))
			c.ask(capital(who.subject)+" will "+acts[act][0]+" "+who.own+" "+acts[act][2]+".",
				fmt.Sprintf("Say %q in the future.", said))
		}
	}
	join := func(word, first, second, whole string) {
		c.ask(capital(whole)+".", fmt.Sprintf("Join these with %q: %s. %s.",
			word, capital(first), capital(second)))
	}
	for _, half := range joined {
		cause, result := half[0], half[1]
		join("because", result, cause, result+" because "+cause)
		join("so", cause, result, cause+", so "+result)
		join("after", result, cause, result+" after "+cause)
		c.ask("The cause is: "+cause+".",
			fmt.Sprintf("What is the cause in %q?", capital(result)+" because "+cause+"."))
		c.ask("The result is: "+result+".",
			fmt.Sprintf("What is the result in %q?", capital(cause)+", so "+result+"."))
	}
	for _, half := range against {
		join("but", half[0], half[1], half[0]+", but "+half[1])
		join("although", half[1], half[0], half[1]+" although "+half[0])
	}
	for _, m := range meanings {
		pronoun := "that"
		if m[1] == "person" {
			pronoun = "who"
		}
		c.ask(capital(an(m[0]))+" is "+an(m[1])+" "+pronoun+" "+m[2]+".",
			"Define "+an(m[0])+".", "Write a definition of "+an(m[0])+".")
		c.ask(capital(an(m[0]))+" is "+an(m[1])+".", "What kind of thing is "+an(m[0])+"?")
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
		body := string(text)
		if strings.EqualFold(filepath.Ext(name), ".md") {
			body = plain(body)
		}
		c.convert(body)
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
			fmt.Printf("  %-8s%s\n", who, strings.ReplaceAll(turn[1:], "\n", "\n          "))
		}
		fmt.Println()
	}
}

// lessons builds everything that one agent learns.
func lessons(agent, project string) (*Corpus, error) {
	c := &Corpus{seen: map[string]bool{}}
	every := agent == "model"
	if every || agent == "chat" {
		if err := c.words(project); err != nil {
			return nil, err
		}
		if err := c.elements(project); err != nil {
			return nil, err
		}
		c.joiners()
		c.table(facts)
		c.views()
	}
	if every || agent == "code" {
		c.code()
	}
	if every || agent == "math" {
		if err := c.math(project); err != nil {
			return nil, err
		}
	}
	if every || agent == "write" {
		c.writing()
	}
	return c, nil
}

func run() error {
	home, err := os.UserHomeDir()
	if err != nil {
		home = "."
	}
	folder := flag.String("casper", filepath.Join(home, ".casper"), "Casper's own folder")
	project := flag.String("project", ".", "the folder of this project")
	only := flag.String("agent", "all", "chat, code, math, write, model or all")
	blend := flag.String("mix", "", "blend into a dataset he has already downloaded")
	show := flag.Int("show", 0, "print this many lessons of each agent and write nothing")
	flag.Parse()
	for _, name := range flag.Args() {
		if strings.HasPrefix(name, "-") {
			return fmt.Errorf("put %s before the names of your files", name)
		}
	}

	// Your own text goes to the agent you name, or else to chat. The model agent learns it too.
	reader := *only
	if reader == "all" {
		reader = "chat"
		if *blend != "" {
			*only = "chat" // a dataset belongs to one agent
		}
	}
	found := false
	for _, agent := range agents {
		if *only != "all" && *only != agent.name {
			continue
		}
		found = true
		c, err := lessons(agent.name, *project)
		if err != nil {
			return fmt.Errorf("%w (run this from the project folder, or use -project)", err)
		}
		if agent.name == reader || agent.name == "model" {
			if err := c.files(flag.Args()); err != nil {
				return err
			}
		}
		fmt.Printf("  %-7s%5d lessons\n", agent.name, len(c.chats))
		if *show > 0 {
			fmt.Println()
			c.show(*show)
			continue
		}
		dataset, note, minutes := agent.dataset, "", 60
		if *blend != "" {
			kept, err := c.mix(dataFile(*folder, *blend))
			if err != nil {
				return err
			}
			dataset, minutes = *blend, 30
			note = fmt.Sprintf(", mixed with %d older chats. The original is kept as .old", kept)
		} else if err := save(dataFile(*folder, dataset), strings.Join(c.chats, chatMark)); err != nil {
			return err
		}
		fmt.Printf("         saved in %s%s\n", dataFile(*folder, dataset), note)
		fmt.Printf("         in Casper, type:  /train %s %d %s\n", agent.name, minutes, dataset)
	}
	if !found {
		return fmt.Errorf("no agent called %q. Pick chat, code, math, write, model or all", *only)
	}
	return nil
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "  "+err.Error())
		os.Exit(1)
	}
}
