from __future__ import unicode_literals
import sys
import codecs
import argparse

# -*- coding: utf-8 -*-

"""Interpreter for the Aheui (아희) programming language.

This module implements a Python interpreter for the Aheui programming language,
an esoteric programming language based on Befunge and written with the Korean
alphabet (힌글 or hangul).

The language has a fairly simple specification which can be found at:
    https://aheui.github.io/

Examples:
    An example execution of the interpreter is:

        > python aheui.py hello_world.aheui

    To enter debug mode you can use the flag '-d' or '--debug':

        > python aheui.py hello_world.aheui -d

    You can also interpret arbitrary aheui code via the eval method:

        > import aheui
        > aheui.eval('밤밣따빠밣밟따맣희')
"""


# -*- coding: utf-8 -*-
"""
    korean.hangul
    ~~~~~~~~~~~~~
    Processing a string written by  All code of here is based on
    `py
    <https://raw.github.com/sublee/hangulize/master/hangulize/py>`_ by
    `Hye-Shik Chang <http://openlook.org/>`_ at 2003.
    and
    'py
    <https://github.com/sublee/korean/blob/master/korean/py>'_ by
    'Heungsub Lee'_ 2013
    :copyright: (c) 2016 Marco Cognetta 2012-2013 by Heungsub Lee and 2003 by Hye-Shik Chang
"""

"""
The only changes are removing the six.moves dependency and xrange -> range
"""

__all__ = ['char_offset', 'is_hangul', 'is_vowel', 'is_consonant',
           'is_initial', 'is_final', 'get_initial', 'get_vowel', 'get_final',
           'split_char', 'join_char']

def S(*sequences):
    def to_tuple(sequence):
        if not sequence:
            return (sequence,)
        return tuple(sequence)
    return sum(map(to_tuple, sequences), ())
