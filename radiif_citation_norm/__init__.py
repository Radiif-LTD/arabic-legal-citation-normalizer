"""Parse and normalize article citations in Arabic legal text (Saudi and Egyptian styles)."""
from .ordinals import ordinal_to_int, int_to_ordinal
from .parser import normalize, extract_citations, jurisdiction_hint, compare

__all__ = ["ordinal_to_int", "int_to_ordinal", "normalize", "extract_citations", "jurisdiction_hint", "compare"]
__version__ = "0.1.0"
