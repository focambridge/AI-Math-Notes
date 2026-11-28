# functional_magic_square/calculation/calculate_number_series.py

def calculate_number_series(n):
    """
    This function takes a positive integer n 
    then calculates and returns the magic constant for a magic square of order n.
    """    
    series=list(range(1, n + 1))
    return series