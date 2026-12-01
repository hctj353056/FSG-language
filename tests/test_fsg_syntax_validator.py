import unittest

from tools.fsg_syntax_validator import validate


class SyntaxValidatorTests(unittest.TestCase):
    def errors(self, source):
        return [d for d in validate(source)["diagnostics"] if d["severity"] == "error"]

    def test_function_signature(self):
        result = validate("判断名字合法 : (str) -> bool;")
        self.assertEqual([], self.errors("判断名字合法 : (str) -> bool;"))
        self.assertEqual("function_signature", result["nodes"][0]["kind"])

    def test_union_return_type_is_not_mapping(self):
        source = '获取管理员 : (用户) -> 用户 | “用户不存在” | “权限不足”;'
        result = validate(source)
        self.assertEqual([], self.errors(source))
        self.assertEqual("function_signature", result["nodes"][0]["kind"])

    def test_signature_mapping(self):
        source = "计算(数值: int) | fsg.四舍五入-> 计算(数值: float);"
        result = validate(source)
        self.assertEqual([], self.errors(source))
        self.assertEqual("signature_mapping", result["nodes"][0]["kind"])

    def test_parameter_type_is_required_in_signature(self):
        self.assertTrue(self.errors("计算 : (数值) -> float;"))

    def test_unclosed_bracket_is_rejected(self):
        self.assertTrue(self.errors("判断名字合法(名字) = (名字.长度 > 2;"))


if __name__ == "__main__":
    unittest.main()
