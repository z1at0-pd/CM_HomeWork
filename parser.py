from typing import Any, Dict, List
from lexer import Token
from errors import UCLSyntaxError, UCLSemanticError


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.consts: Dict[str, Any] = {}

    # ---------- helpers ----------

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def take(self) -> Token:
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def expect(self, kind: str, value: str | None = None) -> Token:
        t = self.peek()
        if t.kind != kind:
            raise UCLSyntaxError(
                f"ожидался {kind}, получено {t.kind}",
                t.line, t.col
            )
        if value is not None and t.value != value:
            raise UCLSyntaxError(
                f"ожидалось '{value}', получено '{t.value}'",
                t.line, t.col
            )
        return self.take()

    # ---------- program ----------

    def parse(self) -> Any:
        while self.peek().kind == "KW" and self.peek().value == "var":
            self.parse_var()

        result = self.parse_value()
        self.expect("EOF")
        return result

    # ---------- var ----------

    def parse_var(self):
        self.expect("KW", "var")
        name = self.expect("NAME").value
        self.expect("EQUAL")
        value = self.parse_value()
        self.consts[name] = value

    # ---------- values ----------

    def parse_value(self) -> Any:
        t = self.peek()

        if t.kind == "NUMBER":
            return int(self.take().value[2:], 2)

        if t.kind == "STRING":
            return self.take().value

        if t.kind == "NAME":
            name = self.take().value
            if name not in self.consts:
                raise UCLSemanticError(
                    f"неизвестная константа '{name}'",
                    t.line, t.col
                )
            return self.consts[name]

        if t.kind == "LBRACE":
            return self.parse_array()

        if t.kind == "KW" and t.value == "dict":
            return self.parse_dict()

        if t.kind == "CARET":
            return self.parse_const_expr()

        raise UCLSyntaxError("ожидалось значение", t.line, t.col)

    # ---------- array ----------

    def parse_array(self) -> List[Any]:
        self.expect("LBRACE")
        items = []

        if self.peek().kind != "RBRACE":
            items.append(self.parse_value())
            while self.peek().kind == "DOT":
                self.take()
                items.append(self.parse_value())

        self.expect("RBRACE")
        return items

    # ---------- dict ----------

    def parse_dict(self) -> Dict[str, Any]:
        self.expect("KW", "dict")
        self.expect("LPAREN")
        result = {}

        if self.peek().kind != "RPAREN":
            while True:
                key = self.expect("NAME").value
                self.expect("EQUAL")
                result[key] = self.parse_value()

                if self.peek().kind == "COMMA":
                    self.take()
                else:
                    break

        self.expect("RPAREN")
        return result

    # ---------- const expr ----------

    def parse_const_expr(self) -> Any:
        self.expect("CARET")
        self.expect("LBRACKET")
        value = self.parse_expr()
        self.expect("RBRACKET")
        return value

    # expr := term ( + term )*
    def parse_expr(self) -> Any:
        left = self.parse_term()

        while self.peek().kind == "PLUS":
            self.take()
            right = self.parse_term()

            if not isinstance(left, int) or not isinstance(right, int):
                raise UCLSemanticError(
                    "операция '+' допустима только для чисел",
                    self.peek().line,
                    self.peek().col
                )

            left += right

        return left

    # term := NUMBER | NAME | func_call
    def parse_term(self) -> Any:
        t = self.peek()

        if t.kind == "NUMBER":
            return int(self.take().value[2:], 2)

        if t.kind == "NAME":
            # function call?
            if self.tokens[self.pos + 1].kind == "LPAREN":
                return self.parse_func_call()

            name = self.take().value
            if name not in self.consts:
                raise UCLSemanticError(
                    f"неизвестная константа '{name}'",
                    t.line, t.col
                )
            return self.consts[name]

        raise UCLSyntaxError("ожидалось выражение", t.line, t.col)

    # ---------- functions ----------

    def parse_func_call(self) -> Any:
        name_token = self.expect("NAME")
        func = name_token.value
        self.expect("LPAREN")

        args = []
        if self.peek().kind != "RPAREN":
            args.append(self.parse_expr())
            while self.peek().kind == "COMMA":
                self.take()
                args.append(self.parse_expr())

        self.expect("RPAREN")

        if func == "max":
            if not args or not all(isinstance(a, int) for a in args):
                raise UCLSemanticError(
                    "max() принимает только числа",
                    name_token.line,
                    name_token.col
                )
            return max(args)

        if func == "ord":
            if len(args) != 1 or not isinstance(args[0], str) or len(args[0]) != 1:
                raise UCLSemanticError(
                    "ord() принимает одну строку длины 1",
                    name_token.line,
                    name_token.col
                )
            return ord(args[0])

        raise UCLSemanticError(
            f"неизвестная функция '{func}'",
            name_token.line,
            name_token.col
        )
