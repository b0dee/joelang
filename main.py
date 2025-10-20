from sys import exit as sysexit
from sys import argv as args
from dataclasses import dataclass

@dataclass(frozen=True)
class FileInfo:
    file: str
    offset: int
    line: int

    def __repr__(self):
        return f"{self.file}:{self.line}:{self.offset}:"


@dataclass(frozen=True)
class Token:
    value: object
    fileInfo: FileInfo
    data: object | None = None
    
    def __repr__(self):
        return f"{self.value}{'(' + self.data + ')' if self.data else ''}"


TokenList = list[Token]


def TODO(message: str):
    print(f"TODO: {message}")
    sysexit(-1)


def ERROR(message: str, fileInfo: FileInfo | None = None):
    print(f"{fileInfo if fileInfo else ''}ERROR: {message}")
    sysexit(-1)


def lex_file(filename) -> TokenList:
    try:
        with open(args[1], "r") as fp:
            content = fp.read()
    except (FileNotFoundError, PermissionError) as err:
        ERROR(f"Unable to read input file {filename}:\n{err}")

    if len(content) == 0:
        ERROR(f"Empty input file provided. Please provide some code")

    tot = len(content)
    cur = 0
    line = 1
    line_cur = 1
    tokens: TokenList = []
    while cur < tot:
        char = content[cur]
        if char == "\n":
            line += 1
            line_cur = 1
            tokens.append(Token("NEWLINE", FileInfo(filename, line_cur, line)))
        if char.isspace():
            cur += 1
        elif char.isnumeric():
            fileInfo = FileInfo(filename, line, line_cur)
            num = char
            tok = "INT"
            cur += 1
            while cur < tot and content[cur].isnumeric() or content[cur] == ".":
                if content[cur] == ".":
                    tok = "FLOAT"
                num += content[cur]
                cur += 1
            tokens.append(Token(tok, fileInfo, num))
        elif char.isalpha():
            fileInfo = FileInfo(filename, line, line_cur)
            var = char
            cur += 1
            while cur < tot and content[cur].isalnum():
                var += content[cur]
                cur += 1
            tokens.append(Token("IDENT", fileInfo, var))
        elif char == "+":
            tokens.append(Token("PLUS", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "-":
            tokens.append(Token("MINUS", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "/":
            tokens.append(Token("FWDSLASH", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "\\":
            tokens.append(Token("BCKSLASH", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "*":
            tokens.append(Token("MULT", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "%":
            tokens.append(Token("MOD", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "(":
            tokens.append(Token("OPAREN", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == ")":
            tokens.append(Token("CPAREN", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "{":
            tokens.append(Token("OCURLY", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "}":
            tokens.append(Token("CCURLY", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "[":
            tokens.append(Token("OSQUARE", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "]":
            tokens.append(Token("CSQUARE", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "&":
            tokens.append(Token("AMPERSAND", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == ":":
            tokens.append(Token("COLON", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == ";":
            tokens.append(Token("SEMI", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "^":
            tokens.append(Token("CARAT", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == ",":
            tokens.append(Token("COMMA", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "=":
            tokens.append(Token("EQUAL", FileInfo(filename, line, line_cur)))
            cur += 1
        elif char == "#":
            while cur < tot and content[cur] != "\n":
                cur += 1
        # elif char == "$":
        #     tokens.append("DOLLAR")
        elif char == "'" or char == '"':
            fileInfo = FileInfo(filename, line, line_cur)
            quote = char
            cur += 1 # skip quote
            if cur == tot:
                ERROR("Unexpected end of input. String expected", fileInfo)
            string = content[cur]
            cur += 1 # skip 
            tok = "CHAR"
            while cur < tot and (content[cur] != quote and content[cur-1] != "\\"):
                string += content[cur]
                cur += 1
            cur += 1 # skip quote
            if len(string) > 1:
                tok = "STRING"
            tokens.append(Token(tok, fileInfo, string))
        else:
            ERROR(f"Unrecognised token: '{char}'", fileInfo)
    return tokens


@dataclass(frozen=True)
class Expr:
    pass


@dataclass(frozen=True)
class Statement:
    pass


@dataclass(frozen=True)
class Block:
    stmts: list[Statement]


@dataclass(frozen=True)
class DataType:
    value: object
    def __repr__(self):
        return f"{self.__name__}"

@dataclass(frozen=True)
class Integer(DataType):
    value: int


@dataclass(frozen=True)
class Float(DataType):
    value: float


@dataclass(frozen=True)
class String(DataType):
    value: str
    length: int


@dataclass(frozen=True)
class Undef(DataType):
    value: str = "UNDEFINED"


@dataclass(frozen=True)
class Identifier:
    name: str



@dataclass(frozen=True)
class Variable:
    name: str
    tipe: DataType
    value: object


@dataclass(frozen=True)
class FunCall:
    name: str
    args: list[Identifier | DataType]


@dataclass(frozen=True)
class FuncDef:
    name: str
    args: list[(Identifier, DataType)]
    body: Block
    ret: DataType


@dataclass(frozen=True)
class BinaryOp:
    left: Integer | Float
    op: str
    right: Integer | Float

endstmt = ["SEMI", "NEWLINE"]

def parse_prog(tokens: TokenList) -> Block:
    stmts: Block = []
    while tokens: 
        # Consume semi/newline
        while tokens and tokens[0].value in endstmt:
            tokens = tokens[1:]
        if not tokens:
            break
        tokens, statement = parse_stmt(tokens)
        stmts.append(statement)
    return stmts


def parse_stmt(tokens) -> (TokenList, Statement):
    if not tokens:
        ERROR("Unexpected end of input. No statement to parse")

    tok = tokens[0]
    if tok.value == "OCURLY":
        return parse_block(tokens)
    elif tok.value == "IDENT":
        tokens, ret = parse_ident(tokens)
    else:
        tokens, ret = parse_expr(tokens)
    if tokens and (tokens[0].value not in endstmt):
        ERROR(f"Expected end of statement but got {tokens[0].value}", tokens[1].fileInfo)

    return tokens, ret


def parse_block(tokens: TokenList) -> (TokenList, Block):
    tok = tokens[0]
    if tok.value != "OCURLY":
        ERROR("Expected '{' but got %s'" % tok.value, tok.fileInfo)

    tokens = tokens[1:]
    stmts: Block = []
    while True:
        # Consume semi/newline
        while tokens and tokens[0].value in endstmt:
            fileInfo = tokens[0].fileInfo
            tokens = tokens[1:]
        if not tokens or tokens[0].value == "CCURLY":
            break
        tokens, statement = parse_stmt(tokens)
        stmts.append(statement)
    if not tokens:
        ERROR("Unexpected end of file. Expected '}'", fileInfo)
    if tokens[0].value != "CCURLY":
        ERROR("Expected '}' but got %s" % tokens[0].value, fileInfo)


    return tokens[1:], Block(stmts)


def parse_assign(tokens: TokenList) -> (TokenList, Identifier):
    tok = tokens[0]  # ident
    name = tok.value
    tokens = tokens[2:]  # skip '='
    tokens, expr = parse_expr(tokens)
    if not tokens or tokens[0].value not in endstmt:
        ERROR(f"SyntaxError: Expected end of statement after assignment but got {tokens[0].value}", tok.fileInfo)
    return tokens, Variable(name, expr, type(expr))


def parse_type(tokens: TokenList) -> (TokenList, DataType):
    if tokens[0].value != "COLON":
        ERROR(f"Unexpected token {tokens[0].value} expected ':'")
    tokens = tokens[1:]
    return parse_factor(tokens)


def parse_def(tokens: TokenList) -> (TokenList, Variable):
    tok = tokens[0]
    name = tok.data
    tokens, tipe = parse_type(tokens[1:])
    return tokens, Variable(name, type(tipe), tipe)


def parse_funcall(tokens: TokenList) -> (TokenList, FunCall):
    tok = tokens[0]  # funcname
    tokens = tokens[2:]  # Skip oparen
    args: list[Expr] = []
    while tokens and tokens[0].value != "CPAREN":
        if tokens[0].value == "COMMA":
            tokens = tokens[1:]
        tokens, arg = parse_expr(tokens)
        args.append(arg)
    return tokens[1:], FunCall(tok.value, args)
    

def parse_funcdef(tokens: TokenList) -> (TokenList, FuncDef):
    tok = tokens[0]
    name = tok.data
    tokens = tokens[2:]  # Skip OPAREN
    expected_args: list[Tokens] = []
    while tokens and tokens and tokens[0].value != "CPAREN":
        cur = tokens[0]
        if cur.value == "COMMA":
            tokens = tokens[1:]
        tokens, arg = parse_def(tokens)
        expected_args.append(arg)
    tokens = tokens[1:]
    if not tokens:
        ERROR("Unexpected end of input, expected return type", tok.fileInfo)
    if tokens[0].value != "COLON":
        ERROR(f"Unexpected token '{tokens[0].value}' expected ':'", tokens[0].fileInfo)
    tokens, tipe = parse_type(tokens)
    if tokens[0].value not in endstmt:
        ERROR(f"Expected end of statement but got {tokens[0].value}", tokens[0].fileInfo)
    tokens, body = parse_block(tokens[1:])
    return tokens, FuncDef(name, expected_args, Block(body), tipe)

def parse_func(tokens: TokenList) -> (TokenList, Identifier):
    # peek ahead and check if function call or definition
    idx = 0
    toklen = len(tokens)
    while idx < toklen and tokens[idx].value != "CPAREN":
        idx += 1
    idx += 1 
    if idx > toklen:
        ERROR("Unexpected end of input.", tokens[inx-1].fileInfo)
    if tokens[idx].value == "COLON":
        return parse_funcdef(tokens)
    else:
        return parse_funcall(tokens)

def parse_ident(tokens: TokenList) -> (TokenList, Identifier):
    tok = tokens[0]
    if tok.value != "IDENT":
        ERROR(f"Expected identifier but got {tok.value}", tok.fileInfo)

    if tokens[1].value == "EQUAL":  # assignment
        return parse_assign(tokens)
    elif tokens[1].value == "OPAREN":  # funcall/funcdef
        return parse_func(tokens)
    else:
        ERROR(f"Unexpected input: {tokens[1].value}", tokens[1].fileInfo)


def parse_expr(tokens: TokenList) -> (TokenList, Block):
    tokens, left = parse_term(tokens)
    while tokens and tokens[0].value in ("PLUS", "MINUS"):
        op = tokens[0].value
        tokens = tokens[1:]
        tokens, right = parse_term(tokens)
        left = BinaryOp(left, op, right)

    return tokens, left


def parse_term(tokens: TokenList) -> (TokenList, Expr):
    tokens, left = parse_factor(tokens)
    while tokens and tokens[0].value in ("MULT", "FWDSLASH"):
        op = tokens[0].value
        tokens = tokens[1:]
        tokens, right = parse_factor(tokens)
        left = BinaryOp(left, op, right)

    return tokens, left


def parse_factor(tokens: TokenList) -> (TokenList, Expr):
    # Consume semi/newline
    while tokens and tokens[0].value in endstmt:
        fileInfo = tokens[0].fileInfo
        tokens = tokens[1:]
    
    if not tokens:
        ERROR("Unexpected end of input (parse_factor)", fileInfo)

    tok = tokens[0]
    tokens = tokens[1:]
    if tok.value == "INT":
        return tokens, Integer(tok.data)
    elif tok.value == "FLOAT":
        return tokens, Float(tok.data)
    elif tok.value == "STRING":
        return tokens, String(tok.data, len(tok.data))
    elif tok.value == "IDENT":
        if tokens[0].value == "OPAREN":
            return parse_funcall(tokens)
        else:
            if tok.data == "string":
                return tokens, String(tok.data, len(tok.data))
            elif tok.data == "int":
                return tokens, Integer(tok.data)
            elif tok.data == "float":
                return tokens, Float(tok.data)
            else:
                return tokens, Identifier(tok.data)
    elif tok.value == "OPAREN":
        tokens, expr = parse_expr(tokens)
        if not tokens:
            ERROR("Unexpected end of input expected ')'")
        if tokens[0].value != "CPAREN":
            ERROR(f"Expected ')' but got {tokens[0].value}", tokens[0].fileInfo)

        return tokens[1:], expr
    else:
        raise SyntaxError("You fucked it")
        ERROR(f"Unexpected token {tok.value}", tok.fileInfo)

def main() -> int:
    if len(args) == 1:
        ERROR("Please provide input file")
    tokens = lex_file(args[1])

    from pprint import pprint

    prog = parse_prog(tokens)
    pprint(prog)
    return 0

if __name__ == "__main__":
    main()



