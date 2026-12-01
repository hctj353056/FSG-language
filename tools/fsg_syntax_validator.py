#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FSG syntax constraint validator (experimental grammar profile).

This tool validates syntax only. It does not execute FSG programs or infer
semantics that are still marked exploratory in docs/语法探索样例-01.md.
Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

GRAMMAR_VERSION = "exploration-01"

TOKEN_RE = re.compile(
    r"(?P<SPACE>[ \t\r]+)|(?P<NEWLINE>\n)|(?P<COMMENT>//[^\n]*)|"
    r"(?P<STRING>'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")|"
    r"(?P<CHINESE_STRING>“[^”]*”)|"
    r"(?P<ARROW>->)|(?P<EQ>==|!=|<=|>=)|"
    r"(?P<NUMBER>\d+(?:\.\d+)?)|"
    r"(?P<IDENT>[A-Za-z_\u0080-\uffff][A-Za-z0-9_\u0080-\uffff]*)|"
    r"(?P<SYMBOL>[:;,().{}\[\]|~<>+*/%!=])"
)


@dataclass
class Token:
    kind: str
    value: str
    line: int
    column: int


@dataclass
class Diagnostic:
    severity: str
    code: str
    message: str
    line: int
    column: int


class LexError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(message)
        self.line, self.column = line, column


class Lexer:
    def tokenize(self, source: str) -> list[Token]:
        out: list[Token] = []
        pos, line, col = 0, 1, 1
        while pos < len(source):
            m = TOKEN_RE.match(source, pos)
            if not m:
                raise LexError(f"无法识别字符 {source[pos]!r}", line, col)
            kind, value = m.lastgroup, m.group()
            if kind not in {"SPACE", "COMMENT"}:
                if kind != "NEWLINE":
                    out.append(Token(kind, value, line, col))
            pos += len(value)
            if kind == "NEWLINE":
                line, col = line + 1, 1
            else:
                col += len(value)
        out.append(Token("EOF", "", line, col))
        return out


