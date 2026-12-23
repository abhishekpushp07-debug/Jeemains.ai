"""Phase 102: big cacheable JSON bodies (syllabus, Colleges index) are gzipped ONCE per ETag and reused, instead of being
recompressed by the GZip middleware on every request (it skips a response that already has Content-Encoding)."""
import gzip
from collections import OrderedDict

_Z: "OrderedDict[str, bytes]" = OrderedDict()


def gz(etag: str, body: bytes) -> bytes:
    z = _Z.get(etag)
    if z is None:
        z = gzip.compress(body, compresslevel=6)
        _Z[etag] = z
        while len(_Z) > 64:
            _Z.popitem(last=False)
    return z


def wants_gzip(accept_encoding) -> bool:
    return bool(accept_encoding) and "gzip" in accept_encoding
