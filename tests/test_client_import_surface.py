"""vedika/client.py held about a thousand generated Vastu TypedDict classes, built on every import.

Building them took a large share of `import vedika`. The shapes now live in
the package vedika/_vastu_types and are loaded on first use. These tests pin what must not change:
the module's public surface, the import path of every shape, and the type hints of every method.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = (ROOT / "tests" / "fixtures" / "client_module_names.txt").read_text().split()
CLIENT_FILES = [ROOT / "vedika" / "client.py", ROOT / "vedika" / "vastu_room_capture.py", *sorted((ROOT / "vedika" / "_client").glob("*.py"))]
SHAPES = [n for n in GOLDEN if n.lstrip("_").startswith("Vastu") and n != "VastuOperation"]


def _python(code: str) -> str:
    done = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout.strip()


def test_dir_of_vedika_client_is_identical_to_the_pre_split_module():
    import vedika.client as client

    assert dir(client) == GOLDEN


def test_importing_vedika_does_not_build_the_generated_shapes():
    out = _python(
        "import sys, vedika, vedika.client as c\n"
        "built = sorted(n for n in set(vars(c)) - c._PLUMBING if n.lstrip('_').startswith('Vastu') and n != 'VastuOperation')\n"
        "print(len(built), 'vedika._vastu_types' in sys.modules)"
    )
    assert out == "0 False"


def test_the_client_stands_in_one_file_per_subject():
    # The generated shapes are in _vastu_types; the calls of the client are in _client.
    lines = {f.name: f.read_text().count("\n") for f in CLIENT_FILES}
    assert len(lines) > 10, lines
    assert {name: n for name, n in lines.items() if n > 600} == {}


def test_every_family_object_opens():
    from vedika import VedikaClient

    client = VedikaClient(api_key="vk_test_x")
    families = [n for k in VedikaClient.__mro__ for n, v in vars(k).items() if isinstance(v, property)]
    assert len(families) >= 12, families
    assert all(getattr(client, name)._c is client for name in families)
    assert client.chinese.feng_shui._c is client


def test_every_shape_resolves_to_the_object_in_the_types_module():
    out = _python(
        "import vedika.client as c\n"
        "from vedika import _vastu_types as t\n"
        f"names = {SHAPES!r}\n"
        "bad = [n for n in names if getattr(c, n) is not getattr(t, n)]\n"
        "print(len(names), bad)"
    )
    assert out == f"{len(SHAPES)} []"


def test_from_import_of_a_shape_still_works():
    out = _python(
        "from vedika.client import VastuAssessmentsRequest, VastuPlanImportPdfResponse, VastuJsonValue\n"
        "print(VastuAssessmentsRequest.__name__)"
    )
    assert out == "VastuAssessmentsRequest"


def test_a_star_import_brings_the_same_public_names_as_before_the_split():
    # With no __all__ in the module dict, `import *` copies every public name it finds there, so a
    # lazy shape would be left out. The module answers the __all__ lookup instead.
    out = _python(
        "ns = {}\n"
        "exec('from vedika.client import *', ns)\n"
        "print(' '.join(sorted(n for n in ns if n != '__builtins__')))"
    )
    assert out.split() == [n for n in GOLDEN if not n.startswith("_")]


def test_a_dunder_probe_alone_does_not_load_the_shapes():
    out = _python(
        "import sys, vedika.client as c\n"
        "print(hasattr(c, '__wrapped__'), hasattr(c, '__path__'), 'vedika._vastu_types' in sys.modules)"
    )
    assert out == "False False False"


def test_unknown_names_still_raise_attribute_error_and_dunders_do_not_load_the_shapes():
    out = _python(
        "import sys, vedika.client as c\n"
        "print(hasattr(c, 'VastuNoSuchShape'), hasattr(c, '__wrapped__'), hasattr(c, 'NoSuchName'))\n"
        "print('vedika._vastu_types' in sys.modules)"
    )
    assert out.splitlines()[0] == "False False False"


# The four tests below read type hints the way a caller's tools do (typing.get_type_hints with one
# argument, inspect.signature(eval_str=True)): in a fresh process, with no namespace passed and no
# shape used first. Each starts by proving the shapes are still unbuilt.
_FRESH = (
    "import inspect, sys, typing, vedika, vedika.client as c\n"
    "assert 'vedika._vastu_types' not in sys.modules\n"
)


def test_type_hints_of_every_client_method_resolve_in_a_fresh_process_with_no_namespace():
    out = _python(
        _FRESH
        + "own = [k for k in c.VedikaClient.__mro__ if k is not object]\n"
        "fns = [f for k in own for f in vars(k).values() if callable(f) and not isinstance(f, type)]\n"
        "hinted = [typing.get_type_hints(f) for f in fns]\n"
        "get = typing.get_type_hints(c.VedikaClient.vastu_properties_collaboration_get)\n"
        "assert get['params'] is c.VastuPropertiesCollaborationGetRequest, get\n"
        "assert get['return'] is c.VastuPropertiesCollaborationGetResponse, get\n"
        "def shaped(hints):\n"
        "    return any(getattr(v, '__module__', '').startswith('vedika._vastu_types.') for v in hints.values())\n"
        "print(len(fns), sum(1 for h in hinted if shaped(h)))"
    )
    # Every method resolved (no exception above); this checks the loop really covered the Vastu methods.
    methods, with_a_shape = (int(n) for n in out.split())
    assert methods >= with_a_shape >= 50, out


def test_type_hints_of_a_bound_method_and_an_evaluated_signature_resolve_in_a_fresh_process():
    out = _python(
        _FRESH
        + "client = c.VedikaClient(api_key='vk_test_x')\n"
        "bound = typing.get_type_hints(client.vastu_properties_activity_list)\n"
        "sig = inspect.signature(c.VedikaClient.vastu_drawing_sheet, eval_str=True)\n"
        "print(bound['params'].__name__, bound['return'].__name__)\n"
        "print(sig.parameters['params'].annotation.__name__, sig.return_annotation.__name__)"
    )
    assert out.split() == [
        "VastuPropertiesActivityListRequest",
        "VastuPropertiesActivityListResponse",
        "VastuDrawingSheetRequest",
        "VastuDrawingSheetResponse",
    ]


def test_type_hints_of_the_room_capture_helpers_resolve_in_a_fresh_process_with_no_namespace():
    out = _python(
        _FRESH
        + "up = typing.get_type_hints(vedika.upload_room_capture)\n"
        "merge = typing.get_type_hints(vedika.merge_room_captures)\n"
        "assert up['capture'] is c.VastuRoomCapture and up['return'] is c.VastuArRoomCaptureResponse, up\n"
        "assert up['device_attestation'] == typing.Optional[c.VastuDeviceAttestation], up\n"
        "assert merge['request'] is c.VastuArCaptureMergeRequest, merge\n"
        "assert merge['return'] is c.VastuArCaptureMergeResponse, merge\n"
        "print('ok')"
    )
    assert out == "ok"


def test_type_hints_of_every_shape_resolve_in_a_fresh_process_with_no_namespace():
    out = _python(
        _FRESH
        + f"names = {SHAPES!r}\n"
        "classes = [getattr(c, n) for n in names if isinstance(getattr(c, n), type)]\n"
        "for cls in classes:\n"
        "    typing.get_type_hints(cls)\n"
        "print(len(classes) > 1000)"
    )
    assert out == "True"


def test_the_sync_script_region_marker_lives_in_its_own_file_and_no_shape_file_reads_the_client():
    folder = ROOT / "vedika" / "_vastu_types"
    data = (folder / "response_data.py").read_text()
    for marker in ("# BEGIN GENERATED VASTU RESPONSE DATA", "class VastuArScanQualityData"):
        assert marker in data, marker
    files = sorted(folder.glob("*.py"))
    assert len(files) > 5, files
    for file in files:
        text = file.read_text()
        assert "from .client" not in text and "from ..client" not in text and "import client" not in text, file.name


def test_every_shape_file_is_on_the_list_the_package_exports():
    out = _python(
        "import pkgutil\n"
        "from vedika import _vastu_types as t\n"
        "listed = sorted(f.__name__.rsplit('.', 1)[1] for f in t._FILES)\n"
        "print(listed == sorted(m.name for m in pkgutil.iter_modules(t.__path__)))"
    )
    assert out == "True"


def test_the_models_module_lists_every_model_it_hands_on():
    out = _python(
        "import vedika.models as m\n"
        "from vedika._models import charts, questions, results\n"
        "own = {n for f in (charts, questions, results) for n, v in vars(f).items()\n"
        "       if not n.startswith('_') and getattr(v, '__module__', '') == f.__name__}\n"
        "print(len(own), own ^ set(m.__all__), [n for n in m.__all__ if not hasattr(m, n)])"
    )
    assert out == "41 set() []"


def test_a_cast_in_the_client_never_needs_a_lazy_shape_at_call_time():
    # `cast(Name, x)` evaluates Name when the method runs; module __getattr__ is not consulted for
    # a global lookup inside a function, so every cast target must be a string.
    import re

    source = "\n".join(f.read_text() for f in CLIENT_FILES)
    assert 'cast("_shapes.Vastu' in source
    loose = re.findall(r"cast\(\s*(?:Mapping\[str, )?((?:_shapes\.)?Vastu\w+)", source)
    assert loose == []


def test_names_the_package_root_re_exported_still_resolve_to_the_client_objects():
    out = _python(
        "import sys, vedika, vedika.client as c\n"
        "assert 'vedika._vastu_types' not in sys.modules\n"
        "names = vedika._LAZY_VASTU\n"
        "assert len(names) > 20 and all(n in dir(vedika) for n in names)\n"
        "assert all(getattr(vedika, n) is getattr(c, n) for n in names)\n"
        "from vedika import VastuDrawingSheetRequest, VastuWorkspaceRequest\n"
        "print(len(names))"
    )
    assert int(out) > 20


def test_every_annotation_names_a_shape_through_the_lazy_handle():
    # A bare `VastuX` in an annotation is a NameError when the hint is evaluated before the shapes
    # are built; `_shapes.VastuX` builds them. Code tokens only: docstrings and cast("...") targets
    # are strings and are never evaluated.
    import io
    import tokenize

    shapes = set(SHAPES) - {"VastuJsonValue"}  # defined without the shapes, in _lazy_shapes.py
    for module in CLIENT_FILES:
        source = module.read_text(encoding="utf-8")
        bare, last = [], ""
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.NAME and token.string in shapes and last != ".":
                bare.append((token.start[0], token.string))
            if token.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT):
                last = token.string
        assert bare == [], f"{module.name}: write these as _shapes.<name>: {bare[:5]}"


def test_the_changelog_states_the_run_time_differences_of_the_lazy_shapes():
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    # The lazy shapes shipped in 4.0.0; that entry keeps saying what changed.
    released = next(part for part in text.split("\n## [") if part.startswith("4.0.0]"))
    for phrase in ("get_type_hints", "vars(vedika.client)", "_shapes."):
        assert phrase in released, phrase
