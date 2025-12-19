import sys
from lexer import tokenize
from parser import Parser
from toml_writer import emit_toml
from errors import UCLSyntaxError, UCLSemanticError

def main():
    src = sys.stdin.read()
    try:
        tokens = tokenize(src)
        ast = Parser(tokens).parse()
        print(emit_toml(ast))
    except (UCLSyntaxError, UCLSemanticError) as e:
        print(e, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
