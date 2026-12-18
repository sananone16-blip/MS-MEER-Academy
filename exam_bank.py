"""Final exam question bank. Every student gets a different random set from this bank (see exam.py).

T = "what is printed?" (checked by really running the code: python3 exam_bank.py)
E = "what happens?" (the code raises this error; also checked)
C = concept question.
Keep every question inside the 35-day syllabus. Never use the character | and never edit an old question's
text lightly: its id is made from the text, so a changed text counts as a new question.
"""
import contextlib
import hashlib
import io

BANK = []


def _add(q, a, w, code="", mono=False, out=None, err=None):
    assert len(w) == 3 and a not in w and len(set(w)) == 3, q
    qid = hashlib.md5((q + code).encode()).hexdigest()[:8]
    BANK.append({"id": qid, "q": q, "code": code, "a": a, "w": w, "mono": mono,
                 "out": a if out is None else out, "err": err})


def T(code, a, w, out=None):
    _add("What is printed by this code?", a, w, code.strip("\n"), True, out)


def E(code, a, w):
    _add("What happens when this code runs?", a, w, code.strip("\n"), True, err=a)


def C(q, a, w, mono=False):
    _add(q, a, w, "", mono)


# ---- numbers, operators, casting
T("print(10 // 3, 10 % 3)", "3 1", ["3.33 1", "3 3", "1 3"])
T("print(2 ** 3 ** 2)", "512", ["64", "36", "128"])
T('print(int("7") + float("2.5"))', "9.5", ["9", "72.5", "Error"])
T("print(type(5 / 1))", "<class 'float'>", ["<class 'int'>", "<class 'str'>", "<class 'number'>"])
T('print("5" + "3")', "53", ["8", "5 3", "Error"])
T('print("5" * 3)', "555", ["15", "5 5 5", "Error"])
T("x = 10\nx += 5\nx //= 2\nprint(x)", "7", ["7.5", "8", "15"])
T('print(bool(""), bool("0"), bool([]))', "False True False", ["False False False", "True True False", "False True True"])
T("print(5 > 3 and 2 > 4 or 1 < 2)", "True", ["False", "None", "Error"])
T("print(not (3 == 3.0))", "False", ["True", "None", "Error"])
T("print(abs(-5), max(3, 9, 4), min('b', 'a'))", "5 9 a", ["-5 9 a", "5 3 b", "5 9 b"])
T("print(int(7.9), round(7.5), int('8') // 3)", "7 8 2", ["8 8 2", "7 7 2", "7 8 3"])
# ---- strings
T('s = "PYTHON"\nprint(s[1:4])', "YTH", ["PYT", "YTHO", "PYTH"])
T('print("PYTHON"[::-1])', "NOHTYP", ["PYTHON", "NOHTY", "OHTYP"])
T('print("PYTHON"[-3:])', "HON", ["YTH", "PYT", "NOH"])
T('s = "banana"\nprint(s.count("an"), s.find("n"))', "2 2", ["1 2", "2 3", "3 2"])
T('print("  hi  ".strip().upper() + "!")', "HI!", ["  HI  !", "hi!", "HI !"])
T('print("a,b,c".split(","))', "['a', 'b', 'c']", ["['a,b,c']", "('a', 'b', 'c')", "a b c"])
T('name = "Ali"\nage = 20\nprint(f"{name} is {age + 1}")', "Ali is 21", ["Ali is 20", "{name} is {age + 1}", "Ali is age + 1"])
T('print(f"{3.14159:.2f}")', "3.14", ["3.1", "3.142", "3.14159"])
T('print("Hi", "there", sep="-", end="!")', "Hi-there!", ["Hi there!", "Hi - there !", "Hi-there"])
T('print(len("Python"), "Py" in "Python", "py" in "Python")', "6 True False", ["6 True True", "5 True False", "6 False False"])
T('print("a" < "b", "apple" < "Apple")', "True False", ["True True", "False False", "False True"])
T('print("hello world".replace("o", "0", 1).title())', "Hell0 World", ["Hell0 W0rld", "Hello World", "hell0 world"])
# ---- lists and tuples
T("a = [1, 2, 3]\nb = a\nb.append(4)\nprint(a)", "[1, 2, 3, 4]", ["[1, 2, 3]", "[4]", "Error"])
T("a = [1, 2, 3]\nb = a.copy()\nb.append(4)\nprint(a)", "[1, 2, 3]", ["[1, 2, 3, 4]", "[4]", "Error"])
T("x = [3, 1, 2]\nprint(x.sort())", "None", ["[1, 2, 3]", "[3, 2, 1]", "1"])
T("x = [3, 1, 2]\nx.reverse()\nprint(x)", "[2, 1, 3]", ["[1, 2, 3]", "[3, 2, 1]", "[3, 1, 2]"])
T("x = [1, 2, 3, 4, 5]\nprint(x[1:4], x[::2])", "[2, 3, 4] [1, 3, 5]", ["[1, 2, 3] [1, 3, 5]", "[2, 3, 4, 5] [2, 4]", "[2, 3, 4] [2, 4]"])
T("x = [1, 2, 3]\nx.insert(1, 9)\nprint(x)", "[1, 9, 2, 3]", ["[9, 1, 2, 3]", "[1, 2, 9, 3]", "[1, 2, 3, 9]"])
T("x = [1, 2, 3]\nprint(x.pop(), x)", "3 [1, 2]", ["1 [2, 3]", "3 [1, 2, 3]", "[1, 2] 3"])
T("print(len([1, [2, 3], 4]))", "3", ["4", "2", "5"])
T("t = (1, [2])\nt[1].append(3)\nprint(t)", "(1, [2, 3])", ["(1, [2])", "(1, 2, 3)", "TypeError"])
T("print((1, 2, 2, 3).count(2), (5, 6, 7).index(7))", "2 2", ["2 3", "1 2", "3 2"])
T('t = ("a", "b")\nprint(t * 2)', "('a', 'b', 'a', 'b')", ["('aa', 'bb')", "('a', 'b')", "('a', 'b', 2)"])
E("t = (1, 2, 3)\nt[0] = 9", "TypeError", ["No error, t becomes (9, 2, 3)", "NameError", "IndexError"])
E('x = "hello"\nx[0] = "H"', "TypeError", ["No error, x becomes Hello", "ValueError", "IndexError"])
E("print([1, 2, 3][5])", "IndexError", ["KeyError", "ValueError", "Prints None"])
# ---- sets and dictionaries
T("print(len({1, 2, 2, 3, 3, 3}))", "3", ["6", "2", "4"])
T("print({1, 2, 3} & {2, 3, 4})", "{2, 3}", ["{1, 2, 3, 4}", "{1, 4}", "{2, 3, 4}"])
T("print({1, 2, 3} - {2})", "{1, 3}", ["{2}", "{1, 2, 3}", "{3}"])
T('d = {"a": 1, "b": 2}\nprint(d.get("c", 0))', "0", ["None", "KeyError", "c"])
T('d = {"a": 1}\nd.update({"b": 2, "a": 5})\nprint(d)', "{'a': 5, 'b': 2}", ["{'a': 1, 'b': 2}", "{'a': 1}", "{'b': 2}"])
T('d = {"a": 1, "b": 2}\nprint(d.pop("a"), d)', "1 {'b': 2}", ["a {'b': 2}", "1 {'a': 1, 'b': 2}", "{'b': 2} 1"])
T('d = {"x": 1, "y": 2}\nfor k in d:\n    print(k, end="")', "xy", ["12", "x1y2", "yx"])
T('d = {1: "a", 1: "b"}\nprint(d)', "{1: 'b'}", ["{1: 'a'}", "{1: 'a', 1: 'b'}", "Error"])
T('d = {"a": 1, "b": 2}\nprint(list(d.values()), len(d))', "[1, 2] 2", ["['a', 'b'] 2", "[1, 2] 1", "[1, 2] 4"])
E('d = {"a": 1}\nprint(d["b"])', "KeyError", ["IndexError", "NameError", "Prints None"])
# ---- decisions and loops
T('x = 15\nif x > 20:\n    print("A")\nelif x > 10:\n    print("B")\nelif x > 5:\n    print("C")\nelse:\n    print("D")', "B", ["A", "C", "D"])
T('x = 3\nmatch x:\n    case 1:\n        print("one")\n    case 3:\n        print("three")\n    case _:\n        print("other")', "three", ["one", "other", "three other"])
T('for i in range(2, 10, 3):\n    print(i, end=" ")', "2 5 8", ["2 5 8 11", "3 6 9", "2 4 6 8"])
T("total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)", "10", ["15", "6", "4"])
T('n = 3\nwhile n > 0:\n    print(n, end=" ")\n    n -= 1', "3 2 1", ["3 2 1 0", "1 2 3", "2 1 0"])
T('for i in range(5):\n    if i == 3:\n        break\n    print(i, end="")', "012", ["0123", "01234", "12"])
T('for i in range(5):\n    if i % 2 == 0:\n        continue\n    print(i, end="")', "13", ["024", "1234", "01234"])
T('for i in range(3):\n    if i == 5:\n        break\nelse:\n    print("done")', "done", ["Nothing is printed", "Error", "5"])
T('for i in range(3):\n    if i == 1:\n        break\nelse:\n    print("done")\nprint("end")', "Only end", ["done and end", "Only done", "Nothing is printed"], out="end")
T('count = 0\nfor i in range(3):\n    for j in range(2):\n        count += 1\nprint(count)', "6", ["5", "3", "2"])
# ---- functions and recursion
T("def f(a, b=2):\n    return a * b\nprint(f(3), f(3, 4))", "6 12", ["6 7", "3 4", "9 12"])
T('def f():\n    print("hi")\nx = f()\nprint(x)', "hi, then None", ["hi, then hi", "Only hi", "Only None"], out="hi\nNone")
T("def f(n):\n    if n <= 1:\n        return 1\n    return n * f(n - 1)\nprint(f(4))", "24", ["10", "4", "12"])
T("def f(n):\n    if n == 0:\n        return 0\n    return n + f(n - 1)\nprint(f(4))", "10", ["24", "4", "0"])
T("x = 5\ndef f():\n    x = 10\nf()\nprint(x)", "5", ["10", "None", "Error"])
T("def f(a, b):\n    return a - b\nprint(f(b=1, a=5))", "4", ["-4", "6", "Error"])
T("def f():\n    return 1, 2\nprint(f())", "(1, 2)", ["[1, 2]", "1 2", "1"])
T('def f(x):\n    return x\n    print("after")\nf(1)\nprint("end")', "end", ["after", "after, then end", "Nothing is printed"])
# ---- errors
T('try:\n    print(1 / 0)\nexcept ZeroDivisionError:\n    print("zero")\nfinally:\n    print("done")', "zero, then done", ["done only", "zero only", "Error"], out="zero\ndone")
T('try:\n    x = int("abc")\nexcept ValueError:\n    print("bad")\nelse:\n    print("ok")', "bad", ["ok", "bad, then ok", "Error"])
T('try:\n    print("a")\nexcept:\n    print("b")\nelse:\n    print("c")\nfinally:\n    print("d")', "a, c, d", ["a, b, d", "a, d", "a, b, c, d"], out="a\nc\nd")
E('print("a" + 1)', "TypeError", ["ValueError", "Prints a1", "SyntaxError"])
E('print(int("3.5"))', "ValueError", ["TypeError", "Prints 3", "Prints 4"])
E("print(undefined_name)", "NameError", ["SyntaxError", "Prints None", "KeyError"])
# ---- concepts from the course
C("What does input() always return?", "A string, even if the user types digits", ["An int if digits are typed", "A float", "Whatever type the user typed"])
C("Which is NOT a valid variable name?", "2nd_place", ["_count", "total2", "myName"], True)
C("Which collection is unordered and cannot hold duplicates?", "set", ["list", "tuple", "str"], True)
C("What is a docstring?", "A triple-quoted string right under def that documents the function",
  ["A comment that starts with #", "A type of variable", "A function argument with a default value"])
