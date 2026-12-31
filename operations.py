"""Operations: work out + * % / - one step at a time.

Every sum is shown on four levels. The operation is the symbol, its procedure is
the list of steps, each action is one step done with the numbers, and the task
is the finished answer.

    python operations.py "118 / 10"   work out one sum (keep the quotes)
    python operations.py "micro(pi)"  take one millionth of pi
    python operations.py              solve five tasks, one for each operation
    python operations.py --seed 7     repeat a particular set of tasks

A task that is right first time pays 1 tungsten, the metal for How. It goes in the same purse
as Cube Quest.

Numbers run from 0 up to 12 digits, with up to 18 more after a decimal point. You can
write pi for a number. milli, micro, nano, pico, femto and atto each take one small part
of a number: a thousandth, a millionth, and so on down to a quintillionth.
"""
import argparse
import csv
import random
import re
from pathlib import Path

from cube_quest import ASKS, PURSE_FILE, Purse

DIGITS, SMALLEST = 12, 18    # the most digits a number has before and after its point
DECIMALS = 4                 # how many decimals a division works out
NUMBER = r'([0-9]{1,%d}(?:\.[0-9]{1,%d})?|\.[0-9]{1,%d})' % (DIGITS, SMALLEST, SMALLEST)
PI = '3.141592653589793238'  # pi never ends, so this stops at SMALLEST decimals
METRIC = {'milli': 3, 'micro': 6, 'nano': 9, 'pico': 12, 'femto': 15, 'atto': 18}   # decimals
GROUPS = ('', ' thousand', ' million', ' billion', ' trillion', ' quadrillion', ' quintillion',
          ' sextillion', ' septillion', ' octillion')
PLACES = ('ones', 'tens', 'hundreds', 'thousands', 'ten thousands', 'hundred thousands',
          'millions', 'ten millions', 'hundred millions', 'billions', 'ten billions',
          'hundred billions', 'trillions')
TINY_PLACES = (
    'tenths', 'hundredths', 'thousandths', 'ten-thousandths', 'hundred-thousandths',
    'millionths', 'ten-millionths', 'hundred-millionths', 'billionths', 'ten-billionths',
    'hundred-billionths', 'trillionths', 'ten-trillionths', 'hundred-trillionths',
    'quadrillionths', 'ten-quadrillionths', 'hundred-quadrillionths', 'quintillionths')

# symbol: (name, what it does, procedure)
OPERATIONS = {
    '+': ('add', 'puts amounts together',
          ('Line the numbers up by place.', 'Add each column, starting from the right.',
           'Carry any ten to the next column.')),
    '*': ('multiply', 'counts equal groups',
          ('Split the second number by place.', 'Multiply the first number by each part.',
           'Add the parts together.')),
    '%': ('remainder', 'finds what is left after equal sharing',
          ('Take the digits one at a time, from the left.',
           'See how many times the second number fits.',
           'Stop after the last digit. What is left is the answer.')),
    '/': ('divide', 'shares into equal parts',
          ('Take the digits one at a time, from the left.',
           'See how many times the second number fits.',
           'Join what is left to the next digit.', 'After the last digit, go on with zeros.')),
    '-': ('subtract', 'takes one amount from another',
          ('Line the numbers up by place.', 'Subtract each column, starting from the right.',
           'Borrow a ten if the top digit is too small.'))}

# The first step when a number has decimals. Columns only need lining up.
POINTS = {'*': 'Leave out the decimal points, and put them back at the end.',
          '%': 'Move both points right until the numbers are whole, and back at the end.',
          '/': 'Move both points right by the same number of places, until the numbers are whole.'}

TASKS = {'+': 'One box holds {a} {x} atoms and another holds {b}. How many is that altogether?',
         '*': 'There are {a} boxes with {b} {x} atoms in each. How many atoms is that?',
         '%': '{a} {x} atoms are packed {b} to a box. How many do not fill a box?',
         '/': '{a} {x} atoms are shared equally among {b} boxes. How many go in each?',
         '-': 'A box holds {a} {x} atoms and {b} are taken out. How many stay in?'}


def split(number):
    """A number as a whole number and how many digits follow its point: '1.50' is (15, 1)."""
    whole, _, part = str(number).partition('.')
    part = part.rstrip('0')
    return int((whole or '0') + part), len(part)


def write(whole, point=0):
    """The opposite of split, as text."""
    digits = str(abs(whole)).zfill(point + 1)
    end = len(digits) - point
    part = digits[end:].rstrip('0')
    return '{}{}{}'.format('-' if whole < 0 else '', digits[:end], '.' + part if part else '')


