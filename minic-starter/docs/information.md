# __main__.py

## import
```python
from .errors import MiniCError
from .lexer import tokenize
from .parser import parse
from .sexp import sexp
```
we import all the main functionalities from each section<br>

## checking the command

```python
def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in ("tokens", "parse"):
        print("usage: python3 -m minic (tokens|parse) FILE", file=sys.stderr)
        return 2
```
argv is the list of words you typed after **python3 -m. For python3 -m** minic parse test.mc it's:<br>

ex:-<br>
```
argv = ["…/minic", "parse", "test.mc"]
          [0]        [1]      [2]
```
So this checks two things: 
- that there are exactly 3 words
-  that the middle one is tokens or parse. 

If not, it prints how to use it and gives back 2, which means *you typed the command wrong*.<br>

## reading the file

```python
    mode, path = argv[1], argv[2]
    with open(path, encoding="utf-8") as f:
        src = f.read()
```
- sets mode to "parse"
- path to "test.mc"
Then it opens the file and reads the whole thing into one string, src<br>
**This is the string your lexer walks through with i.**<br>

## doing the work

```python
    try:
        tokens = tokenize(src)
        if mode == "tokens":
            for t in tokens:
                print(f"{t.line} {t.kind} {t.text}".rstrip())
        else:
            print(sexp(parse(tokens)))
```

- always runs lexer first: tokens = tokenize(src).
- In **tokens mode** it prints each token as line kind text, **like 1 ID x**. The **.rstrip()** removes the **space left at the end of the EOF line, because EOF's text is empty**
- In **parse mode** it passes the tokens to your parser, *then passes the tree to sexp, then prints the result. Read sexp(parse(tokens)) from the inside out*

## catching errors

```python
    except MiniCError as e:
        print(e)
        return 1
    return 0
```
prints the error <br>
- 1 If everything went fine
- it gives back 0 for an error

# run_tests.py

```c
def norm_tokens(text):
```

**norm_tokens**, for token tests, keeps only lines that aren't empty, and cuts off spaces at the end of each line. So blank lines and trailing spaces in .tokens files don't matter<br> 
but spaces inside a line do: <br>
ex:-<br>
```c
x = 1 ; 1 ID x 
```
must have single spaces.<br>

```c
def norm_ast(text):
```
**norm_ast**, for tree tests:<br>
turns any run of spaces, tabs or newlines into one space<br>
*removes spaces right after (*
*removes spaces right before )*

So (  + 1   2 ) and (+ 1 2) count as the same as (+1 2)<br>

(+1 2) is different, because the space between items is needed<br>

That's the answer to your spacing question: spacing next to brackets doesn't matter, and neither do extra spaces or line breaks. A space between two items does.<br>

## run_case

Run your program with a 10-second limit. If your code gets stuck in an infinite loop, you get "timed out" instead of the harness hanging forever.

```python
    try:
        proc = subprocess.run(cmd + [mode, str(src)], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return False, "timed out after 10 seconds (an infinite loop?)"
    except FileNotFoundError as e:
        return False, f"could not run the command: {e}"
```

what *run_case* does<br>

```python
def run_case(cmd, mode, src, expected_text):
```
so basically.. it 'runs' my program checks the 'output' with the respective .tokens file.. checks if they match and the return number beign 1 or 0 <br>

**main** function terminology<br>

Think of main() as a teacher marking a stack of exam papers:

1. Pick up the stack. That's the tests/mine folder.
2. Take each paper, one at a time. That's each .mc file.
3. Find its answer key. That's the .tokens or .ast file with the 4.4.same name. No answer key? Skip that paper.
4. Mark it. That's **run_case()**: run your program and compare its output with the key.
5. Tick or cross, and keep count. That's passed and failed.
Write the score at the end. That's "0 of 1 passed".

# lexer.py

## keywords

```python
KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}
```

used to decide whether a word is a keyword or a name<br>

## The Token class

```python
@dataclass
class Token:
    kind: str
    text: str
    line: int
```
ex:-<br>
```python
Token("ID", "count", 1)     
```

in <br>
```python
def tokenize(src: str) -> list[Token]:
```
when it comes to finding keywords and variables

```python
lexeme = src[start:end]
token_kind = KEYWORDS.get(lexeme, "ID")
tokens.append(Token(token_kind, lexeme, line))
```

*lexeme* : the word we extracted to be evaluated from the code<br>
*token_kind* : we go over the dictonary and try to find <br>

finally we append the token to the *tokens* objects list by
```python
tokens.append(Token(token_kind, lexeme, line))
```

# parser.py

**self.peek()**: looks at the next token without taking it.<br>
> self.peek().kind is its kind, like "INT" or "EOF".