class Parser:
    """Recognizes only structures whose surface form is sufficiently explicit.

    General expression bodies are balanced and preserved as opaque token spans.
    Their internal semantics are intentionally not validated yet.
    """
    def __init__(self, tokens: list[Token]):
        self.ts, self.i = tokens, 0
        self.diagnostics: list[Diagnostic] = []
        self.nodes: list[dict] = []

    @property
    def t(self) -> Token:
        return self.ts[self.i]

    def take(self) -> Token:
        t = self.t
        self.i += 1
        return t

    def accept(self, value: str) -> Token | None:
        if self.t.value == value:
            return self.take()
        return None

    def expect(self, value: str) -> Token:
        if self.t.value != value:
            self.error("E_EXPECTED", f"此处应为 {value!r}，实际为 {self.t.value!r}", self.t)
            raise ParseAbort
        return self.take()

    def error(self, code: str, message: str, token: Token):
        self.diagnostics.append(Diagnostic("error", code, message, token.line, token.column))

    def warning(self, code: str, message: str, token: Token):
        self.diagnostics.append(Diagnostic("warning", code, message, token.line, token.column))

    def recover(self):
        while self.t.kind != "EOF" and self.t.value != ";":
            self.take()
        self.accept(";")

    def parse(self) -> dict:
        while self.t.kind != "EOF":
            start = self.i
            try:
                self.parse_statement()
            except ParseAbort:
                self.recover()
            if self.i == start:  # defensive progress guarantee
                self.take()
        return {"grammar_version": GRAMMAR_VERSION, "nodes": self.nodes,
                "diagnostics": [asdict(x) for x in self.diagnostics]}

    def parse_statement(self):
        if self.t.value == "声明":
            self.parse_type_declaration()
        elif self.looks_like_mapping():
            self.parse_mapping()
        elif self.looks_like_signature():
            self.parse_signature()
        elif self.looks_like_function_definition():
            self.parse_function_definition()
        else:
            self.parse_opaque_statement()

    def looks_like_mapping(self) -> bool:
        depth, j = 0, self.i
        while j < len(self.ts):
            v = self.ts[j].value
            if v == "(":
                depth += 1
            elif v == ")":
                depth -= 1
            elif v == "|" and depth == 0:
                # Mapping separator: | qualified.rule -> target-signature.
                k = j + 1
                if k < len(self.ts) and self.ts[k].kind == "IDENT":
                    k += 1
                    while (k + 1 < len(self.ts) and self.ts[k].value == "."
                           and self.ts[k + 1].kind == "IDENT"):
                        k += 2
                    if k < len(self.ts) and self.ts[k].value == "->":
                        return True
            elif v == ";" and depth == 0:
                return False
            elif self.ts[j].kind == "EOF":
                return False
            j += 1
        return False

    def looks_like_signature(self) -> bool:
        j = self.i
        if self.ts[j].kind != "IDENT":
            return False
        j += 1
        if j < len(self.ts) and self.ts[j].value == ":":
            return True
        return False

    def looks_like_function_definition(self) -> bool:
        return (self.t.kind == "IDENT" and self.i + 1 < len(self.ts)
                and self.ts[self.i + 1].value == "(")

    def parse_qualified_name(self) -> str:
        if self.t.kind != "IDENT":
            self.expect("标识符")
        parts = [self.take().value]
        while self.accept("."):
            if self.t.kind != "IDENT":
                self.expect("点号后的标识符")
            parts.append(self.take().value)
        return ".".join(parts)

    def parse_type(self) -> str:
        if self.t.kind == "CHINESE_STRING":
            return self.take().value
        return self.parse_qualified_name()

    def parse_parameters(self, typed: bool) -> list[dict]:
        self.expect("(")
        params = []
        if self.accept(")"):
            return params
        while True:
            if self.t.kind != "IDENT":
                self.expect("参数名")
            name = self.take().value
            typ = None
            if self.accept(":"):
                typ = self.parse_type()
            elif typed:
                self.error("E_PARAM_TYPE", f"参数 {name!r} 缺少类型标注 ': 类型'", self.t)
                raise ParseAbort
            params.append({"name": name, "type": typ})
            if self.accept(")"):
                break
            self.expect(",")
        return params

    def pipe_starts_mapping_rule(self) -> bool:
        """Distinguish a mapping delimiter from a union return type.

        A pipe is the mapping delimiter only when the qualified name after it
        is followed by the mapping arrow. Otherwise it remains a union-type pipe.
        """
        if self.t.value != "|":
            return False
        j = self.i + 1
        if j >= len(self.ts) or self.ts[j].kind != "IDENT":
            return False
        j += 1
        while j + 1 < len(self.ts) and self.ts[j].value == "." and self.ts[j + 1].kind == "IDENT":
            j += 2
        return j < len(self.ts) and self.ts[j].value == "->"

    def parse_signature_core(self, stop_at_mapping: bool = False) -> dict:
        name = self.parse_qualified_name()
        params = self.parse_parameters(typed=True)
        self.expect("->")
        returns = [self.parse_type()]
        while self.t.value == "|" and not (stop_at_mapping and self.pipe_starts_mapping_rule()):
            self.take()
            returns.append(self.parse_type())
        return {"name": name, "parameters": params, "returns": returns}

    def parse_signature(self):
        start = self.t
        saved = self.i
        self.parse_qualified_name()
        self.expect(":")
        self.i = saved  # parse the complete qualified signature uniformly
        sig = self.parse_signature_core()
        self.expect(";")
        self.nodes.append({"kind": "function_signature", **sig, "line": start.line})

    def parse_mapping(self):
        start = self.t
        left = self.parse_signature_core(stop_at_mapping=True)
        self.expect("|")
        rule = self.parse_qualified_name()
        self.expect("->")
        right = self.parse_signature_core()
        self.expect(";")
        self.nodes.append({"kind": "signature_mapping", "source": left,
                           "rule": rule, "target": right, "line": start.line})
        self.warning("W_MAPPING_EXPERIMENTAL",
                     "映射语法已按当前候选结构解析；规则契约与方向语义尚未冻结", start)

    def parse_type_declaration(self):
        start = self.take()
        if self.t.value == "异常类":
            self.take()
            if self.t.kind != "CHINESE_STRING":
                self.expect("异常类名称（中文引号字符串）")
            name = self.take().value
            fields = self.parse_parameters(typed=True) if self.t.value == "(" else []
            self.expect(";")
            self.nodes.append({"kind": "exception_declaration", "name": name,
                               "fields": fields, "line": start.line})
            return
        if self.t.kind != "IDENT":
            self.expect("类型名称")
        name = self.take().value
        fields = self.parse_parameters(typed=True)
        self.expect(";")
        self.nodes.append({"kind": "type_declaration", "name": name,
                           "fields": fields, "line": start.line})

    def parse_function_definition(self):
        start = self.t
        name = self.parse_qualified_name()
        params = self.parse_parameters(typed=False)
        self.expect("=")
        body = self.consume_statement_body()
        self.nodes.append({"kind": "function_definition", "name": name,
                           "parameters": params, "body_token_count": body,
                           "line": start.line})
        self.warning("W_BODY_OPAQUE",
                     "函数体仅检查边界与括号平衡，表达式/分支内部语法尚未完整验证", start)

    def consume_statement_body(self) -> int:
        depth = []
        count = 0
        pairs = {")": "(", "]": "[", "}": "{"}
        while self.t.kind != "EOF":
            if self.t.value == ";" and not depth:
                self.take()
                return count
            tok = self.take()
            count += 1
            if tok.value in "([{":
                depth.append(tok.value)
            elif tok.value in ")]}":
                if not depth or depth[-1] != pairs[tok.value]:
                    self.error("E_BRACKET", f"括号 {tok.value!r} 不匹配", tok)
                    raise ParseAbort
                depth.pop()
        if depth:
            self.error("E_UNCLOSED", f"未闭合的括号 {depth[-1]!r}", self.t)
        else:
            self.warning("W_MISSING_SEMICOLON", "语句在文件结束前没有分号", self.t)
        return count

    def parse_opaque_statement(self):
        start = self.t
        count = self.consume_statement_body()
        self.nodes.append({"kind": "opaque_statement", "token_count": count,
                           "line": start.line})
        self.warning("W_UNSUPPORTED_FORM",
                     "该语句未纳入当前验证子集；仅检查终止符与括号，不判定其完整语法", start)


