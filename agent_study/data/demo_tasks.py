"""Ten SYNTHETIC tasks in MBPP format. Used only by the offline demo and tests,
never for the real study."""
from __future__ import annotations

_T = [
    ("Write a function to sum all numbers in a list.", "def list_sum(xs):\n    return sum(xs)",
     ["assert list_sum([1,2,3])==6", "assert list_sum([])==0", "assert list_sum([-1,1])==0"]),
    ("Write a function to check whether a string is a palindrome.",
     "def is_pal(s):\n    return s == s[::-1]",
     ["assert is_pal('aba')==True", "assert is_pal('ab')==False", "assert is_pal('')==True"]),
    ("Write a function to compute the factorial of a number.",
     "def fact(n):\n    r = 1\n    for i in range(2, n + 1):\n        r *= i\n    return r",
     ["assert fact(5)==120", "assert fact(0)==1", "assert fact(1)==1"]),
    ("Write a function to find the maximum of three numbers.",
     "def max3(a, b, c):\n    return max(a, b, c)",
     ["assert max3(1,2,3)==3", "assert max3(5,1,2)==5", "assert max3(-1,-2,-3)==-1"]),
    ("Write a function to count the vowels in a string.",
     "def count_vowels(s):\n    return sum(ch in 'aeiouAEIOU' for ch in s)",
     ["assert count_vowels('hello')==2", "assert count_vowels('xyz')==0", "assert count_vowels('AEI')==3"]),
    ("Write a function to reverse the order of words in a sentence.",
     "def rev_words(s):\n    return ' '.join(s.split()[::-1])",
     ["assert rev_words('a b c')=='c b a'", "assert rev_words('hi')=='hi'", "assert rev_words('x y')=='y x'"]),
    ("Write a function to return the n-th Fibonacci number (fib(0)=0, fib(1)=1).",
     "def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a",
     ["assert fib(0)==0", "assert fib(1)==1", "assert fib(10)==55"]),
    ("Write a function to remove duplicates from a list while keeping order.",
     "def dedup(xs):\n    seen = set()\n    out = []\n    for x in xs:\n        if x not in seen:\n            seen.add(x)\n            out.append(x)\n    return out",
     ["assert dedup([1,2,1,3,2])==[1,2,3]", "assert dedup([])==[]", "assert dedup([5,5,5])==[5]"]),
    ("Write a function to find the greatest common divisor of two numbers.",
     "def gcd2(a, b):\n    while b:\n        a, b = b, a % b\n    return a",
     ["assert gcd2(12,18)==6", "assert gcd2(7,3)==1", "assert gcd2(0,5)==5"]),
    ("Write a function to flatten a list of lists.",
     "def flatten(xss):\n    return [x for xs in xss for x in xs]",
     ["assert flatten([[1],[2,3]])==[1,2,3]", "assert flatten([])==[]", "assert flatten([[],[1]])==[1]"]),
]


def demo_tasks() -> list[dict]:
    return [
        {"task_id": 9000 + i, "text": text, "code": code, "test_list": tests, "test_setup_code": ""}
        for i, (text, code, tests) in enumerate(_T)
    ]
