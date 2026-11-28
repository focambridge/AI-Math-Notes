# func_validation/validate_odd.py

from .response import Response

def validate_odd(n):
    if n % 2 == 0:
        return Response(False, "Number must be odd")
    return Response(True, n)