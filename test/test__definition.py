
import pytest

from pe._parse import loads
from pe.operators import Regex

patterns = [
    '.',
    '"a"',
    r'"\""',
    '[a]',
    '[a-z]',
    r'[\[\]]',
    'A',
    '"a"?',
    'A*',
    '[a]+',
    'A{2}',
    'A{2,5}',
    'A{2,}',
    'A{,5}',
    'A{,}',
    '&A',
    '!A',
    '~A',
    'a:A',
    'A B',
    'A / B',
    'A (B / C)',
    '(A B)+',
    '&A*',
    '(~A)*',
    'A (B / (~C)?)',
]


@pytest.mark.parametrize('pat', patterns)
def test_format(pat):
    start, defmap = loads(pat)
    defn = defmap[start]
    assert str(defn) == pat


def test_format_regex_controls():
    assert str(Regex('a\x00b')) == r'`a\x00b`'
    assert str(Regex(r'\s+\d+')) == r'`\s+\d+`'
    assert str(Regex(r'\\ ')) == r'`\\ `'
