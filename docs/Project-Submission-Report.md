# PyLite Mini Compiler

## Project Submission Report

- **Live application:** [https://pylite-mini-compiler.onrender.com](https://pylite-mini-compiler.onrender.com)
- **Source repository:** [UtukuruRohanReddy/Project-mini-compiler](https://github.com/UtukuruRohanReddy/Project-mini-compiler)
- **Deployment:** Render web service, `pylite-mini-compiler` Blueprint

## 1. Project Title and Group Members

**Project title:** PyLite Mini Compiler and Runtime Execution Engine

| Group member | Enrollment number |
|---|---:|
| U. Rohan Reddy | 2402320145 |
| K. Tharun | 2402320148 |
| M. Harish Reddy | 2402320150 |
| V. Bhupathi Sai | 2402320146 |

## 2. Problem Statement

Compiler concepts are often taught as separate theoretical phases. Learners need a small, interactive environment where they can write a program in a defined language and observe how source text is tokenized, parsed, checked, translated into intermediate code, and executed. The project addresses this need with a web-based compiler for PyLite, a small custom language, and reports phase-specific errors with source locations.

## 3. Objectives

- Implement a regex-based lexer that reports token locations.
- Parse PyLite using a recursive-descent parser and build a structured AST.
- Perform static type checking, symbol lookup, scope handling, and initialization checks.
- Generate three-address code with temporaries and control-flow labels.
- Execute validated AST programs and capture `print` output.
- Prevent runaway loops with an iteration limit.
- Provide a browser IDE that presents source code, output, tokens, AST, symbols, and TAC.
- Deploy the project on Render and provide an accessible live demonstration.

## 4. Introduction and Project Overview

PyLite is a deliberately small, C-like language. It includes `int`, `float`, `bool`, and `string` variables; assignments; arithmetic, comparison, and logical expressions; `if`/`else`; `while`; `print`; and single-line `//` comments. Newlines terminate simple statements, so semicolons are optional, while existing semicolon-terminated programs remain valid.

The user edits source code in the browser and submits it to the Flask endpoint `POST /api/compile`. The backend processes it through five stages: lexical analysis, syntax analysis, semantic analysis, TAC generation, and AST interpretation. The API returns JSON containing phase results, captured output, elapsed time, and an error object if a phase fails. The frontend displays these results in tabs.

The compiler implementation is Python 3. The web application uses Flask, and the Render deployment runs through Gunicorn.

## 5. Software and Hardware Requirements

### Software

- Python 3 (the implementation was exercised with Python 3.10.11).
- Flask 3.x, specified in `requirements.txt`.
- Gunicorn 22.x–23.x for the Render production server.
- A modern browser with JavaScript enabled.
- Git for source versioning; Render Blueprint deployment configuration is in `render.yaml`.

### Hardware

The project is a small Flask application and does not require specialized hardware. A general-purpose computer capable of running Python and a modern browser is sufficient. The hosted Render Free instance can spin down after inactivity, so its first request after a pause may take longer.

## 6. System Architecture and Workflow Diagram

```mermaid
flowchart LR
    U[User in browser] --> IDE[PyLite Web IDE]
    IDE -->|POST /api/compile: source code| API[Flask application]
    API --> L[Lexer]
    L -->|tokens with locations| P[Recursive-descent parser]
    P -->|AST| S[Semantic analyzer]
    S -->|symbol table| IR[TAC generator]
    IR -->|three-address code| R[AST runtime]
    R -->|captured output / runtime error| API
    API -->|JSON: tokens, AST, symbols, TAC, output, timing, error| IDE
    IDE --> U
```

Compiler errors stop the pipeline at the phase where they are detected. Successful compilation returns the output and artifacts from all phases. The runtime interprets the validated AST; TAC is generated for inspection and is not the execution engine.

### Request workflow

1. The IDE submits the editor contents to `/api/compile` as JSON.
2. The lexer produces located tokens or a lexical error.
3. The parser builds an AST or returns a syntax error.
4. The semantic analyzer checks declarations, types, scope, and initialization.
5. The IR generator emits TAC.
6. The runtime evaluates the AST with a 10,000-iteration loop safeguard.
7. Flask serializes all available results into JSON for the IDE tabs.

## 7. Compiler Design Concepts Used

- **Lexical analysis:** A compiled regular expression recognizes whitespace, newlines, comments, strings, numbers, identifiers, operators, and punctuation. Newline tokens preserve statement boundaries; keywords are distinguished from identifiers. Each token records its line and column.
- **Syntax analysis:** A recursive-descent parser builds AST dataclasses. Expression parsing is divided into precedence levels: `||`, `&&`, equality, relational comparisons, addition/subtraction, multiplication/division/modulo, unary operators, then primary expressions.
- **Abstract syntax tree:** Nodes represent programs, blocks, declarations, assignments, conditionals, loops, print statements, literals, variables, unary expressions, and binary expressions.
- **Semantic analysis:** A symbol table tracks name, type, scope, initialization status, and declaration line. The analyzer rejects redeclarations in the same scope, undeclared or uninitialized variable use, incompatible assignments, and invalid operator/condition types. An `int` value can be assigned to a `float`.
- **Intermediate representation:** TAC uses temporary values such as `t1` and labels such as `L1` to expose expression evaluation and branch/loop control flow.
- **Interpretation and runtime checks:** The interpreter evaluates the AST, preserves block scope, captures printed values, detects division/modulo by zero, and limits loop iterations.
- **Web integration:** Flask exposes a page route and a JSON compilation API; the IDE visualizes the compiler pipeline without hard-coded program output.

## 8. Algorithms and Implementation Details

### Lexing

The lexer advances through the source from left to right. At each position it matches the next token pattern, records the starting line and column, converts numeric and boolean literals to Python values, emits newline tokens, and skips other whitespace and comments. An unmatched character raises `LexicalError`.

### Parsing and precedence

The parser consumes tokens recursively. Newlines or semicolons terminate simple statements; semicolons are optional when each statement is on its own line. For a binary-expression level, it parses the tighter-precedence operand first and then folds matching operators from left to right. Parentheses recurse into the full expression grammar.

| Precedence (high to low) | Operators |
|---|---|
| Primary | literals, identifiers, `(expression)` |
| Unary | `!`, unary `-` |
| Multiplicative | `*`, `/`, `%` |
| Additive | `+`, `-` |
| Relational | `<`, `<=`, `>`, `>=` |
| Equality | `==`, `!=` |
| Logical AND | `&&` |
| Logical OR | `||` |

### Semantic checks

Declarations are entered into the current scope after validating their initializer. Lookups search from the innermost scope outward. The analyzer checks expression types and ensures `if`/`while` conditions are Boolean. Variable reads require an existing initialized symbol.

### TAC generation

Expression children are emitted before their parent operation, with each operation assigned a new temporary. An `if` emits a conditional jump to an else label and a jump over the else branch. A `while` emits a start label, condition check, body, back-edge, and exit label.

Example:

```text
int x = 5;
print(x * 2);
```

Generated instructions:

```text
x := 5
t1 := x * 2
PRINT t1
```

### Runtime and errors

The runtime recursively evaluates expressions and executes statements in source order. Output values are captured as strings (`true`/`false` for Booleans). A loop exceeding 10,000 iterations raises a runtime error instead of continuing indefinitely. Lexical, syntax, semantic, and runtime failures are returned with a phase and, where available, line/column information.

## 9. Screenshots of the Running Project

The capture below is from the deployed Render IDE after running the editable Fibonacci starter program. It shows the source editor, successful execution state, and the AST output tab.

![PyLite web IDE showing Fibonacci source and AST output](screenshots/ast-view.png)

## 10. Test Cases with Sample Input and Output

The examples below use the `/api/compile` request body shape:

```json
{"code":"...PyLite source..."}
```

| Test | Sample source | Expected result |
|---|---|---|
| Newline statement endings | `int x = 5` followed by `print(x * 2)` on the next line | Successful response; output `10` without requiring semicolons. |
| Arithmetic and precedence | `int x = 5; print(x * 2);` | Successful response; output `10`; TAC includes `t1 := x * 2`. |
| Fibonacci loop | `int a = 0; int b = 1; int i = 0; while (i < 7) { print(a); int next = a + b; a = b; b = next; i = i + 1; }` | Output lines: `0`, `1`, `1`, `2`, `3`, `5`, `8`. |
| Conditional and Boolean | `int score = 85; if (score >= 80) { print("Pass"); } else { print("Retry"); }` | Successful response; output `Pass`. |
| Lexical error | `int a = 10 @;` | Lexical Analysis error at line 1, column 12: unexpected `@`. |
| Syntax error | `int a = ;` | Syntax Analysis error at line 1, column 9: expected an expression. |
| Semantic error | `int a = 1; print(missing);` | Semantic Analysis error: `missing` is undeclared. |
| Runtime division by zero | `int a = 10; int b = 0; print(a / b);` | Runtime error: division by zero, with the operator location. |
| Infinite-loop safeguard | `while (true) { print("x"); }` | Runtime error after the configured 10,000-iteration limit. |

The deployed endpoint was also checked with `int x=5; print(x*2);`; it returned a successful response with `output: ["10"]`, generated TAC, and no error. The deployed home route returned HTTP 200.

## 11. Results and Discussion

The compiler successfully demonstrates the full compile-and-run workflow for user-supplied PyLite source. The UI displays tokens, AST, symbol table, intermediate code, and captured console output. Invalid input is reported by the phase that detects it, and the loop limit prevents an accidental infinite loop from running without bound.

The service is deployed at [pylite-mini-compiler.onrender.com](https://pylite-mini-compiler.onrender.com). Render identifies it as a Python 3 Free web service managed by a Blueprint and connected to the repository's `main` branch. The Render Free plan may pause the service while inactive.

## 12. Conclusion and Future Scope

PyLite combines the major stages of a small compiler with a browser IDE and an executable runtime. The project provides a practical way to explore tokenization, parsing, semantic analysis, intermediate representation, and interpretation in one interactive application.

Possible future work includes adding functions and return values, arrays, input statements, richer static analysis, a TAC virtual machine, source-level highlighting for errors, downloadable compilation reports, automated unit tests, and an optional secure AI tutor integration.

## 13. References

1. Aho, A. V., Lam, M. S., Sethi, R., and Ullman, J. D. *Compilers: Principles, Techniques, and Tools*, 2nd edition. Pearson, 2006.
2. Python Software Foundation. [Python 3 Documentation](https://docs.python.org/3/).
3. Pallets Projects. [Flask Documentation](https://flask.palletsprojects.com/).
4. Render. [Render Documentation](https://render.com/docs).
5. Project source and deployment configuration: [GitHub repository](https://github.com/UtukuruRohanReddy/Project-mini-compiler).

## 14. Complete Source Code

The complete source code is maintained in the project repository:

- [Full repository](https://github.com/UtukuruRohanReddy/Project-mini-compiler)
- [Flask API and web server](../app.py)
- [Lexer](../compiler/lexer.py)
- [AST node definitions](../compiler/ast_nodes.py)
- [Parser](../compiler/parser.py)
- [Semantic analyzer](../compiler/semantic.py)
- [TAC generator](../compiler/ir_generator.py)
- [Runtime interpreter](../compiler/runtime.py)
- [Web IDE template](../templates/index.html)
- [Web IDE stylesheet](../static/style.css)
- [Python dependencies](../requirements.txt)
- [Render Blueprint](../render.yaml)
