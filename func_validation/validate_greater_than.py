# func_validation/validate_greater_than.py

from .response import Response

def validate_greater_than(n, m):
    if n <= m:
        return Response(False, f"Amount must be greater than {m}")
    return Response(True, n)