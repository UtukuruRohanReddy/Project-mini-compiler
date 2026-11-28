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
