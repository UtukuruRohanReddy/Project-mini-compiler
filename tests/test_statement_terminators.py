import unittest

from app import app


class StatementTerminatorTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def compile(self, source):
        response = self.client.post("/api/compile", json={"code": source})
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def test_newlines_terminate_statements_without_semicolons(self):
        result = self.compile("int value = 4\nvalue = value + 1\nprint(value)")

        self.assertIsNone(result["error"])
        self.assertEqual(result["output"], ["5"])

    def test_semicolon_separated_statements_remain_supported(self):
        result = self.compile("int value = 4; print(value + 1);")

        self.assertIsNone(result["error"])
        self.assertEqual(result["output"], ["5"])

    def test_multiline_expression_and_else_on_new_line(self):
        source = (
            "bool enabled = false\n"
            "int value = (\n"
            "    1 +\n"
            "    2\n"
            ")\n"
            "if (enabled) {\n"
            '    print("enabled")\n'
            "}\n"
            "else {\n"
            "    print(value)\n"
            "}"
        )
        result = self.compile(source)

        self.assertIsNone(result["error"])
        self.assertEqual(result["output"], ["3"])

    def test_same_line_statements_still_require_a_separator(self):
        result = self.compile("int value = 1 print(value)")

        self.assertEqual(result["error"]["phase"], "Syntax Analysis")
        self.assertIn("newline", result["error"]["message"])


if __name__ == "__main__":
    unittest.main()
