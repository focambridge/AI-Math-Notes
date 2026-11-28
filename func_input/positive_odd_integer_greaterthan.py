# functional_magic_square/io/positive_odd_integer.py

def positive_odd_integer_greaterthan(prompt, marker):
    """
    This function prompts the user for an odd integer greater than 2
    It returns a validation result object.
    """
    n = int(input(prompt))
    from func_validation.validate_greater_than import validate_greater_than
    result = validate_greater_than(n, marker);
    if result.is_success:
        from func_validation.validate_odd import validate_odd
        result = validate_odd(n);            
    return result;

    


    
        
