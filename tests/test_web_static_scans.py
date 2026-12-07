"""The purchase component's import boundary, measured at ``I2a``.

``AC-12`` splits across landings and this module carries the ``I2a`` half of it
(plan section 8.1, ``D-116``): the declared literal is fifteen, one literal in one
module; everything the component has created so far is a **subset** of it; its
network-import set is empty; and the reverse equality - no file under ``achat/``
names the purchase component - reads zero over the **complete** fifteen-name
universe, which is why it is non-vacuous here even though nine of the fifteen
modules do not exist yet. The file-set equality, the reachability of every
declared module and the network set of exactly ``fetch.py`` are ``I3`` and ``I7``.

The two resolver assertions are the point of the additive static-scan surface
(``AR-25``, ``AR-27``, ``AR-29``): the triple reader keeps a dotted name whole
where the older helper truncates it, and one resolver answers both the reachable
set and the files it names - with a planted package proving that a relative chain
is followed, a foreign import terminates the walk and an unreferenced module is
not invented.
"""

import ast
import sys
import tempfile
import unittest
from pathlib import Path

import support.staticscan as staticscan

REPO_ROOT = Path(__file__).resolve().parent.parent
ACHAT_ROOT = REPO_ROOT / "achat"
ACHAT_WEB_ROOT = REPO_ROOT / "achat_web"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from achat_web import config, errors, models  # noqa: E402

#: The fifteen declared modules, enumerated (``AR-20``, ``D-85``), with no
#: ``actions`` among them: the purchase has no action surface at all.
FIFTEEN = (
    "__init__",
    "__main__",
    "cli",
    "config",
    "console",
    "errors",
    "extract",
    "fetch",
    "models",
    "normalize",
    "pipeline",
    "providers",
    "rank",
    "report",
    "sources",
)

NETWORK_MODULES = (
    "socket",
    "socketserver",
    "http",
    "ssl",
    "urllib",
    "urllib3",
    "webbrowser",
    "subprocess",
    "ftplib",
    "smtplib",
    "xmlrpc",
    "httpx",
    "requests",
    "aiohttp",
    "playwright",
    "selenium",
)

BASE_EXIT_NAMES = ("EXIT_OK", "EXIT_FAILURE", "EXIT_USAGE", "EXIT_INTERRUPTED")


def created_modules():
    """Every ``*.py`` file the component has created, by stem."""

    return sorted(path.stem for path in ACHAT_WEB_ROOT.rglob("*.py") if path.is_file())


def declared_errors(names):
    """The reasons a candidate declared-module tuple is not the pinned one."""

    problems = []
    if list(names) != sorted(names):
        problems.append("the names are not sorted")
    if len(names) != len(FIFTEEN):
        problems.append(f"the literal carries {len(names)} names")
    if len(set(names)) != len(names):
        problems.append("a name is duplicated")
    if set(names) != set(FIFTEEN):
        problems.append("the name set moved")
    if "actions" in names:
        problems.append("an action module is declared")
    return problems


def declared_names_of(path):
    """The module-level ``DECLARED_MODULES`` names assigned in ``path``.

    ``ast.Assign`` and ``ast.AnnAssign`` alike: an annotated second declaration
    is still a second declaration site (``AR-21``).
    """

    found = []
    for node in staticscan.parse(path).body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name) and target.id == "DECLARED_MODULES":
                    found.append((path, node.lineno))
    return found


def exit_bindings_of(path):
    """Every module-level ``EXIT_*`` binding of ``path``, as ``(name, value)``.

    A list rather than a mapping, because the assertion this feeds is a **site**
    count (``AR-22``, ``T-20``): two assignments of the same name in one module,
    or in two modules, must both be visible, and a dict keyed by name would hide
    the first one silently.
    """

    found = []
    for node in staticscan.parse(path).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id.startswith("EXIT_"):
                value = node.value
                literal = (
                    value.value if isinstance(value, ast.Constant) else ast.unparse(value)
                )
                found.append((target.id, literal))
    return found


def names_forbidden(names):
    """The forbidden dotted names: the package and its complete module universe."""

    return {"achat_web"} | {f"achat_web.{name}" for name in names}


def module_stem(dotted):
    """The declared-form stem of a dotted component module name."""

    _, _, tail = dotted.partition(".")
    return tail or "__init__"


