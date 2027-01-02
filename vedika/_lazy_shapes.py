"""The generated Vastu shapes, built when the first one is read, so ``import vedika`` stays light."""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List, Union

# Any JSON value. It names itself, and typing.get_type_hints looks that name up in the file of the
# method it reads, so it stands here, where both the shapes and the client can import it.
VastuJsonValue = Union[str, int, float, bool, None, List["VastuJsonValue"], Dict[str, "VastuJsonValue"]]

if TYPE_CHECKING:
    # Static checkers see every shape; at run time they load on first use.
    from . import _vastu_types as _shapes
else:

    class _LazyShapes:
        """What `_shapes` is at run time: `_shapes.VastuX` builds the shapes when it is first read.

        Every annotation in the client names a shape as `_shapes.VastuX`, so evaluating a hint
        (typing.get_type_hints, inspect.signature(eval_str=True)) finds `_shapes` in the namespace
        of the method's own file and gets the real class, with no shape used first. A bare `VastuX`
        would raise NameError there.
        """

        def __getattr__(self, name):
            if not name.startswith("__"):
                from . import _vastu_types

                shapes = _vastu_types.exported()
                if name in shapes:
                    return shapes[name]
            raise AttributeError(f"module 'vedika._vastu_types' has no attribute {name!r}")

    _shapes = _LazyShapes()