VOWELS = S('ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ')
CONSONANTS = S('ㄱㄲㄳㄴㄵㄶㄷㄸㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅃㅄㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ')
INITIALS = S('ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ')
FINALS = S('', 'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
LETTER_ELEMENTS = (INITIALS, VOWELS, FINALS)
HANGUL_RANGE = range(ord('가'), ord('힣') + 1)
FIRST_HANGUL = HANGUL_RANGE[0]
del S

def char_offset(char):
    """Returns Hangul character offset from "가"."""
    if isinstance(char, int):
        offset = char
    else:
        assert len(char) == 1
        assert is_hangul(char)
        offset = ord(char) - FIRST_HANGUL
    assert offset < len(HANGUL_RANGE)
    return offset

def is_hangul(char):
    """Checks if the given character is written in """
    if(char == ''):
        return False
    return ord(char) in HANGUL_RANGE

def is_vowel(char):
    """Checks if the given character is a vowel of """
    return char in VOWELS

def is_consonant(char):
    """Checks if the given character is a consonant of """
    return char in CONSONANTS

def is_initial(char):
    """Checks if the given character is an initial consonant of """
    return char in INITIALS

def is_final(char):
    """Checks if the given character is a final consonant of  The final
    consonants contain what a joined multiple consonant and empty character.
    """
    return char in FINALS

def get_initial(char):
    """Returns an initial consonant from the given character."""
    if is_initial(char):
        return char
    return INITIALS[int(char_offset(char) / (len(VOWELS) * len(FINALS)))]

def get_vowel(char):
    """Returns a vowel from the given character."""
    if is_vowel(char):
        return char
    return VOWELS[int(char_offset(char) / len(FINALS)) % len(VOWELS)]

def get_final(char):
    """Returns a final consonant from the given character."""
    if is_final(char):
        return char
    return FINALS[char_offset(char) % len(FINALS)]

def split_char(char):
    """Splits the given character to a tuple where the first item is the
    initial consonant and the second the vowel and the third the final.
    """
    code = char_offset(char)
    return (get_initial(code), get_vowel(code), get_final(code))

def join_char(splitted):
    """Joins a tuple in the form ``(initial, vowel, final)`` to a Hangul
    character.
    """
    assert len(splitted) == len(LETTER_ELEMENTS)
    if not (splitted[0] and splitted[1]):
        return splitted[0] or splitted[1]
    indexes = [tuple.index(*args) for args in zip(LETTER_ELEMENTS, splitted)]
    offset = (indexes[0] * len(VOWELS) + indexes[1]) * len(FINALS) + indexes[2]
    return chr(FIRST_HANGUL + offset)

values = {'':0, 'ㄱ':2, 'ㄲ':4, 'ㄳ':4, 'ㄴ':2, 'ㄵ':5, 'ㄶ':5, 'ㄷ':3, 'ㄸ':6,
          'ㄹ':5, 'ㄺ':7, 'ㄻ':9, 'ㄼ':9, 'ㄽ':7, 'ㄾ':9, 'ㄿ':9, 'ㅀ':8, 'ㅁ':4,
          'ㅂ':4, 'ㅃ':8, 'ㅄ':6, 'ㅅ':2, 'ㅆ':4, 'ㅈ':3, 'ㅉ':6, 'ㅊ':4, 'ㅋ':3,
          'ㅌ':4, 'ㅍ':4}

class Stack(object):
    """Stack class for the interpreter.

    Contains the code that implements our stack. In the interpreter we only
    need to be able to push, pop, peek, and check the size of the stack. We
    also include a __str__ method for the debugging mode.
    """

    def __init__(self):
        self._list = []

    def push(self, data):
        self._list.append(data)

    def pop(self):
        if len(self._list) > 0:
            return self._list.pop()

    def peek(self):
        return self._list[-1]

    def __len__(self):
        return len(self._list)

    def __str__(self):
        return str(self._list)

class Queue(Stack):
    """Queue class for the interpreter.

    Swap is defined for the ㅍ command.
    """

    def __init__(self):
        Stack.__init__(self)

    def push(self, data):
        self._list.insert(0, data)

    def swap(self):
        """This takes the two topmost values in the queue and reverses them then
        places them back on top.

        This will only be called when there are at least 2 element in the queue.
        """

        self._list[-1], self._list[-2] = self._list[-2], self._list[-1]

class Interpreter(object):
    """Main Interpreter class

    Contains the code to set up and execute the interpretation of aheui code.

    Attributes:
        storage: A map mapping 받침 consonants to their respective storage
                 data structures
        storage_pos: Unicode char corresponding to the current storage being
                     used
        pos: a 2 element list representing the current position of the cursor
             in the code
        momentum: a 2 element tuple represeting the current momentum of the cursor
        grid: a list populated by the lines of code in the source file
        go: a boolean that allows us to know when the program should terminate
            in case of an error or when hitting a ㅎ initial consonant
        debug: a boolean to toggle debugging mode on or off
    """

    def __init__(self, source='', debug=False, eval_code=''):
        self.storage = {}
        self.storage_pos = ''
        self.pos = [0, 0]
        self.momentum = (1, 0)    #(y,x)
        self.grid = []
        self.go = True
        self.debug = debug

        self.storage[''] = Stack()    # '' is not included in FINALS
        for c in FINALS:    #list of final consonants
            if c == 'ㅇ':
                self.storage[c] = Queue()
            elif c == 'ㅎ':
                self.storage[c] = Queue()    #protocol is still not well defined
            else:
                self.storage[c] = Stack()

        if eval_code != '':
            self.grid = [line for line in eval_code.split('\n')]

        elif source != '':
            with codecs.open(sys.argv[1], 'r', encoding='utf-8') as f:
                code = f.read().split('\n')
            for line in code:
                self.grid.append(line)

    def set_momentum(self, v):
        """Given the current vowel and momentum, determines the momentum for the
           cursor"""

        if v == 'ㅏ':
            self.momentum = (0, 1)
        elif v == 'ㅑ':
            self.momentum = (0, 2)
        elif v == 'ㅓ':
            self.momentum = (0, -1)
        elif v == 'ㅕ':
            self.momentum = (0, -2)
        elif v == 'ㅗ':
            self.momentum = (-1, 0)
        elif v == 'ㅛ':
            self.momentum = (-2, 0)
        elif v == 'ㅜ':
            self.momentum = (1, 0)
        elif v == 'ㅠ':
            self.momentum = (2, 0)
        elif v == 'ㅣ':
            self.momentum = (self.momentum[0], -self.momentum[1])
        elif v == 'ㅡ':
            self.momentum = (-self.momentum[0], self.momentum[1])
        elif v == 'ㅢ':
            self.momentum = (-self.momentum[0], -self.momentum[1])

    def reverse_momentum(self, v):
        """Given the current vowel, determines the momentum for the cursor in
           the case that it is reflected (due to bad stack pop, etc)"""

        if v == 'ㅏ':
            self.momentum = (0, -1)
        elif v == 'ㅑ':
            self.momentum = (0, -2)
        elif v == 'ㅓ':
            self.momentum = (0, 1)
        elif v == 'ㅕ':
            self.momentum = (0, 2)
        elif v == 'ㅗ':
            self.momentum = (1, 0)
        elif v == 'ㅛ':
            self.momentum = (2, 0)
        elif v == 'ㅜ':
            self.momentum = (-1, 0)
        elif v == 'ㅠ':
            self.momentum = (-2, 0)
        elif v == 'ㅣ':
            self.momentum = (self.momentum[0], self.momentum[1])
        elif v == 'ㅡ':
            self.momentum = (self.momentum[0], self.momentum[1])
        elif v == 'ㅢ':
            self.momentum = (self.momentum[0], self.momentum[1])

    def step(self):
        """Performs one step of the interpretation, getting the character,
           executing the associated instruction(s), updating the position,
           stack position, and momentum"""

        char = self.grid[self.pos[0]][self.pos[1]]

        if is_hangul(char):

            c, v, f = split_char(char)

            if c == 'ㅇ':
                self.set_momentum(v)

            elif c == 'ㅎ':
                self.go = False

            elif c == 'ㄷ':
                if len(self.storage[self.storage_pos]) >= 2:
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    self.storage[self.storage_pos].push(x+y)
                    self.set_momentum(v)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㄸ':
                if len(self.storage[self.storage_pos]) >= 2:
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    self.storage[self.storage_pos].push(x*y)
                    self.set_momentum(v)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㄴ':
                if len(self.storage[self.storage_pos]) >= 2:
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    self.storage[self.storage_pos].push(y//x)
                    self.set_momentum(v)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅌ':
                if len(self.storage[self.storage_pos]) >= 2:
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    self.storage[self.storage_pos].push(y-x)
                    self.set_momentum(v)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㄹ':
                if len(self.storage[self.storage_pos]) >= 2:
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    self.storage[self.storage_pos].push(y%x)
                    self.set_momentum(v)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅁ':
                if len(self.storage[self.storage_pos]) >= 1:
                    temp = self.storage[self.storage_pos].pop()
                    self.set_momentum(v)
                    if f == 'ㅇ':
                        if temp != None:
                            print(temp, end='')
                            if self.debug:
                                print()
                    elif f == 'ㅎ':
                        if temp != None:
                            print(chr(temp), end='')
                            if self.debug:
                                print()
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅂ':
                self.set_momentum(v)
                if f == 'ㅇ':
                    self.storage[self.storage_pos].push(int(input()))
                elif f == 'ㅎ':
                    self.storage[self.storage_pos].push(ord(input()))
                else:
                    self.storage[self.storage_pos].push(values[f])

            elif c == 'ㅃ':
                self.set_momentum(v)
                if len(self.storage[self.storage_pos]) >= 1:
                    self.storage[self.storage_pos].push(self.storage[self.storage_pos].peek())
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅍ':
                if len(self.storage[self.storage_pos]) >= 2:
                    self.set_momentum(v)
                    if self.storage_pos == 'ㅎ': #queue
                        self.storage[self.storage_pos].swap()
                    else:
                        x = self.storage[self.storage_pos].pop()
                        y = self.storage[self.storage_pos].pop()
                        self.storage[self.storage_pos].push(x)
                        self.storage[self.storage_pos].push(y)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅅ':
                self.storage_pos = f
                self.set_momentum(v)

            elif c == 'ㅆ':
                if len(self.storage[self.storage_pos]) >= 1:
                    self.set_momentum(v)
                    self.storage[f].push(self.storage[self.storage_pos].pop())
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅈ':
                if len(self.storage[self.storage_pos]) >= 2:
                    self.set_momentum(v)
                    x = self.storage[self.storage_pos].pop()
                    y = self.storage[self.storage_pos].pop()
                    if y >= x:
                        self.storage[self.storage_pos].push(1)
                    else:
                        self.storage[self.storage_pos].push(0)
                else:
                    self.reverse_momentum(v)

            elif c == 'ㅊ':
                if len(self.storage[self.storage_pos]) >= 1:
                    if self.storage[self.storage_pos].pop() != 0:
                        self.set_momentum(v)
                    else:
                        self.reverse_momentum(v)
                else:
                    self.reverse_momentum(v)

        #if character is not 한글 it skips to here

        if self.debug:
            print("pos: ", self.pos)
            print("momentum: ", self.momentum)
            print("char: ", self.grid[self.pos[0]][self.pos[1]])
            if self.storage_pos == '':
                print("storage_pos: \'\'")
            else:
                print("storage_pos: ", self.storage_pos)
            print("storage: ", self.storage[self.storage_pos])
            print()

        if self.momentum[0] != 0:
            counter = 0
            new_row = self.pos[0]
            while True:
                if self.momentum[0] > 0:
                    new_row = (new_row+1) % len(self.grid)
                else:
                    new_row = (new_row-1) % len(self.grid)

                if self.pos[1] <= len(self.grid[new_row])-1:
                    counter += 1
                    if counter == abs(self.momentum[0]):
                        break
            self.pos[0] = new_row

        else:
            self.pos[1] = (self.pos[1]+self.momentum[1]) % len(self.grid[self.pos[0]])

    def interpret(self, max_steps=None):
        """Begins the interpretation of the aheui program"""
        cur_step = 0
        if max_steps:
            while self.go and cur_step < max_steps:
                self.step()
                if self.debug:
                    print(f"cur_step: {cur_step}")
                    print()
                cur_step += 1
        else:
            while self.go:
                self.step()
                if self.debug:
                    print(f"cur_step: {cur_step}")
                    print()
                cur_step += 1

def eval(code, debug=False, max_steps=None):
    """Interprets Aheui code passed as a string parameter"""

    Interpreter(debug=debug, eval_code=code).interpret(max_steps=max_steps)

import io
import contextlib


def check(test_input, user_output):
    """
    test_input: 채점 입력 문자열 (예: "1 2\n")
    user_output: 사용자가 제출한 아희 코드
    return: (ok: bool, msg: str)
    """

    try:
        # 입력 준비
        tokens = test_input.strip().split()
        if len(tokens) != 2:
            return (False, "Invalid judge input")

        A, B = map(int, tokens)
        expected = str(A + B)

        # ahui 인터프리터의 input()을 가로채기 위해 stdin 설정
        import sys
        old_stdin = sys.stdin
        sys.stdin = io.StringIO(test_input)

        # 출력 캡처
        output_buffer = io.StringIO()

        with contextlib.redirect_stdout(output_buffer):
            eval(user_output, debug=False, max_steps=100000)

        # stdin 복구
        sys.stdin = old_stdin

        actual = output_buffer.getvalue().strip()

        if actual == expected:
            return (True, "Correct")
        else:
            return (False, f"Wrong Answer")

    except NotImplementedError as e:
        try:
            sys.stdin = old_stdin
        except:
            pass
        return (False, f"Runtime Error: {type(e).__name__}: {e}")
#print(check('6\n7','방방다망함'))