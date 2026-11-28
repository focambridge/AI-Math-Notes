# functional_magic_square/calculation/calculate_magic_square.py

def calculate_magic_square(numbers):
    """
    Create a magic square using the Siamese method (only works for odd n).
    :param numbers: A list of numbers to fill the magic square.
    :return: A 2D list representing the magic square.
    """
    import math
    n = int(math.sqrt(len(numbers)))
    magic_square = [[0] * n for _ in range(n)]
    num = 1
    i, j = 0, n // 2
    for number in numbers:
        magic_square[i][j] = number
        num += 1
        new_i, new_j = (i - 1) % n, (j + 1) % n       
        if magic_square[new_i][new_j] != 0:
            i += 1
        else:
            i, j = new_i, new_j
    return magic_square
