"""Ellipix package."""

import os as _os

# The product's own server: the cloud account, the release channel (/indir). One constant for every Python app; it
# moves to the Ellipix domain once that is bought (getrotahq.com runs until 21 Oct 2027).
SERVER = "https://beta.getrotahq.com"

# ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for _k, _v in list(_os.environ.items()):
    if _k.startswith("ROTAHQ_"):
        _os.environ.setdefault("ELLIPIX_" + _k[len("ROTAHQ_") :], _v)


def dot_path(home: "_os.PathLike[str] | str", *rel: str) -> str:
    """<home>/.ellipix/<rel>; a file or folder an install from before the rename keeps in <home>/.rotahq is used where
    it is (never moved: agent settings and the person's own status line point into that folder)."""
    now, old = _os.path.join(home, ".ellipix", *rel), _os.path.join(home, ".rotahq", *rel)
    return now if _os.path.exists(now) or not _os.path.exists(old) else old
