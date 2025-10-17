from sys import exit as sysexit
from dataclasses import dataclass
from typing import (
    Literal,
	Tuple,
    List,
	Protocol,
	Union,
	Dict,
	Optional,
)
import argparse

IS_DEBUG = False


def LOG(message: str, *args, **kwargs) -> None:
    print(message, *args, **kwargs) 


def ERROR(message: str, *args, **kwargs) -> None:
    LOG(message, *args, **kwargs)
    sysexit(-1)

def DEBUG(message: str, *arsg, **kwargs) -> None:
    global IS_DEBUG
    if IS_DEBUG:
        LOG(message, *args, **kwargs)


def TODO(message: str, *args, **kwargs) -> Exception:
    print(message, *args, **kwargs)
    sysexit(-1)


TOK_NUMBER  = "TOK_NUMBER"
TOK_DIV     = "TOK_DIV"
TOK_MOD     = "TOK_MOD"
TOK_PLUS    = "TOK_PLUS"
TOK_MINUS   = "TOK_MINUS"
TOK_MULT    = "TOK_MULT"
TOK_OPAREN  = "TOK_OPAREN"
TOK_CPAREN  = "TOK_CPAREN"
TOK_IDENT   = "TOK_IDENT"
TOK_SEMI    = "TOK_SEMI"
TOK_COLON   = "TOK_COLON"
TOK_SQUOTE  = "TOK_SQUOTE"
TOK_DQUOTE  = "TOK_DQUOTE"
TOK_OCURLY  = "TOK_OCURLY"
TOK_CCURLY  = "TOK_CCURLY"
TOK_OSQUARE = "TOK_OSQUARE"
TOK_CSQUARE = "TOK_CSQUARE"
TOK_SLIT    = "TOK_SLIT"
TOK_CLIT    = "TOK_CLIT"
TOK_EQUAL   = "TOK_EQUAL"
TOK_COMMA   = "TOK_COMMA"


@dataclass(frozen=True)
class FileInfo:
    filename: str
    index: int
    line: int
    line_index: int

    def __repr__(self):
        return f"{self.filename}:{self.line}:{self.line_index}"



@dataclass(frozen=True)
class Token:
    tipe: str
    value: str
    fileInfo: FileInfo


