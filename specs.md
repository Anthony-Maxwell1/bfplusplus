## Beginning a file
The file must start with a single line that says BEGIN.
## Keyword Delimiters
Spaces. Everything must be split by spaces.
E.g.
`hello = "world"` is valid, while `hello="world"` is not.

## Importing other files
In the BEGIN statement, followed by a space, you can put files that are in the same directory next to each other, seperated by a comma.

## Operators
BF++ does not support Order of operations. It will go left to right, so keep that into account.

- "+" - Addition
- "-" - Subtraction
- "*" - Multiplication
- "/" - Division

## Functions

DEF {name} {args seperated by spaces} DO
{code}
END