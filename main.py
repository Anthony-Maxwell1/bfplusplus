import sys
args = sys.argv[1:] # Args

if len(args) < 1:
    print("Usage: python bfplusplus.py <input_file>")
    sys.exit(1)

with open(args[0], 'r') as f:
    code = f.read() + "\n"

parsed = [ # A list of items

]

# Parser
curr_keyword = ""
for v in code:
    if v == " " or v == "\n":
        parsed.append(curr_keyword.strip())
        curr_keyword = ""
        if v == "\n":
            parsed.append("\n")
    curr_keyword += v

last_step = parsed
parsed = []

def clean(parsed: list):
    cleaned = []
    seen = set()

    for v in parsed:
        # Keep structured nodes
        if isinstance(v, dict):
            cleaned.append(v)

        # Keep only unique stray values (optional)
        elif isinstance(v, str):
            if v not in seen:
                seen.add(v)
                cleaned.append(v)

    return cleaned


def parse(code: list):
    parsed = []
    unknown = set()
    upto = 0

    for i, v in enumerate(code):
        if i < upto:
            continue

        if v == "=":
            end = code.index("\n", i) if "\n" in code[i+1:] else len(code)

            node = {
                "type": "assign",
                "name": code[i-1],
                "value": parse(code[i+1:end])
            }

            parsed.append(node)
            upto = end

            # Remove resolved variable from unknowns
            unknown.discard(i - 1)

        elif v in ["+", "-", "*", "/"]:
            left = code[i - 1]
            if i > 1 and code[i - 2] in ["+", "-", "*", "/"]:
                left = parsed[-1]  # Use the last parsed node as left operand
            right = code[i + 1]
            if i + 2 < len(code) and code[i + 2] in ["+", "-", "*", "/"]:
                right = parse(code[i + 1:code.index("\n", i + 1)])  # Parse the right side for nested operations

            node = {
                "type": "operation",
                "operator": v,
                "left": left,
                "right": right
            }

            parsed.append(node)
            upto = i + 2  # skip right operand
            if i + 2 < len(code) and code[i + 2] in ["+", "-", "*", "/"]:
                upto = code.index("\n", i + 1)  # skip entire right side if it's an operation

            # These are no longer unknown
            unknown.discard(i - 1)
            unknown.discard(i + 1)

        elif v not in ["=", "+", "-", "*", "/", "\n"]:
            unknown.add(i)
            parsed.append(v)

    # Final cleanup: remove strays that were never resolved
    result = []
    for i, v in enumerate(parsed):
        if isinstance(v, dict):
            result.append(v)
        elif isinstance(v, str):
            # Only keep if still truly unknown (not part of any structure)
            if i in unknown:
                continue  # drop stray
            result.append(v)

    return clean(result)

parsed = parse(last_step)

print(parsed)