def tokenize(source: str, filename: str) -> list[str]:
    tokens: list[Token] = []
    index = 0
    line = 1
    line_index = 1
    while index < len(source):
        fileInfo: FileInfo = FileInfo(filename, index, line, line_index)
        char = source[index]
        if char == "\n":  # Check for newline first so we can track line number for reporting
            line += 1
            index += 1
            line_index += index - line_index  # track the index at newline to work out pos in line for reporting
            continue
        elif char.isspace():
            index += 1
            continue
        elif char.isdigit():
            num = char
            index += 1
            while index < len(source) and source[index].isdigit():
                num += source[index]
                index += 1
            tokens.append(Token(TOK_NUMBER, num, fileInfo))
            continue
        elif char.isalpha():
            ident = char
            index += 1
            while index < len(source) and (source[index].isalnum() or source[index] == "_" or source[index] == "-"):
                ident += source[index]
                index += 1
            tokens.append(Token(TOK_IDENT, ident, fileInfo))
        elif char == "+":
            tokens.append(Token(TOK_PLUS, "+", fileInfo))
            index += 1
        elif char == "-":
            tokens.append(Token(TOK_MINUS, "-", fileInfo))
            index += 1
        elif char == "*":
            tokens.append(Token(TOK_MULT, "*", fileInfo))
            index += 1
        elif char == "/":
            tokens.append(Token(TOK_DIV, "/", fileInfo))
            index += 1
        elif char == "%":
            tokens.append(Token(TOK_MOD, "%", fileInfo))
            index += 1
        elif char == "(":
            tokens.append(Token(TOK_OPAREN, "(", fileInfo))
            index += 1
        elif char == ")":
            tokens.append(Token(TOK_CPAREN, ")", fileInfo))
            index += 1
        elif char == "{":
            tokens.append(Token(TOK_OCURLY, "{", fileInfo))
            index += 1
        elif char == "}":
            tokens.append(Token(TOK_CCURLY, "}", fileInfo))
            index += 1
        elif char == "[":
            tokens.append(Token(TOK_OSQUARE, "[", fileInfo))
            index += 1
        elif char == "]":
            tokens.append(Token(TOK_CSQUARE, "]", fileInfo))
            index += 1
        elif char == "=":
            tokens.append(Token(TOK_EQUAL, "=", fileInfo))
            index += 1
        elif char == ";":
            tokens.append(Token(TOK_SEMI, ";", fileInfo))
            index += 1
        elif char == ":":
            tokens.append(Token(TOK_COLON, ":", fileInfo))
            index += 1
        elif char == "#":
            while index < len(source) and source[index] != "\n":
                index += 1
            continue
        elif char == ",":
            tokens.append(Token(TOK_COMMA, ",", fileInfo))
            index += 1
        elif char == "'":
            index += 1
            if index == len(source):
                ERROR(f"{fileInfo}: SyntaxError: Expected character literal but got end of file.")
            tokens.append(Token(TOK_CLIT, source[index], fileInfo))
            index += 1  # value
            if index + 1 == len(source):
                ERROR(f"{fileInfo}: SyntaxError: Expected closing single quote to character literal but got end of file.")
            index += 1  # closing `'`
        elif char == "\"":
            index += 1
            slit = ""
            while index < len(source):
                cur = source[index]
                if cur == "\"" and (source[index-1] != "\\" and source[index-2] != "\\"):
                    break
                slit += cur
                index += 1
            tokens.append(Token(TOK_SLIT, slit, fileInfo))
            index += 1
        else:
            ERROR(f"{fileInfo}: SyntaxError: Unkown character '{char}'.")
    
    if len(tokens) == 0:
        print(f"{FileInfo(filename, 1, 1, 1)}: Unexpected end of file")
        print("Try the below program to get started")
        example = "TODO - Write example..."
        print(example)
        sysexit(-1)
    return tokens


@dataclass(frozen=True)
class Type:
    name: str


IntType    = Type("int")
FloatType  = Type("float")
StringType = Type("string")
CharType   = Type("char")
BoolType   = Type("bool")
UndefType  = Type("undefined")



class Expr:
    pass


@dataclass(frozen=True)
class Variable:
    value: object

@dataclass(frozen=True)
class Integer(Variable):
    value: int


@dataclass(frozen=True)
class StringLit(Variable):
    value: str


@dataclass(frozen=True)
class CharLit(Variable):
    value: str


@dataclass(frozen=True)
class VariableRef:
    name: str
    tipe: Type
    fileInfo: FileInfo


@dataclass(frozen=True)
class BinaryOp:
    left: Expr
    op: str
    right: Expr


@dataclass(frozen=True)
class Stmt:
    pass


@dataclass(frozen=True)
class Assignment:
    name: str
    expr: Expr
    fileInfo: FileInfo


@dataclass(frozen=True)
class Block:
    stmts: List[Stmt]


@dataclass(frozen=True)
class FuncRef:
    name: str
    args: List[Expr]
    body: List[Stmt]
    tipe: Type
    fileInfo: FileInfo


@dataclass(frozen=True)
class FunCall:
    funcref: FuncRef
    args: List[Expr]
    fileInfo: FileInfo

@dataclass
class Environment:
    variables: Dict[str, Variable]
    functions: Dict[str, FuncRef]
    parent: Optional['Environment'] = None


def get_var(env: Environment, name: str, fileInfo: FileInfo) -> Variable:
    if name in env.variables:
        return env.variables[name]
    elif env.parent:
        return get_var(env.parent, name)
    else:
        return NameError(f"ERROR: Variable {name} not found in environment. {fileInfo}")


def set_var(env: Environment, name: str, var: object) -> Environment:
    if env.variables and name in env.variables and not isinstance(var, type(env.variables[name])):
        fileInfo = var.fileInfo
        orig = env.variables[name]
        orig_type = type(orig).__name__
        new_type = type(var).__name__
        ERROR(f"{fileInfo}: ERROR: Redefining variable '{name}' type ({orig_type}) to {new_type} originally defined here {orig.fileInfo}")


    new_vars = env.variables.copy()
    new_vars[name] = var
    return Environment(new_vars, env.parent)