def in_words(whole):
    """1800000 is '1 million 800 thousand'."""
    parts = []
    for group in GROUPS:
        whole, count = divmod(whole, 1000)
        if count:
            parts.append(str(count) + group)
    return ' '.join(reversed(parts))


def places(count):
    return '1 place' if count == 1 else '{} places'.format(count)


def columns(a, b, point):
    """The digits of two numbers in pairs, starting from the right."""
    size = max(len(str(a)), len(str(b)))
    return zip(TINY_PLACES[:point][::-1] + PLACES,
               *(map(int, reversed(str(n).zfill(size))) for n in (a, b)))


def add(a, b, point=0):
    """Like subtract, takes whole numbers whose last digits belong after the point."""
    actions, digits, carry = [], [], 0
    for place, x, y in columns(a, b, point):
        total = x + y + carry
        step = '{}: {} + {}{} = {}'.format(place, x, y, ' + 1 carried' if carry else '', total)
        carry = total // 10
        digits.append(total % 10)
        actions.append(step + (', write {} and carry 1'.format(total % 10) if carry else ''))
    if carry:
        digits.append(1)
        actions.append('write the last 1 in front')
    return actions, int(''.join(map(str, reversed(digits))))


def subtract(a, b, point=0):
    if a < b:
        actions, result = subtract(b, a, point)
        small, large = write(a, point), write(b, point)
        return ['{} is the smaller number, so work out {} - {} and make it negative'.format(
            small, large, small)] + actions, -result
    actions, digits, borrowed = [], [], 0
    for place, x, y in columns(a, b, point):
        top, note = x - borrowed, ' (1 was borrowed)' if borrowed else ''
        borrowed = int(top < y)
        if borrowed:
            top, note = top + 10, note + ' (borrow 10)'
        digits.append(top - y)
        actions.append('{}: {} - {} = {}{}'.format(place, top, y, top - y, note))
    return actions, int(''.join(map(str, reversed(digits))))


def multiply(a, b):
    parts = [int(d) * 10 ** n for n, d in enumerate(reversed(str(b))) if d != '0'][::-1]
    actions = ['{} * {} = {}'.format(a, part, a * part) for part in parts]
    if not parts:
        return ['{} groups of 0 make 0'.format(a)], 0
    if len(parts) > 1:
        actions.append(' + '.join(str(a * part) for part in parts)
                       + ' = {}'.format(sum(a * part for part in parts)))
    return actions, sum(a * part for part in parts)


def share(a, b):
    """Divide digit by digit. Returns (actions, whole part, what is left)."""
    if b == 1:
        return ['1 fits {} times into {}, left 0'.format(a, a)], a, 0
    actions, whole, left = [], 0, 0
    for digit in str(a):
        left = left * 10 + int(digit)
        fits = left // b
        if whole or fits:
            actions.append('{} fits {} times into {}, left {}'.format(
                b, fits, left, left - fits * b))
        whole, left = whole * 10 + fits, left % b
    if not actions:
        actions.append('{} fits 0 times into {}, left {}'.format(b, a, a))
    return actions, whole, left


