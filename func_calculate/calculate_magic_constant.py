# functional_magic_square/calculation/calculate_magic_constant.py

def calculate_magic_constant(n):
    """
    This function takes a positive integer n, verifies it as such, 
    and then calculates and returns the magic constant for a magic square of order n.
    """
    if not isinstance(n, int) or n <= 2:
        raise ValueError("Input must be a positive integer, greater than 2")
    
    magic_constant = n * (n**2 + 1) // 2
    return magic_constant