def offenders(root, forbidden):
    """The files under ``root`` whose import triples name a forbidden module."""

    found = []
    for path in staticscan.python_files(root):
        for level, module, name in staticscan.import_triples(path):
            if level:
                continue
            denoted = {module} if name is None else {module, f"{module}.{name}"}
            if denoted & forbidden:
                found.append(staticscan.repo_path(path, root))
                break
    return sorted(found)


def subset_errors(created, declared):
    """The reasons a candidate created set is not a subset of ``declared``."""

    problems = []
    if not created:
        problems.append("the created set is empty")
    extra = set(created) - set(declared)
    if extra:
        problems.append(f"created outside the declaration: {sorted(extra)}")
    return problems


class ImportBoundaryTests(unittest.TestCase):
    def test_the_declared_literal_is_the_fifteen_pinned_names(self):
        self.assertEqual(declared_errors(config.DECLARED_MODULES), [])
        self.assertEqual(len(config.DECLARED_MODULES), len(FIFTEEN))

    def test_a_sixteenth_name_or_a_declared_action_module_reddens(self):
        self.assertTrue(declared_errors(config.DECLARED_MODULES + ("actions",)))
        self.assertTrue(declared_errors(config.DECLARED_MODULES[:-1]))
        self.assertTrue(declared_errors(tuple(sorted(FIFTEEN[:14] + ("actions",)))))

    def test_the_declared_literal_has_exactly_one_declaration_site(self):
        self.assertGreaterEqual(len(created_modules()), 1, "the universe is empty")
        sites = []
        for name in created_modules():
            sites.extend(declared_names_of(ACHAT_WEB_ROOT / f"{name}.py"))
        self.assertEqual(sorted({path.name for path, _line in sites}), ["config.py"])
        self.assertEqual(len(sites), 1, "a second assignment reddens")

    def test_every_declared_name_is_a_flat_module_identifier(self):
        self.assertGreaterEqual(len(config.DECLARED_MODULES), 1, "the universe is empty")
        for name in config.DECLARED_MODULES:
            with self.subTest(module=name):
                self.assertTrue(name.isidentifier(), "a declared name is not an identifier")
                self.assertFalse(Path(name).suffix, "a declared name carries an extension")
        self.assertFalse("extra/models".isidentifier(), "a path would pass a length check")

    def test_no_nested_module_hides_behind_a_declared_stem(self):
        self.assertGreaterEqual(len(created_modules()), 1, "the universe is empty")
        relatives = sorted(
            path.relative_to(ACHAT_WEB_ROOT).as_posix()
            for path in ACHAT_WEB_ROOT.rglob("*.py")
            if path.is_file()
        )
        self.assertEqual(relatives, sorted(f"{name}.py" for name in created_modules()))
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory) / "planted"
            (package / "extra").mkdir(parents=True)
            (package / "models.py").write_text("VALUE = 1\n", encoding="utf-8")
            (package / "extra" / "models.py").write_text("VALUE = 2\n", encoding="utf-8")
            planted = sorted(
                path.relative_to(package).as_posix()
                for path in package.rglob("*.py")
                if path.is_file()
            )
            stems = sorted(path.stem for path in package.rglob("*.py") if path.is_file())
            self.assertEqual(planted, ["extra/models.py", "models.py"])
            self.assertEqual(stems, ["models", "models"], "the stems collide, the paths do not")

    def test_the_created_set_is_a_non_empty_subset_of_the_declared_set(self):
        self.assertEqual(subset_errors(created_modules(), config.DECLARED_MODULES), [])
        self.assertTrue(subset_errors(created_modules() + ["actions"], config.DECLARED_MODULES))
        self.assertTrue(subset_errors([], config.DECLARED_MODULES))

    def test_the_network_import_set_is_empty(self):
        found = staticscan.modules_importing(ACHAT_WEB_ROOT, NETWORK_MODULES)
        self.assertGreaterEqual(len(created_modules()), 1, "the universe is empty")
        self.assertEqual(found, set())
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "planted.py"
            planted.write_text("import socket\n", encoding="utf-8")
            self.assertEqual(
                staticscan.absolute_modules(planted) & set(NETWORK_MODULES), {"socket"}
            )

    def test_the_reverse_equality_is_zero_over_the_complete_universe(self):
        self.assertGreaterEqual(
            len(staticscan.python_files(ACHAT_ROOT)), 1, "the achat/ universe is empty"
        )
        self.assertEqual(offenders(ACHAT_ROOT, names_forbidden(config.DECLARED_MODULES)), [])
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "planted.py"
            planted.write_text("import achat_web.models\n", encoding="utf-8")
            self.assertEqual(
                offenders(Path(directory), names_forbidden(config.DECLARED_MODULES)),
                ["planted.py"],
            )

    def test_the_triple_reader_keeps_a_dotted_name_whole(self):
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "planted.py"
            planted.write_text(
                "import achat.monitoring.record\n"
                "from achat.monitoring.record import Store\n"
                "from . import errors\n",
                encoding="utf-8",
            )
            self.assertEqual(
                staticscan.import_triples(planted),
                {
                    (0, "achat.monitoring.record", None),
                    (0, "achat.monitoring.record", "Store"),
                    (1, None, "errors"),
                },
            )
            self.assertEqual(
                staticscan.imported_modules(planted),
                {".", "achat"},
                "the older helper truncates the dotted name; that is the residual",
            )

    def test_the_one_closure_resolver_reaches_the_entry_chain(self):
        closed = staticscan.closure(ACHAT_WEB_ROOT, ["achat_web.__main__"])
        self.assertEqual(
            {"achat_web.__main__", "achat_web.cli"} - closed.modules,
            set(),
            "the entry chain is not reachable",
        )
        self.assertEqual(
            {module_stem(name) for name in closed.modules}
            - set(config.DECLARED_MODULES),
            set(),
        )
        self.assertEqual(
            {path.stem for path in closed.paths} - set(created_modules()), set()
        )

    def test_the_closure_follows_relatives_and_stops_at_a_foreign_import(self):
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory) / "planted_pkg"
            package.mkdir()
            (package / "__init__.py").write_text("from . import a\n", encoding="utf-8")
            (package / "a.py").write_text("from .b import value\n", encoding="utf-8")
            (package / "b.py").write_text("import socket\n", encoding="utf-8")
            (package / "orphan.py").write_text("VALUE = 1\n", encoding="utf-8")
            closed = staticscan.closure(package, ["planted_pkg"])
            self.assertEqual(
                closed.modules, frozenset({"planted_pkg", "planted_pkg.a", "planted_pkg.b"})
            )
            self.assertEqual(
                sorted(path.name for path in closed.paths), ["__init__.py", "a.py", "b.py"]
            )

    def test_the_exit_surface_has_one_declaration_and_reads_three(self):
        sites = []
        for name in created_modules():
            path = ACHAT_WEB_ROOT / f"{name}.py"
            for binding, value in exit_bindings_of(path):
                sites.append((binding, value, path.name))
        self.assertEqual(len(sites), 1, "a second declaration site reddens")
        self.assertEqual(sites[0], ("EXIT_DECLINED", 3, "errors.py"))
        self.assertEqual(set(BASE_EXIT_NAMES) & {name for name, _v, _p in sites}, set())
        self.assertEqual(errors.EXIT_DECLINED, 3)
        self.assertEqual(errors.CLOSED_EXITS, (0, 1, 2, 3, 130))
        with tempfile.TemporaryDirectory() as directory:
            planted = Path(directory) / "planted.py"
            planted.write_text("EXIT_DECLINED = 2\nEXIT_OK = 0\n", encoding="utf-8")
            self.assertEqual(
                exit_bindings_of(planted), [("EXIT_DECLINED", 2), ("EXIT_OK", 0)]
            )
            twice = Path(directory) / "twice.py"
            twice.write_text("EXIT_DECLINED = 3\nEXIT_DECLINED = 4\n", encoding="utf-8")
            self.assertEqual(len(exit_bindings_of(twice)), 2, "a name-keyed map hides one")

    def test_the_document_key_set_is_not_derived_from_the_offer_set(self):
        self.assertEqual(set(models.OFFER_FIELDS) & set(models.JSON_KEYS), {"mode_livraison"})
        self.assertEqual(len(models.OFFER_FIELDS), 14)
        self.assertEqual(len(models.JSON_KEYS), 11)


if __name__ == "__main__":
    unittest.main()
