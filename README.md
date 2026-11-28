# PyLite Mini Compiler

A localhost web compiler and runtime for the custom PyLite language.

## Group members

| Name | Enrollment number |
|---|---|
| U. Rohan Reddy | 2402320145 |
| K. Tharun | 2402320148 |
| M. Harish Reddy | 2402320150 |
| V. Bhupathi Sai | 2402320146 |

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

## Deploy to Render

The repository includes a Render Blueprint in `render.yaml`. To deploy:

1. Sign in to [Render](https://dashboard.render.com/) and connect your GitHub account.
2. Create a new **Blueprint Instance** and select `UtukuruRohanReddy/Project-mini-compiler`.
3. Review the `pylite-mini-compiler` web service and deploy it. Render builds with `pip install -r requirements.txt` and serves the app with Gunicorn on Render's assigned port.

The hosted web service is publicly reachable by default even though this GitHub repository is private. Do not enter sensitive information into the hosted compiler.

## PyLite syntax

```pylite
int n = 6;
int result = 1;
int i = 1;

while (i <= n) {
    result = result * i;
    i = i + 1;
}

print(result);
```

Supported declarations are `int`, `float`, `bool`, and `string`. Programs may use assignments, `+`, `-`, `*`, `/`, `%`, comparisons, `&&`, `||`, `!`, `if`/`else`, `while`, `print`, and `//` comments.
