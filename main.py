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
parsed = []
curr_keyword = ""
in_string = False

for v in code:
    if in_string:
        curr_keyword += v
        if v == '"':
            # End of string
            parsed.append(curr_keyword)
            curr_keyword = ""
            in_string = False
        continue

    if v == '"':
        # Start of string
        if curr_keyword.strip():
            parsed.append(curr_keyword.strip())
        curr_keyword = '"'
        in_string = True
        continue

    if v == " " or v == "\n":
        if curr_keyword.strip():
            parsed.append(curr_keyword.strip())
        curr_keyword = ""

        if v == "\n":
            parsed.append("\n")
        continue

    curr_keyword += v

# Flush remaining token
if curr_keyword.strip():
    parsed.append(curr_keyword.strip())

last_step = parsed
parsed = []

def group(lst):
    result = [[]]
    infunc = False
    func_buffer = []

    for v in lst:
        if infunc:
            if v == "END":
                # push completed function body as a grouped list
                result[-1].append(func_buffer)
                func_buffer = []
                infunc = False
            else:
                func_buffer.append(v)
            continue

        if v == "DO":
            infunc = True
            result[-1].append("DO")
            continue

        if v not in ["+", "-", "*", "/", "=", "\n"]:
            result[-1].append(v)
        else:
            result.append(v)
            result.append([])

    result = [r for r in result if r != []]

    # operator grouping (unchanged)
    i = 1
    while i < len(result) - 1:
        if result[i] in ["+", "-", "*", "/"]:
            grouped = [result[i - 1], result[i], result[i + 1]]
            result[i - 1:i + 2] = [grouped]
            i = max(i - 2, 1)
        else:
            i += 2

    return result

def parse(lst):
    result = []
    waiting = False
    funcbody = False

    for v in lst:
        if isinstance(v, list):
            # print(v)
            node = parse(v)
            # print(node)

            # print(node)

            if waiting:
                if result[-1]["type"] == "operator":
                    result[-1]["right"] = node
                    waiting = False
                    # print("a")
                elif result[-1]["type"] == "assignment" and result[-1]["value"] is None:
                    result[-1]["value"] = node
                    waiting = False
                    # print("b")
                elif result[-1]["type"] == "assignment" and result[-1]["value"]["type"] == "operator" and result[-1]["value"]["right"] is None:
                    result[-1]["value"]["right"] = node
                    waiting = False
                    # print("b")
                elif result[-1]["type"] == "funcdef":
                #     if result[-1]["name"] is None:
                #         result[-1]["name"] = node["name"] if node["type"] == "identifier" else None
                #     elif node["name"] == "DO":
                #         funcbody = True
                    if funcbody:
                        result[-1]["body"] = node
                        funcbody = False
                #     else:
                #         result[-1]["params"].append(node)
            else:
                result.append(node)
        elif v == "=":
            left = result.pop() if result else None
            result.append({
                "type": "assignment",
                "name": left["name"] if left else None,
                "value": None
            })
            waiting = True
        elif v in ["+", "-", "*", "/"]:
            if result[-1]["type"] == "assignment":
                # Handle chained assignment like a = b = c
                result[-1]["value"] = {
                    "type": "operator",
                    "operator": v,
                    "left": {
                        "type": "identifier",
                        "name": result[-1]["name"]
                    },
                    "right": None
                }
            else:
                left = result.pop() if result else None
                result.append({
                    "type": "operator",
                    "operator": v,
                    "left": left,
                    "right": None
                })
            waiting = True
        # elif v.startswith('"') and v.endswith('"'):
        #     result.append({
        #         "type": "string",
        #         "value": v[1:-1]
        #     })
        elif v == "DEF":
            result.append({
                "type": "funcdef",
                "name": None,
                "params": [],
                "body": None
            })
            waiting = True
        elif v == "\n":
            continue

        else:
            node = {
                "type": "identifier",
                "name": v
            }
            # print(node)
            # print("a")
            # print(v)
            # print(waiting)
            if waiting:
                # print("b")
                # print(node)
                if result[-1]["type"] == "assignment" and result[-1]["value"] is None:
                    result[-1]["value"] = node
                    waiting = False
                    # print("b")
                elif result[-1]["type"] == "assignment" and result[-1]["value"]["type"] == "operator" and result[-1]["value"]["right"] is None:
                    result[-1]["value"]["right"] = node
                    waiting = False
                    # print("b")
                elif result[-1]["type"] == "assignment":
                    result[-1]["value"] = node
                    print("b")
                    waiting = False
                elif result[-1]["type"] == "funcdef":
                    if result[-1]["name"] is None:
                        result[-1]["name"] = node["name"]
                    elif node["name"] == "DO":
                        funcbody = True
                    elif node["name"] == "END":
                        funcbody = False
                    else:
                        result[-1]["params"].append(node)
                else:
                    result.append(node)
            else:
                result.append(node)

    return result[0] if len(result) == 1 else result

parsed = parse(group(last_step))

print(parsed)