"""An offline control for deterministic, equally weighted scientific summaries."""
from copy import deepcopy
from fractions import Fraction
from itertools import permutations
from math import isfinite


def check_equal_weight(candidate, records, expected, *, atol=1e-9):
    """Check the six orders of exactly three records against a known target.

    candidate takes a list and returns a real scalar (built-in int or float).
    Supply a separately derived exact expected value. Each trial gets a fresh
    copy. Only use functions you trust: this directly calls Python code.
    """
    records = list(records)
    if len(records) != 3:
        raise ValueError("This demonstration requires exactly three records.")
    if not isfinite(atol) or atol < 0:
        raise ValueError("Choose a finite, nonnegative absolute tolerance.")
    target = Fraction(expected)
    if not isfinite(float(target)):
        raise ValueError("The reference must be finite.")
    results = []
    for order in permutations(range(3)):
        inputs = [records[i] for i in order]
        result = dict(order=list(order), inputs=deepcopy(inputs),
                      expected=float(target), tolerance=float(atol))
        try:
            value = candidate(deepcopy(inputs))
        except Exception as exc:
            result.update(status="error", reason=type(exc).__name__)
        else:
            if type(value) not in (int, float) or (type(value) is float and not isfinite(value)):
                result.update(status="invalid", reason="Expected a finite scalar")
            else:
                passes = abs(Fraction(value) - target) <= Fraction(str(atol))
                result.update(status="pass" if passes else "mismatch", observed=value)
        results.append(result)
    return results
