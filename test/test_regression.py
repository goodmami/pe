
import pytest

import pe


@pytest.mark.parametrize('parser', ['packrat', 'machine', 'machine-python'])
def test_capture_choice(parser):
    assert pe.match(r'~("a" / "b" / "c")', 'c', parser=parser) is not None
    assert pe.match(r'~("a" / "b" / "c")', 'b', parser=parser) is not None
    assert pe.match(r'~("a" / "b" / "c")', 'a', parser=parser) is not None


@pytest.mark.parametrize('parser', ['packrat', 'machine', 'machine-python'])
def test_multi_range_charclass(parser):
    p = pe.compile(
        r'''
        Start    <- ["] CHAR* ["]
        CHAR     <- [ !#-\[\]-\U0010ffff]
        ''',
        parser=parser,
    )
    assert p.match('""') is not None
    assert p.match('"a"') is not None
    assert p.match('"ab"') is not None
    assert p.match('"1a"') is not None
    assert p.match('"1"') is not None
    assert p.match('"\U0010ffff"') is not None
    assert p.match('"a1"') is not None


@pytest.mark.parametrize('parser', ['packrat', 'machine', 'machine-python'])
def test_capture_repeated(parser):
    m1 = pe.match('"a"+', 'aaa', parser=parser)
    assert m1.group() == 'aaa'
    assert m1.groups() == ()
    m2 = pe.match('~"a"+', 'aaa', parser=parser)
    assert m2.group() == 'aaa'
    assert m2.groups() == ('aaa',)
    m3 = pe.match('(~"a")+', 'aaa', parser=parser)
    assert m3.group() == 'aaa'
    assert m3.groups() == ('a', 'a', 'a')


@pytest.mark.parametrize('parser', ['packrat', 'machine', 'machine-python'])
def test_regex_optimized_quantified_literal(parser):
    """https://github.com/goodmami/pe/issues/54"""

    p = pe.compile("Start <- 'ab'? 'c'", parser=parser, flags=pe.REGEX)
    assert p.match("c", flags=pe.NONE).group(0) == "c"
    assert p.match("abc", flags=pe.NONE).group(0) == "abc"
    assert p.match("ababc", flags=pe.NONE) is None
    assert p.match("ac", flags=pe.NONE) is None
    assert p.match("abac", flags=pe.NONE) is None

    p = pe.compile("Start <- 'ab'* 'c'", parser=parser, flags=pe.REGEX)
    assert p.match("c", flags=pe.NONE).group(0) == "c"
    assert p.match("abc", flags=pe.NONE).group(0) == "abc"
    assert p.match("ababc", flags=pe.NONE).group(0) == "ababc"
    assert p.match("ac", flags=pe.NONE) is None
    assert p.match("abac", flags=pe.NONE) is None

    p = pe.compile("Start <- 'ab'+ 'c'", parser=parser, flags=pe.REGEX)
    assert p.match("c", flags=pe.NONE) is None
    assert p.match("abc", flags=pe.NONE).group(0) == "abc"
    assert p.match("ababc", flags=pe.NONE).group(0) == "ababc"
    assert p.match("ac", flags=pe.NONE) is None
    assert p.match("abac", flags=pe.NONE) is None

    p = pe.compile("Start <- 'ab'{2} 'c'", parser=parser, flags=pe.REGEX)
    assert p.match("c", flags=pe.NONE) is None
    assert p.match("abc", flags=pe.NONE) is None
    assert p.match("ababc", flags=pe.NONE).group(0) == "ababc"
    assert p.match("ac", flags=pe.NONE) is None
    assert p.match("abac", flags=pe.NONE) is None


def test_parse_error_escapes_regex_whitespace():
    parser = pe.compile('"a" [ \t\r\n] "b"', parser='packrat')
    with pytest.raises(pe.ParseError) as error:
        parser.match('ab')
    assert str(error.value).endswith(r'ParseError: `a[ \t\r\n]b`')
    assert parser.match('a\rb') is not None
