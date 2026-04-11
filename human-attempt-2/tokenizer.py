def tokenize(source):
    tokens = []
    curr_token = ""
    i = 0

    solos = "(){}[];+-*/\""
    doubles = {"==", "!=", "<=", ">=", "&&", "||"}

    while i < len(source):
        v = source[i]

        # Check 2-char operators
        if i + 1 < len(source):
            pair = source[i:i+2]
            if pair in doubles:
                if curr_token:
                    tokens.append(curr_token)
                    curr_token = ""
                tokens.append(pair)
                i += 2
                continue

        if v in solos or v in "=<>!&|":
            if curr_token:
                tokens.append(curr_token)
                curr_token = ""
            tokens.append(v)

        elif v.isspace():
            if curr_token:
                tokens.append(curr_token)
                curr_token = ""

        else:
            curr_token += v

        i += 1

    if curr_token:
        tokens.append(curr_token)

    return tokens

def typeify(tokens):
    typed = []
    in_string = False
    for v in tokens:
        if v == '"':
            in_string = not in_string
            if in_string:
                typed.append({"type": "string", "value": ""})
        elif in_string:
            typed[-1]["value"] += v
        elif v.isdigit():
            typed.append({"type": "int", "name": v})
        elif v in ("+", "-", "*", "/"):
            typed.append({"type": "operator", "operation": v})
        elif v in ("==", "!=", "<", ">", "<=", ">=", "&&", "||"):
            typed.append({"type": "condition", "conditioner": v})
        else:
            typed.append({"type": "identifier", "name": v})
    return typed

if __name__ == "__main__":
    import sys
    source = sys.argv[1] if len(sys.argv) > 1 else input("Enter source code: ")
    tokens = tokenize(source)
    typed_tokens = typeify(tokens)
    print(typed_tokens)