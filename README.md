# PyLite Mini Compiler

A localhost web compiler and runtime for the custom PyLite language.

## Group members

| Name | Enrollment number |
|---|---|
| U. Rohan Reddy | 2402320145 |
| K. Tharun | 2402320148 |
| M. Harish Reddy | 2402320150 |
| V. Bhupathi Sai | 2402320146 |
| R. Venkata Siva | 2302320153 |
| M. Rakesh Reddy | 2302320129 |

## Setup

Windows PowerShell:

```powershell
cd "c:\Users\rohan\OneDrive\Desktop\Compailer design"
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

## Render deployment

**Live app:** [https://pylite-mini-compiler.onrender.com](https://pylite-mini-compiler.onrender.com)

The app is deployed as the `pylite-mini-compiler` web service in Render, managed by the `pylite-mini-compiler` Blueprint. It deploys from the `main` branch of [UtukuruRohanReddy/Project-mini-compiler](https://github.com/UtukuruRohanReddy/Project-mini-compiler).

Deployment configuration is in [`render.yaml`](./render.yaml):

- Runtime: Python 3; Free instance
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --bind 0.0.0.0:$PORT`
- Health check: `/`
- Automatic deploys: enabled

The Render service is publicly reachable even though the GitHub repository is private. The Free instance may spin down after inactivity, delaying its next request. Do not enter sensitive information into the hosted compiler.

## Project submission report

The full report, including architecture, implementation details, test cases, screenshots, and source links, is available in [`docs/Project-Submission-Report.md`](docs/Project-Submission-Report.md).

## PyLite syntax

```pylite
int n = 6
int result = 1
int i = 1

while (i <= n) {
    result = result * i
    i = i + 1
}

print(result)
```

Supported declarations are `int`, `float`, `bool`, and `string`. Newlines end simple statements, so semicolons are optional; semicolon-terminated statements are still supported. Programs may use assignments, `+`, `-`, `*`, `/`, `%`, comparisons, `&&`, `||`, `!`, `if`/`else`, `while`, `print`, and `//` comments.