@dataclass(frozen=True)
class Ident(Expr):
    name: str

    
TokenList = list[Token]


def parse_program(tokens: TokenList) -> Tuple[TokenList, Block]:
    stmts: List[stmt] = []
    while tokens:
        tokens, stmt = parse_stmt(tokens)
        stmts.append(stmt)
    return tokens, Block(stmts)

def parse_stmt(tokens: TokenList) -> Tuple[TokenList, Stmt]:
    if tokens[0].tipe == TOK_OCURLY:
        return parse_block(tokens)
    elif tokens[0].tipe == TOK_IDENT:
        return parse_ident(tokens)
    else:
        tokens, expr = parse_expr(tokens)
        if not tokens or tokens[0].tipe != TOK_SEMI:
            ERROR(f"{tokens[0].fileInfo}: SyntaxError: Expected ';' after assignment.")
        return tokens[1:], expr


def parse_block(tokens: TokenList) -> Tuple[TokenList, Block]:
    if tokens[0].tipe != TOK_OCURLY:
        ERROR("%s: Expected '{' but got '%s'." % (tokens[0].fileInfo, tokens[0].value))

    tokens = tokens[1:]
    stmts: List[Stmt] = []
    index = 0
    while tokens and tokens[0].tipe != TOK_CCURLY:
        tokens, stmt = parse_stmt(tokens)
        stmts.append(stmt)
    if not tokens:
        ERROR("%s: Expected '}' but got '%s'." % (tokens[0].fileInfo, tokens[0].value))
    return tokens[1:], Block(stmts)



def parse_expr(tokens: TokenList) -> Tuple[TokenList, Expr]:
    tokens, left = parse_term(tokens)
    while tokens and tokens[0].tipe in (TOK_PLUS, TOK_MINUS):
        op = tokens[0].tipe
        tokens = tokens[1:]
        tokens, right = parse_term(tokens)
        left = BinaryOp(left, op, right)
    return tokens, left


def parse_term(tokens: TokenList) -> Tuple[TokenList, Expr]:
    tokens, left = parse_factor(tokens)
    while tokens and tokens[0].tipe in (TOK_MULT, TOK_DIV):
        op = tokens[0].tipe
        tokens = tokens[1:]
        tokens, right = parse_factor(tokens, evn)
        left = BinaryOp(left, op, right)
    return tokens, left


def parse_factor(tokens: TokenList) -> Tuple[TokenList, Expr]:
    if not tokens:
        raise SyntaxError("ERROR: Unexpected end of input")
    tok = tokens[0]
    tokens = tokens[1:]
    if tok.tipe == TOK_NUMBER:
        return tokens, Integer(int(tok.value))
    elif tok.tipe == TOK_IDENT:
        # var = get_var(env, tok.value, tok.fileInfo)
        # return tokens, var
        return tokens, VariableRef(tok.value, UndefType, tok.fileInfo)
    elif tok.tipe == TOK_SLIT:
        return tokens, StringLit(tok.value)
    elif tok.tipe == TOK_CLIT:
        return tokens, CharLit(tok.value)
    elif tok.tipe == TOK_OPAREN:
        tokens, expr = parse_expr(tokens)
        if not tokens:
            ERROR("{TOK_OPAREN}: SyntaxError: Unexpected end of input when parsing")
        
        next_tok = tokens[0]
        if next_tok.tipe != TOK_CPAREN:
            raise SyntaxError(f"ERROR: Expected ')' but got {next_tok.value}'. {next_tok.fileInfo}'")
        return tokens[1:], expr
    else:
        ERROR(f"{tok.fileInfo}: SyntaxError: Unexpected token {tok.tipe}.")


