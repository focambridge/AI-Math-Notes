# func_validation/validate_positive.py

from .response import Response

def validate_positive(n):
    if n < 0:
        return Response(False, "Number must be positive")
    return Response(True, n)

