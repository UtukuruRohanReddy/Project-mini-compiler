from time import perf_counter

from flask import Flask, jsonify, render_template, request

from compiler.ast_nodes import _serialize
from compiler.ir_generator import generate
from compiler.lexer import LexicalError, tokenize
from compiler.parser import ParseError, parse
from compiler.runtime import PyLiteRuntimeError, Runtime
from compiler.semantic import SemanticAnalyzer, SemanticError


app = Flask(__name__)


def error_payload(phase, error):
    return {
        "phase": phase,
        "message": str(error),
        "line": getattr(error, "line", None),
        "column": getattr(error, "column", None),
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/compile")
def compile_code():
    started = perf_counter()
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("code"), str):
        return jsonify(
            {
                "tokens": [],
                "ast": None,
                "symbol_table": [],
                "tac": [],
                "output": [],
                "execution_time_ms": round((perf_counter() - started) * 1000, 3),
                "error": {
                    "phase": "Request",
                    "message": "JSON body must contain a string 'code' field",
                    "line": None,
                    "column": None,
                },
            }
        ), 400

    code = payload["code"]
    result = {
        "tokens": [],
        "ast": None,
        "symbol_table": [],
        "tac": [],
        "output": [],
        "execution_time_ms": 0,
        "error": None,
    }

    try:
        tokens = tokenize(code)
        result["tokens"] = [token.to_dict() for token in tokens]
    except LexicalError as error:
        result["error"] = error_payload("Lexical Analysis", error)
        result["execution_time_ms"] = round((perf_counter() - started) * 1000, 3)
        return jsonify(result)

    try:
        ast = parse(tokens)
        result["ast"] = ast.to_dict()
    except ParseError as error:
        result["error"] = error_payload("Syntax Analysis", error)
        result["execution_time_ms"] = round((perf_counter() - started) * 1000, 3)
        return jsonify(result)

    try:
        analyzer = SemanticAnalyzer()
        result["symbol_table"] = analyzer.analyze(ast)
    except SemanticError as error:
        result["error"] = error_payload("Semantic Analysis", error)
        result["execution_time_ms"] = round((perf_counter() - started) * 1000, 3)
        return jsonify(result)

    try:
        result["tac"] = generate(ast)
    except Exception as error:
        result["error"] = error_payload("IR Generation", error)
        result["execution_time_ms"] = round((perf_counter() - started) * 1000, 3)
        return jsonify(result)

    try:
        runtime = Runtime(max_loop_iterations=10000)
        result["output"] = runtime.execute(ast)
    except PyLiteRuntimeError as error:
        result["output"] = runtime.output
        result["error"] = error_payload("Runtime", error)

    result["execution_time_ms"] = round((perf_counter() - started) * 1000, 3)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