**self.expect("LPAREN")**: takes the next token, but only if it's a LPAREN.
> Otherwise it raises an error.
> It gives back the token, so self.expect("ID").text gets you the name.

peek looks at the front of the queue, and expect takes the front one, but only if it's the kind you asked for.<br>

at the bottom we have
```python
def program(self):
```

*program* is the defualt even for an empty list<br>
we append items to it as *funcs*<br>

**recursive descent**: turn each grammar rule into a function by reading it left to right<br>


somthing related to this<br>
```
function = type   ID   "("   [ params ]   ")"   block ;
           ↓      ↓     ↓        ↓          ↓      ↓
         call  expect expect  (later)    expect   call
```
**type_()** The rule is *type = "int" | "bool" | "void"* That's a choice, so peek and check:

Peek at the next token.<br>
- If its kind is *"INT", "BOOL" or "VOID"*: take it 
- (self.pos += 1 moves past one token), and return its text 
>such as "void".
- Otherwise, raise MiniCError(that token's line, "expected a type")

type = "int" | "bool" | "void". A | means a choice, and in code a choice becomes peek, then decide:

peek looks at the next token without taking it<br>
- if it's one of the allowed kinds, take it (self.pos += 1) and return it
- else, it's a syntax error

**block**<br>

Line & What it means
```python
self.expect("LBRACE")
```	
- "The next token must be {. Take it." 
- If it isn't {, expect raises the error for you.

```python
self.expect("RBRACE")
```	
- "Now the next token must be }. Take it."
```python
return ("block",)	
```
- "Give back a block node with no children." 
- The comma makes it a tuple of one item.

ex:-

### 1.lexer makes this list
```
pos:     0        1        2         3         4         5         6
       [VOID]   [ID]   [LPAREN]  [RPAREN]  [LBRACE]  [RBRACE]   [EOF]
       void     main      (         )         {         }
```

**pos** starts at 0<br>

### 2.program()

- peek at pos zero.. its void and != EOF so go in
- call for **function**

### 3.function()

1. **t = self.type_()** : calls peek function peeks VOID is a type It moves on and returns "void".
> this also increment pos so now we are at pos = 1

2. **name = self.expect("ID").text** : the token is ID, so it's taken; .text is "main"
> this also increment pos so now we are at pos = 2

3. **self.expect("LPAREN")** : the token is (, so it's taken 
> this also increment pos so now we are at pos = 3

4. **self.expect("RPAREN")** : the token is ), so it's taken 
> this also increment pos so now we are at pos = 4

5. **body = self.block()**

### block()

basically checks for the **{ }** then returns **("block",)**

### after everything is done how return works

**back in function()**
```python
body = ("block",)     # block's answer arrived
return ("func", "void", "main", ("params",), ("block",))
```

**back in program()**
```python
funcs = [("func", "void", "main", ("params",), ("block",))]
return ("program", ("func", "void", "main", ("params",), ("block",)))
```

### sexp.py

It puts brackets around each tuple, from the inside out:
```
("block",)          → (block)
("params",)         → (params)
("func", …)         → (func void main (params) (block))
("program", …)      → (program (func void main (params) (block)))
```
> [!IMPORTANT]
>  The above is a code made to only make parse_02 and parse_01 pass

## modified : function()

for **int add(int a, int b) {}** in parse_03.mc<br>
the parser & the lexer should make<br>
**(program (func int add (params (param int a) (param int b)) (block)))** as in parse_03.ast<br>

the token queue for *int add(int a, int b) {}*
```
pos:   0     1      2      3     4      5      6     7      8      9      10     11
     [INT] [ID]  [LPAR] [INT]  [ID]  [COMMA] [INT]  [ID]  [RPAR] [LBRC] [RBRC] [EOF]
      int   add    (     int    a      ,      int    b      )      {      }
```

return_type = self.type_() : reads *int*<br>
name = self.expect("ID").text : reads *add*<br>
self.expect("LPAREN") : takes *(* <br>
params = ["params"] : starts the list with *params*<br>
if self.peek().kind != "RPAREN" : this condition checks wethere there are no paprameters if there are not.. it would just say ")" then just return but if the token is not a ")" we prepare ourselves to accept parameters<br>
params.append(self.param()) : we append the first parameter which is *("param","int","a")* this is done by calling param()<br>
while self.peek().kind == "COMMA" : if there is a comma .. next parameter by doing..<br>
self.pos += 1<br>
keep appending parameters by calling param until there are no more commas <br>
self.expect("RPAREN") : is ran after all the parameters are appended which accepts the last closing bracket<br>
body = self.block() : since the '{}' is still empty up to this point we read it as it is<br>
finally **return**

```python
("func", "int", "add",
    ("params", ("param","int","a"), ("param","int","b")),
    ("block",))
```