def parse_assign(tokens: TokenList) -> Tuple[TokenList, Assignment]:
    tok = tokens[0]
    tokens = tokens[1:]
    name = tok.value
    before = tokens
    tokens = tokens[1:]  # skip '='
    tokens, expr = parse_expr(tokens)
    if not tokens or tokens[0].tipe != TOK_SEMI:
        ERROR(f"{before[0].fileInfo}: SyntaxError: Expected ';' after assignment.")
    return tokens[1:], Assignment(name, expr, tokens[0].fileInfo)


def parse_def(tokens: TokenList) -> Tuple[TokenList, VariableRef]:
    index = 0
    tok = tokens[index]
    index += 1  # Skip ident
    if index > len(tokens):
        ERROR(f"{tok.fileInfo}: Unexpected end of file. Expected type definition")
    if tokens[index].tipe != TOK_COLON:
        ERROR(f"{tok.fileInfo}: Expected colon to define type but got {tokens[index].tipe} '{tokens[index].value}'")
    index += 1  # skip colon
    if index > len(tokens):
        ERROR(f"{tok.fileInfo}: Unexpected end of file. Expected type definition or closing paren")
    tipe = tokens[index].value
    index += 1
    if tipe == "int":
        return tokens[index:], VariableRef(tok.value, IntType, tok.fileInfo)
    if tipe == "float":
        return tokens[index:], VariableRef(tok.value, FloatType, tok.fileInfo)
    if tipe == "char":
        return tokens[index:], VariableRef(tok.value, CharType, tok.fileInfo)
    if tipe == "string":
        return tokens[index:], VariableRef(tok.value, StringType, tok.fileInfo)
    if tipe == "bool":
        return tokens[index:], VariableRef(tok.value, BoolType, tok.fileInfo)
    else:
        ERROR(f"Unknown type {tipe}")


def parse_ident(tokens: TokenList) -> Tuple[TokenList, object]:
    # Assignment
    if tokens[0].tipe != TOK_IDENT:
        ERROR(f"{tokens[0].fileInfo}: Expected identifier but got {tokens[0].tipe} '{tokens[0].value}'")
    if len(tokens) > 1 and tokens[1].tipe == TOK_EQUAL:
        return parse_assign(tokens)
    # Function (call or def)
    elif len(tokens) > 1 and tokens[1].tipe == TOK_OPAREN:
        name = tokens[0].value
        func_fileinfo = tokens[0].fileInfo
        check_index = 2  # Skip OPAREN
        # Check if we're defining or calling
        while check_index < len(tokens) and tokens[check_index].tipe != TOK_CPAREN:
            check_index += 1
        if check_index + 1 > len(tokens):
            ERROR(f"{tokens[0].fileInfo}: Unexpected end of input. Expected semi colon or colon.")

        check_index += 1  # Skip CPAREN
        if tokens[check_index].tipe == TOK_COLON:
            tokens = tokens[2:]
            expected_args: List[Tokens] = []
            while tokens and tokens[0].tipe != TOK_CPAREN:
                current = tokens[0]
                if current.tipe == TOK_COMMA:
                    tokens = tokens[1:]
                tokens, arg = parse_def(tokens)
                expected_args.append(arg)
            tokens = tokens[1:] # Skip CPAREN
            if not tokens:
                ERROR(f"{tokens[0].fileInfo}: Unexpected end of input. Please provide function return value like: myfun(arg: type): rettype ...")
            if tokens[0].tipe != TOK_COLON:
                ERROR(f"{tokens[0].fileInfo}: Expected return type but got {tokens[0].tipe} '{tokens[0].value}'. Please provide function return value like: myfun(arg: type): rettype ...")

            tokens = tokens[1:]
            if not tokens:
                ERROR(f"{tokens[0].fileInfo}: Unexpected end of input. Please finish writing function {name}")
            if tokens[0].tipe != TOK_IDENT:
                ERROR(f"{tokens[0].fileInfo}: Expected identifier but got {tokens[0].tipe} '{tokens[0].value}'")
            tipe = tokens[0].value
            tokens = tokens[1:]
            if not tokens:
                ERROR(f"{tokens[0].fileInfo}: Unexpected end of input. Please provide function block")
            if tokens[0].tipe != TOK_OCURLY:
                ERROR(f"{tokens[0].fileInfo}: Unxpected token {tokens[0].tipe}'{tokens[0].value}'. Please provide function block enclosed in curly braces")

            tokens, body = parse_block(tokens[0:])
            return tokens[0:], FuncRef(name, expected_args, body, tipe, func_fileinfo)
        else:
            # Function call
            index = 2  # Skip OPAREN
            args: List[Tokens] = []
            while index < len(tokens) and tokens[index].tipe != TOK_CPAREN:
                current = tokens[index]
                if current.tipe == TOK_COMMA:
                    index += 1
                tokens, arg = parse_def(tokens[index:])
                args.append(arg)
            index += 1  # skip CPAREN
            if index >= len(tokens):
                ERROR(f"{tokens[index].fileInfo}: Unexpected end of input. Expected ';'")
            if tokens[index+1] != TOK_SEMI:
                ERROR(f"{tokens[index+1].fileInfo}: Unexpected token '{tokens[index+1].value}'. Expected ';'")

            index += 1  # Skip semi
            return tokens[index:], FunCall(name, args)
    else:
        ERROR(f"{tokens[index].fileInfo}: Unexpected input {tokens[0].value}")



