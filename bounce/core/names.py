"""Names from a plan (characters, faces, sounds) become file names. Only plain words are allowed, so "../something" or
"C:/something" in somebody else's plan.json can never reach a file outside this project."""
import re


def plain(name):
    if not re.fullmatch(r"[\w \-]+", str(name)):
        raise ValueError("bad name %r: only letters, numbers, spaces, - and _" % (name,))
    return str(name)
