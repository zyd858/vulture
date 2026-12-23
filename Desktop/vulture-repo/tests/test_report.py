import pytest

from . import v

assert v  # Silence pyflakes

mock_code = """\
import foo

class Foo:
    def __init__(self):
        print("Initialized foo")

    def bar(self):
        self.foobar = "unused attribute"
        foobar = "unused variable"
        日本人 = "unused variable"
        return
        print("unreachable")

    @property
    def myprop(self):
        pass

def myfunc():
    pass
"""


@pytest.fixture
def check_report(v, capsys):
    def test_report(code, expected, make_whitelist=False):
        filename = "foo.py"
        v.scan(code, filename=filename)
        capsys.readouterr()
        ret = v.report(make_whitelist=make_whitelist)
        assert ret
        assert capsys.readouterr().out == expected.format(filename=filename)

    return test_report


def test_logging(v, capsys):
    expected = "\u65e5\u672c\u4eba\xc0\n"
    v._log("日本人À")
    assert capsys.readouterr().out == expected


def test_item_report(check_report):
    expected = """\
{filename}:1: [DEAD CODE] unused import 'foo' (confidence: 90%)
{filename}:3: [DEAD CODE] unused class 'Foo' (confidence: 60%)
{filename}:7: [DEAD CODE] unused method 'bar' (confidence: 60%)
{filename}:8: [DEAD CODE] unused attribute 'foobar' (confidence: 60%)
{filename}:9: [DEAD CODE] unused variable 'foobar' (confidence: 60%)
{filename}:10: [DEAD CODE] unused variable '\u65e5\u672c\u4eba' (confidence: 60%)
{filename}:12: [DEAD CODE] unreachable code after 'return' (confidence: 100%)
{filename}:14: [DEAD CODE] unused property 'myprop' (confidence: 60%)
{filename}:18: [DEAD CODE] unused function 'myfunc' (confidence: 60%)
"""
    check_report(mock_code, expected)


def test_make_whitelist(check_report):
    expected = """\
foo  # unused import ({filename}:1)
Foo  # unused class ({filename}:3)
_.bar  # unused method ({filename}:7)
_.foobar  # unused attribute ({filename}:8)
foobar  # unused variable ({filename}:9)
\u65e5\u672c\u4eba  # unused variable ({filename}:10)
# unreachable code after 'return' ({filename}:12)
_.myprop  # unused property ({filename}:14)
myfunc  # unused function ({filename}:18)
"""
    check_report(mock_code, expected, make_whitelist=True)