def divide(a, b):
    """Returns (actions, the answer as text, whether it is exact)."""
    actions, whole, left = share(a, b)
    decimals = ''
    # Go past the usual length if every digit so far is 0.
    while left and (len(decimals) < DECIMALS or not (whole or int(decimals))):
        left *= 10
        decimals += str(left // b)
        actions.append('decimal {}: {} fits {} times into {}, left {}'.format(
            len(decimals), b, left // b, left, left % b))
        left %= b
    return actions, '{}{}'.format(whole, '.' + decimals if decimals else ''), not left


def solve(a, symbol, b):
    """Takes numbers, or text such as '.5'. Returns (actions, answer as text, a way to check it)."""
    (x, x_point), (y, y_point) = split(a), split(b)
    a, b, point = write(x, x_point), write(y, y_point), max(x_point, y_point)
    if symbol == '*':
        actions, result = multiply(x, y)
        point = x_point + y_point
        if point:
            actions = ['without the points: {} * {}'.format(x, y)] + actions + [
                'put the point back, {} from the right: {}'.format(
                    places(point), write(result, point))]
        result = write(result, point)
        return actions, result, '{} / {} = {}'.format(result, b, a) if y else (
            'anything times 0 is 0')
    x, y = x * 10 ** (point - x_point), y * 10 ** (point - y_point)     # now in the same units
    if symbol in '+-':
        actions, result = (add if symbol == '+' else subtract)(x, y, point)
        result = write(result, point)
        return actions, result, '{} {} {} = {}'.format(result, '-' if symbol == '+' else '+', b, a)
    if y == 0:
        raise ValueError('Nothing can be divided by 0, because no number of zeros makes {}.'.format(
            a) if x else '0 / 0 has no single answer.')
    actions, whole, left = share(x, y)
    check = '{} * {} + {} = {}'.format(whole, b, write(left, point), a)
    result, exact = write(left, point), True
    if symbol == '/':
        actions, result, exact = divide(x, y)
    if point:
        actions.insert(0, 'move both points {} right: {} {} {}'.format(
            places(point), x, symbol, y))
        if symbol == '%':
            actions.append('move the point back: {} becomes {}'.format(left, result))
    return actions, result if exact else result + '... (it goes on)', check


def show(a, symbol, b):
    title, meaning, procedure = OPERATIONS[symbol]
    actions, answer, check = solve(a, symbol, b)
    a, b = write(*split(a)), write(*split(b))
    if symbol in POINTS and '.' in a + b:
        procedure = (POINTS[symbol],) + procedure
    print('\nOPERATION  {}  {}: {}'.format(symbol, title, meaning))
    print('\nPROCEDURE')
    for number, step in enumerate(procedure, 1):
        print('  {}. {}'.format(number, step))
    print('\nACTION')
    for action in actions:
        print('  ' + action)
    print('\nTASK  {} {} {} = {}'.format(a, symbol, b, answer))
    if answer.isdigit() and int(answer) >= 1000000:
        print('  In words: ' + in_words(int(answer)))
    print('  Check: ' + check)


def make_task(symbol, rng, elements):
    """Returns (question, first number, second number, answer)."""
    b = rng.randint(3, 12)
    if symbol == '*':
        a = rng.randint(3, 40)
    elif symbol == '/':
        a = b * rng.randint(3, 40)
    elif symbol == '%':
        a = b * rng.randint(3, 40) + rng.randint(1, b - 1)
    else:
        a, b = sorted(rng.sample(range(12, 400), 2), reverse=True)
    question = TASKS[symbol].format(a=a, b=b, x=rng.choice(elements))
    return question, a, b, solve(a, symbol, b)[1]


def read(prompt):
    answer = input(prompt).strip().lower()
    if answer == 'q':
        raise EOFError
    return answer


def play(rng, purse=None):
    with open(Path(__file__).with_name('elements.csv'), encoding='utf-8', newline='') as f:
        elements = [row['name'].lower() for row in csv.DictReader(f)]
    print('Five tasks, one for each operation. Type q to quit.')
    symbols = rng.sample(sorted(OPERATIONS), len(OPERATIONS))
    done = right = 0
    try:
        for symbol in symbols:
            question, a, b, answer = make_task(symbol, rng, elements)
            print('\nTASK {}: {}'.format(done + 1, question))
            first = True
            while True:
                choice = read('  Which operation (+ * % / -)? ')
                if choice == symbol:
                    break
                if choice in OPERATIONS:
                    first = False
                    print('  Not that one: {} {}.'.format(choice, OPERATIONS[choice][1]))
            reply = read('  {} {} {} = '.format(a, symbol, b))
            if reply == answer:
                print('  Right.')
                if first and purse:
                    purse.gain(ASKS['How'])
                    print('  You collect 1 {}.'.format(ASKS['How']))
            else:
                first = False
                print('  Not quite. Here is how it works:')
                show(a, symbol, b)
            done, right = done + 1, right + first
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    print('\nRight first time: {} of {}'.format(right, done))


def main():
    parser = argparse.ArgumentParser(description='Work out + * %% / - one step at a time.')
    parser.add_argument('sum', nargs='*', help='a sum in quotes, such as "118 / 10" or "micro(pi)"')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular set of tasks')
    args = parser.parse_args()
    if not args.sum:
        play(random.Random(args.seed), Purse(args.purse))
        return
    text = ' '.join(args.sum).strip().lower()
    part = re.fullmatch(r'({})\s*\(\s*(\S+)\s*\)'.format('|'.join(METRIC)), text)
    if part:
        text = '{} * .{:0>{}}'.format(part[2], 1, METRIC[part[1]])
        print('{} takes one {}: {}'.format(
            part[1], TINY_PLACES[METRIC[part[1]] - 1][:-1], text))
    if re.search(r'\bpi\b', text):
        print('pi never ends, so this uses its first {} decimals.'.format(SMALLEST))
        text = re.sub(r'\bpi\b', PI, text)
    found = re.fullmatch(NUMBER + r'\s*([-+*/%])\s*' + NUMBER, text)
    if not found:
        parser.error('write two numbers with + * % / or - between them, in quotes, '
                     'such as "6 * 7" or "1.5 / .25", or a small part, such as "micro(pi)"')
    try:
        show(found[1], found[2], found[3])
    except ValueError as error:
        parser.exit(1, '{}\n'.format(error))


if __name__ == '__main__':
    main()
