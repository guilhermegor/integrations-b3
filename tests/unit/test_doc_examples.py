"""Every Python block of the README and the docs still matches the package.

The blocks are never run: running one would log in to B3 or call it. Each is compiled, each name
it imports from the package is resolved, and each call to such a name is bound to its signature.
"""

import ast
from functools import reduce
from importlib import import_module
import inspect
from pathlib import Path
from pkgutil import resolve_name
import re
from textwrap import dedent

import pytest


_PATH_ROOT = Path(__file__).parents[2]
_RE_BLOCK = re.compile(
    r"^([ \t]*)(`{3,}|~{3,})[ \t]*python(?![\w-])[^\n]*\n(.*?)^\1\2[`~]*[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
_LIST_BLOCKS = [
    pytest.param(
        dedent(cls_match[3]), id=f"{path_page.relative_to(_PATH_ROOT).as_posix()}-{int_block}"
    )
    for path_page in [_PATH_ROOT / "README.md", *sorted((_PATH_ROOT / "docs").rglob("*.md"))]
    for int_block, cls_match in enumerate(
        _RE_BLOCK.finditer(path_page.read_text(encoding="utf-8"))
    )
]


def imported_names(cls_tree: ast.Module) -> dict[str, object]:
    """Resolve what a block imports from the package.

    Parameters
    ----------
    cls_tree : ast.Module
        The parsed block.

    Returns
    -------
    dict[str, object]
        Each imported name and the object it stands for.
    """
    dict_from = {
        cls_alias.asname or cls_alias.name: resolve_name(f"{cls_node.module}.{cls_alias.name}")
        for cls_node in ast.walk(cls_tree)
        if isinstance(cls_node, ast.ImportFrom)
        and str(cls_node.module).startswith("integrations_b3")
        for cls_alias in cls_node.names
    }
    list_plain = [
        (cls_alias, import_module(cls_alias.name))
        for cls_node in ast.walk(cls_tree)
        if isinstance(cls_node, ast.Import)
        for cls_alias in cls_node.names
        if cls_alias.name.split(".")[0] == "integrations_b3"
    ]
    return dict_from | {
        cls_alias.asname or "integrations_b3": cls_module
        if cls_alias.asname
        else import_module("integrations_b3")
        for cls_alias, cls_module in list_plain
    }


def bind_calls(str_source: str) -> list[inspect.BoundArguments]:
    """Bind each call of an imported name to the real signature.

    Parameters
    ----------
    str_source : str
        One block.

    Returns
    -------
    list of inspect.BoundArguments
        One per call; a call that does not fit raises ``TypeError``.

    Raises
    ------
    AssertionError
        If a call unpacks ``*`` or ``**``, which cannot be checked without running the block.
    """
    compile(str_source, "<doc block>", "exec")
    cls_tree = ast.parse(str_source)
    dict_names = imported_names(cls_tree)
    list_calls = [
        (ast.unparse(cls_node.func).split("."), cls_node)
        for cls_node in ast.walk(cls_tree)
        if isinstance(cls_node, ast.Call)
    ]
    list_unpacked = [
        ast.unparse(cls_node)
        for list_path, cls_node in list_calls
        if list_path[0] in dict_names
        for cls_arg in [*cls_node.args, *cls_node.keywords]
        if isinstance(cls_arg, ast.Starred)
        or (isinstance(cls_arg, ast.keyword) and not cls_arg.arg)
    ]
    assert not list_unpacked, f"unpacked arguments cannot be checked: {list_unpacked}"
    return [
        inspect.signature(reduce(getattr, list_path[1:], dict_names[list_path[0]])).bind(
            *cls_node.args, **{str(cls_kw.arg): cls_kw.value for cls_kw in cls_node.keywords}
        )
        for list_path, cls_node in list_calls
        if list_path[0] in dict_names
    ]


@pytest.mark.parametrize("str_source", _LIST_BLOCKS)
def test_doc_block_calls_match_the_package(*, str_source: str) -> None:
    """A block compiles, imports names that exist and calls them as they are.

    Parameters
    ----------
    str_source : str
        One block.
    """
    assert isinstance(bind_calls(str_source), list)


def test_doc_blocks_are_found() -> None:
    """An empty list would skip the test above in silence."""
    assert _LIST_BLOCKS


@pytest.mark.parametrize(
    ("str_source", "cls_error"),
    [
        ("from integrations_b3.imercado import read_rcf\nread_rcf(nope=1)\n", TypeError),
        ("import integrations_b3.imercado as m\nm.read_rcf(nope=1)\n", TypeError),
        (
            "import integrations_b3.imercado\nintegrations_b3.imercado.read_rcf(nope=1)\n",
            TypeError,
        ),
        ("import integrations_b3\nintegrations_b3.read_rcf(nope=1)\n", AttributeError),
        ("from integrations_b3.imercado import read_rcf\nread_rcf(*('a', 'b'))\n", AssertionError),
        ("from integrations_b3.imercado import nope\n", AttributeError),
        ("import integrations_b3.nope\n", ModuleNotFoundError),
        ("def (:\n", SyntaxError),
        ("return 1\n", SyntaxError),
    ],
)
def test_bind_calls_rejects_a_block_that_does_not_fit(
    *, str_source: str, cls_error: type[Exception]
) -> None:
    """Should-fail witness: each way a block can be wrong is refused.

    Parameters
    ----------
    str_source : str
        One wrong block.
    cls_error : type of Exception
        What refuses it.
    """
    with pytest.raises(cls_error):
        bind_calls(str_source)


@pytest.mark.parametrize("str_fence", ["```", "````", "~~~"])
def test_block_pattern_reads_each_fence(*, str_fence: str) -> None:
    """A fence of another kind or length is not skipped.

    Parameters
    ----------
    str_fence : str
        The opening and closing fence.
    """
    assert _RE_BLOCK.search(f"{str_fence}python\nx = 1\n{str_fence}\n")
