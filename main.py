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
            # if result[-1]["type"] == "assignment":
            #     # Handle chained assignment like a = b = c
            #     result[-1]["value"] = {
            #         "type": "operator",
            #         "operator": v,
            #         "left": {
            #             "type": "identifier",
            #             "name": result[-1]["name"]
            #         },
            #         "right": None
            #     }
            # else:
            if result and result[-1]["type"] == "assignment" and result[-1]["value"] is None:
                result[-1]["value"] = {
                    "type": "operator",
                    "operator": v,
                    "left": {
                        "type": "identifier",
                        "name": result[-1]["name"]
                    },
                    "right": None
                }
                waiting = True
            elif result[-1]["type"] == "assignment" and result[-1]["value"]["type"] == "identifier":
                result[-1]["value"] = {
                    "type": "operator",
                    "operator": v,
                    "left": result[-1]["value"],
                    "right": None
                }
                waiting = True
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

        elif v == "CALL":
            result.append({
                "type": "call",
                "name": None,
                "args": []
            })
            waiting = True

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
                elif result[-1]["type"] == "call":
                    if result[-1]["name"] is None:
                        result[-1]["name"] = node["name"]
                    else:
                        result[-1]["args"].append(node)
                else:
                    result.append(node)
            else:
                result.append(node)

    return result[0] if len(result) == 1 else result

parsed = parse(group(last_step))

global variables, def_map, builtin, bf_output

variables = {

}

min_temp_space = 0

def emit_identifier(name):
    # literal integer stored as string or int
    if isinstance(name, int) or (isinstance(name, str) and name.isdigit()):
        return "+" * int(name)

    val = variables[name]

    if isinstance(val, int):
        return "+" * val

    in_var_space, pos = val

    if in_var_space:
        return ">" * pos
    else:
        return "+" * pos

def operator(node, target, chain=False):
    global bf_output

    if node["operator"] != "+":
        raise NotImplementedError("Only + implemented")

    left = node["left"]
    right = node["right"]

    code = ""

    # LEFT
    if left["type"] == "identifier":
        code += emit_identifier(left["name"])

    elif left["type"] == "operator":
        code += operator(left, target, chain=True)

    # move to temp cell
    code += ">"

    # RIGHT
    if right["type"] == "identifier":
        code += emit_identifier(right["name"])

    elif right["type"] == "operator":
        code += operator(right, target + 1, chain=True)

    # transfer right -> left
    code += """
[
    -
    <
    +
    >
]
"""

    # return pointer
    code += "<"

    if chain:
        return code

    return code

def funcdef(node, target=None):
    pass

def print_(node, target=None):
    pass

def assignment(node, target=None):
    global bf_output

    name = node["name"]
    value = node["value"]

    var_info = variables[name]

    in_var_space, pos = var_info

    code = ""

    if in_var_space:
        code += ">" * pos
    else:
        code += "+" * pos

    if value["type"] == "identifier":
        rval = variables[value["name"]]

        if isinstance(rval, int):
            code += "+" * rval
        else:
            in_rval_var_space, rval_pos = rval
            if in_rval_var_space:
                code += ">" * rval_pos
            else:
                code += "+" * rval_pos

    elif value["type"] == "operator":
        code += operator(value, target=pos)

    bf_output += code

def call_(node, target=None):
    # Handle function calls
    pass

def identifier_(node, target=None):
    # Identifiers at statement level are no-ops
    pass

def_map = {
    "operator": operator,
    "funcdef": funcdef,
    "assignment": assignment,
    "call": call_,
    "identifier": identifier_
}

builtin = {
    "print": print_
}


bf_output = []

def construct_var_space(variables_: list):
    # variables is a list of [{"name": str, "init_value": any, "edited": bool}]
    for i, var in enumerate(variables_):
        if var["edited"]:
            bf_output.append("+" * var["init_value"])
            variables[var["name"]] = [True, i] # True means in var space
            bf_output.append(">") # Move to next cell for next variable
        else:
            variables[var["name"]] = [False, var["init_value"]] # False means not in var space

def fetch_variables(parsed):
    print(parsed)
    variables_ = []
    if isinstance(parsed, dict):
        parsed = [parsed]
    for node in parsed:
        if isinstance(node, list):
            result = fetch_variables(node)
            if result:
                variables_.extend(result)
        else:
            if node["type"] == "assignment":
                if node["name"] not in [v["name"] for v in variables_]:
                    variables_.append({
                        "name": node["name"],
                        "init_value": 0,
                        "edited": True
                    })
                else:
                    idx = [i for i, v in enumerate(variables_) if v["name"] == node["name"]][0]
                    variables_[idx]["edited"] = True
    return variables_

def replace_funcs(parsed):
    funcs = builtin.copy()
    if isinstance(parsed, dict):
        parsed = [parsed]
    for i, node in enumerate(parsed):
        if isinstance(node, list):
            replace_funcs(node)
        else:
            print(node)
            if node["type"] == "funcdef":
                print('a')
                funcs[node["name"]] = node["body"]
            elif node["type"] == "call":
                print('b')
                if node["name"] in funcs:
                    parsed[i] = funcs[node["name"]]
                else:
                    raise Exception(f"Undefined function: {node['name']}")
    return parsed

def replace_strings(parsed):
    for i, node in enumerate(parsed):
        if isinstance(node, list):
            replace_strings(node)
        else:
            if node["type"] == "identifier" and node["name"].startswith('"') and node["name"].endswith('"'):
                # Replace string with a list of character codes
                parsed[i] = [{"type": "identifier", "value": ord(c)} for c in node["name"][1:-1]]
    return parsed

def intify_ints(parsed):
    for i, node in enumerate(parsed):
        if isinstance(node, list):
            intify_ints(node)
        else:
            if node["type"] == "identifier" and node["name"].isdigit():
                parsed[i] = {"type": "identifier", "value": int(node["name"])}
            if node["type"] == "operation":
                node["left"] = intify_ints(node["left"])
                node["right"] = intify_ints(node["right"])
    return parsed

def construct_bf(parsed, target=None):
    variables_ = fetch_variables(parsed)
    construct_var_space(variables_)
    parsed = replace_funcs(parsed)
    parsed = replace_strings(parsed)
    parsed = intify_ints(parsed)

    for node in parsed:
        if isinstance(node, list):
            construct_bf(node, target=target)
        elif isinstance(node, dict) and node.get("type") in def_map:
            def_map[node["type"]](node, target=target)

construct_bf(parsed)

print(''.join(bf_output))