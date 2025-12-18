def validate_int(P: str) -> bool:
    return P.isdigit() or P == ''

def validate_phone(P: str) -> bool:
    addition_symbols = ['+', '-', '(', ')', ' ']
    p: str
    for s in addition_symbols:
        p = P.replace(s, '')
    return validate_int(p) and (len(p) <= 10)

def validate_code(P: str) -> bool:
    return validate_int(P) and (len(P) <= 6)

def validate_float(P: str) -> bool:
    P = P.replace(',', '.')
    ps = P.split('.')
    if len(ps) > 2: return False
    elif len(ps) == 2: return validate_int(ps[0]) and validate_int(ps[1])
    else: return validate_int(ps[0])

