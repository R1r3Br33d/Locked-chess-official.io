# English word types

One folder for each word type and one file for each group within it. Every file lists one word per line, in alphabetical order.

The small groups (articles, pronouns, forms of "be") are close to complete. Nouns, verbs, adjectives and adverbs are starter lists. `sentence_sorter.py`, `word_class.py` and `word_engine.py` read these files, so a word added here is recognised straight away.

## Tree

```text
english/
├── adjectives/
│   ├── age.txt
│   ├── color.txt
│   ├── feeling.txt
│   ├── material.txt
│   ├── quality.txt
│   ├── shape.txt
│   └── size.txt
├── adverbs/
│   ├── degree.txt
│   ├── frequency.txt
│   ├── manner.txt
│   ├── place.txt
│   ├── question.txt
│   └── time.txt
├── conjunctions/
│   ├── cause.txt
│   ├── condition.txt
│   ├── contrast.txt
│   ├── joining.txt
│   └── time.txt
├── determiners/
│   ├── articles.txt
│   ├── demonstratives.txt
│   ├── numbers.txt
│   ├── possessives.txt
│   └── quantifiers.txt
├── interjections/
│   ├── feeling.txt
│   ├── greeting.txt
│   └── response.txt
├── nouns/
│   ├── ideas.txt
│   ├── people.txt
│   ├── places.txt
│   ├── quests.txt
│   ├── things.txt
│   └── times.txt
├── prepositions/
│   ├── direction.txt
│   ├── place.txt
│   ├── relation.txt
│   └── time.txt
├── pronouns/
│   ├── demonstrative.txt
│   ├── indefinite.txt
│   ├── object.txt
│   ├── possessive.txt
│   ├── question.txt
│   ├── reflexive.txt
│   └── subject.txt
└── verbs/
    ├── action.txt
    ├── being.txt
    ├── helping.txt
    ├── movement.txt
    ├── sensing.txt
    ├── speaking.txt
    └── thinking.txt
```

## Word types

| Folder | What the words do |
| --- | --- |
| [adjectives](adjectives) | Describe a noun |
| [adverbs](adverbs) | Describe a verb, an adjective or another adverb |
| [conjunctions](conjunctions) | Join words or statements |
| [determiners](determiners) | Come before a noun and point it out or count it |
| [interjections](interjections) | Stand alone to show a feeling or reply |
| [nouns](nouns) | Name a person, place, thing, idea, quest or time |
| [prepositions](prepositions) | Show how a noun relates to other words |
| [pronouns](pronouns) | Take the place of a noun |
| [verbs](verbs) | Show an action or a state |

## Which question each group answers

| Question | Groups |
| --- | --- |
| Who | `nouns/people`, `pronouns/subject`, `pronouns/object`, `pronouns/reflexive` |
| What | `nouns/things`, `nouns/ideas`, `adjectives`, `determiners` |
| When | `nouns/times`, `adverbs/time`, `adverbs/frequency`, `prepositions/time`, `conjunctions/time`, `conjunctions/condition` |
| Where | `nouns/places`, `adverbs/place`, `prepositions/place`, `prepositions/direction` |
| Why | `nouns/quests`, `conjunctions/cause` |
| How | `verbs`, `adverbs/manner`, `adverbs/degree` |

## Words with more than one type

A word can appear in several files, because its type depends on the sentence:

| Word | Used as | Example |
| --- | --- | --- |
| her | determiner | her coin |
| her | pronoun | I saw her |
| second | determiner | the second move |
| second | noun | wait a second |
| since | preposition | since Monday |
| since | conjunction | since you asked |
| that | determiner | that coin |
| that | pronoun | I know that |
| that | conjunction | I know that she won |