C("What is the base case in recursion?", "The condition that stops the function from calling itself",
  ["The first line of the function", "The value returned to the user", "The loop inside the function"])
C("What happens if a recursive function has no base case?", "RecursionError (maximum recursion depth exceeded)",
  ["It returns None", "It runs once and stops", "SyntaxError before running"])
C("Which block runs whether or not an exception happened?", "finally", ["else", "except", "try"], True)
C("What does pip do?", "Installs Python packages from the internet", ["Runs a Python file", "Checks code for errors", "Converts Python to C"])
C("In print(a, b, sep='-', end='!'), what does end control?", "The text printed after everything else, instead of a new line",
  ["The text printed between a and b", "The last item in the list", "The number of lines printed"])
C("Which statement about a for-else block is true?", "The else runs only if the loop finished without break",
  ["The else runs only if the loop used break", "The else runs on every iteration", "The else runs before the loop"])


def check():
    """Run every T/E item for real and compare. Prints problems; returns the number of problems."""
    bad = 0
    ids = [q["id"] for q in BANK]
    assert len(ids) == len(set(ids)), "duplicate id"
    for item in BANK:
        if not item["code"]:
            continue
        buf = io.StringIO()
        raised = None
        try:
            with contextlib.redirect_stdout(buf):
                exec(item["code"], {})
        except Exception as error:
            raised = type(error).__name__
        if item["err"]:
            ok = raised == item["err"]
        else:
            ok = raised is None and buf.getvalue().strip() == item["out"]
        if not ok:
            bad += 1
            print("WRONG:", item["code"].replace("\n", " / "), "| expected", item["out"] or item["err"],
                  "| got", raised or buf.getvalue().strip())
    return bad


if __name__ == "__main__":
    problems = check()
    print(len(BANK), "questions,", problems, "problems")