def peek(tokens: TokenList, index: int) -> Token | None: 
    TODO("peek")


def consume(tokens: TokenList, expected: str | None = None) -> Token:
    TODO("consume")



def eval_expr(expr: Expr, env: Environment) -> Variable:
    if isinstance(expr, Integer):
        return expr
    elif isinstance(expr, VariableRef):
        var = get_var(env, expr.name, expr.fileInfo)
        return var
    elif isinstance(expr, StringLit):
        return expr
    elif isinstance(expr, CharLit):
        return expr
    elif isinstance(expr, BinaryOp):
        left = eval_expr(expr.left, env)
        right = eval_expr(expr.right, env)
        if not isinstance(right, type(left)):
            ERROR(f"{type(right).__name__}: TypeError: Cannot operate on {type(left_type).__name__}")
        if expr.op == TOK_PLUS:
            return Integer(left.value + right.value)
        elif expr.op == TOK_MINUS: 
            return Integer(left.value - right.value)
        elif expr.op == TOK_MULT: 
            return Integer(left.value * right.value)
        elif expr.op == TOK_DIV: 
            return Integer(left.value // right.value)
        else:
            raise ValueError(f"ERROR: Unkown operator {expr.op}.")
    else:
        ERROR(f"{expr!r}: TypeError: Unknown expression type")


def run_stmt(stmt: Stmt, env: Environment) -> Environment:
    if isinstance(stmt, Assignment):
        value = eval_expr(stmt.expr, env)
        return set_var(env, stmt.name, value)
    elif isinstance(stmt, FuncRef):
        func = stmt
        if func.name in env.functions:
            ERROR(f"{func.fileInfo}")
    elif isinstance(stmt, Block):
        inner_env = Environment({}, env)
        for istmt in stmt.stmts:
            inner_env = run_stmt(s, inner_env)
        return env
    elif isinstance(stmt, Expr):
        eval_expr(stmt, env)
        return env
    else:
        ERROR(f"{stmt.fileInfo}: TypeError: Unknown statment type")


def main() -> int:
    parser = argparse.ArgumentParser("opty")
    parser.add_argument("-i", type=str, dest="input")
    parser.add_argument("-o", type=str, dest="output")
    parser.add_argument("-d", action="store_true", dest="debug", default=False)
    parser.add_argument("-r", action="store_true", dest="run", default=False)
    args = parser.parse_args()

    global DEBUG
    DEBUG = args.debug

    if not args.input:
        ERROR("Please specify input file with '-i' flag")

    with open(args.input, "r") as fp:
        try:
            content = fp.read()
        except Exception as err:
            print(f"Error reading file '{args.input}': {err}")

    tokens = tokenize(content, args.input)
    env = Environment({}, {})
    _, program = parse_program(tokens)
    for stmt in program.stmts:
        env = run_stmt(stmt, env)
    from pprint import pprint
    pprint(env)


    return 0


if __name__ == "__main__":
    main()
