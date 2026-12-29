from importlib.util import find_spec

from .currency import clean_currency
from .dates import clean_date
from .geography import Location, validate_location
from .names import clean_name
from .phone import clean_phone
from .report import Report

__all__ = [
    "Location",
    "Report",
    "clean_currency",
    "clean_date",
    "clean_name",
    "clean_phone",
    "validate_location",
]


if find_spec("pandas") is not None:
    from .duplicates import duplicates as duplicates
    from .missing import completeness as completeness
    from .missing import handle_missing as handle_missing
    from .missing import missing_mask as missing_mask
    from .tables import audit as audit
    from .tables import clean as clean

    __all__ += [
        "audit",
        "clean",
        "completeness",
        "duplicates",
        "handle_missing",
        "missing_mask",
    ]