class ParseAbort(Exception):
    pass


def validate(source: str) -> dict:
    try:
        tokens = Lexer().tokenize(source)
    except LexError as exc:
        return {"grammar_version": GRAMMAR_VERSION, "nodes": [],
                "diagnostics": [asdict(Diagnostic("error", "E_LEX", str(exc),
                                                  exc.line, exc.column))]}
    return Parser(tokens).parse()


def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate FSG exploratory syntax")
    ap.add_argument("file", help="FSG source file")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = ap.parse_args(argv)
    path = Path(args.file)
    result = validate(path.read_text(encoding="utf-8"))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        errors = [d for d in result["diagnostics"] if d["severity"] == "error"]
        warnings = [d for d in result["diagnostics"] if d["severity"] == "warning"]
        print(f"FSG syntax profile: {result['grammar_version']}")
        print(f"Nodes: {len(result['nodes'])}; errors: {len(errors)}; warnings: {len(warnings)}")
        for d in result["diagnostics"]:
            print(f"{d['severity'].upper()} {d['code']} [L{d['line']}:C{d['column']}]: {d['message']}")
        if not errors:
            print("No syntax errors found in the supported subset.")
    return 1 if any(d["severity"] == "error" for d in result["diagnostics"]) else 0


if __name__ == "__main__":
    sys.exit(main())
