import ast
import unittest

import server

SAMPLE = '''
import os as o
from . import util
async def run(items, lock):
    global COUNT
    async with lock as held:
        total = 0
        for x in items:
            if x < 0:
                continue
            elif x > 100:
                break
            total += x
        data = [y * 2 for y in items if y > 1]
        value = yield total
        await held.release()
        return (lambda z: z + 1)(total) if (n := len(data)) else None

def parse(cmd):
    match cmd:
        case [a, b] if a:
            return b
        case _:
            pass
    try:
        del cmd
    except (KeyError, ValueError) as err:
        raise
    else:
        return 1
    finally:
        print("done")
'''


def visit(source):
    visitor = server.LiterateVisitor("m.py", source)
    tree = ast.parse(source)
    visitor.visit(tree)
    return visitor, visitor.finalize(tree)


class GrammarTests(unittest.TestCase):
    def test_extended_constructs_get_controlled_descriptions(self):
        visitor, coverage = visit(SAMPLE)
        kinds = {item["kind"] for item in visitor.items}
        self.assertTrue({"context", "loop", "condition", "flow", "comprehension", "yield", "await", "lambda", "import", "scope", "delete", "exception", "assignment"} <= kinds)
        texts = "\n".join(item["text"] for item in visitor.items)
        for fragment in ("Bất đồng bộ: Mở ngữ cảnh `lock as held`", "phép `+=`", "so khớp", "Nếu khớp mẫu `[a, b]` và điều kiện `a` đúng", "khối `else`", "Biểu thức điều kiện", "Bỏ qua phần còn lại", "Thoát khỏi vòng lặp"):
            self.assertIn(fragment.lower(), texts.lower(), fragment)
        self.assertEqual(coverage["unsupported"], [])
        self.assertEqual(coverage["statements"], coverage["described"])

    def test_translation_is_deterministic(self):
        first = [(i["line"], i["kind"], i["text"]) for i in visit(SAMPLE)[0].items]
        second = [(i["line"], i["kind"], i["text"]) for i in visit(SAMPLE)[0].items]
        self.assertEqual(first, second)

    def test_hierarchy_links_children_to_enclosing_unit(self):
        visitor, _ = visit("def f(x):\n    if x:\n        return 1\n    return 2\n")
        by_text = {i["text"]: i for i in visitor.items}
        function = next(i for i in visitor.items if i["kind"] == "function")
        condition = next(i for i in visitor.items if i["kind"] == "condition")
        inner = next(i for i in visitor.items if i["text"] == "Trả về `1`.")
        outer = next(i for i in visitor.items if i["text"] == "Trả về `2`.")
        self.assertIsNone(function["parent_id"])
        self.assertEqual(condition["parent_id"], function["id"])
        self.assertEqual(inner["parent_id"], condition["id"])
        self.assertEqual(outer["parent_id"], function["id"])

    @unittest.skipUnless(hasattr(ast, "TypeAlias"), "TypeAlias chỉ có từ Python 3.12")
    def test_unsupported_statements_are_reported_not_hidden(self):
        _, coverage = visit("type Alias = int\nx = 1\n")
        self.assertEqual([u["node"] for u in coverage["unsupported"]], ["TypeAlias"])

    @unittest.skipUnless(hasattr(ast, "TypeAlias"), "TypeAlias chỉ có từ Python 3.12")
    def test_analyze_exposes_grammar_coverage(self):
        review = server.analyze({"prompt": "p", "files": [{"path": "m.py", "content": "type A = int\n"}], "ai_generated_files": ["m.py"]})
        self.assertEqual(review["grammar_coverage"]["unsupported"][0]["node"], "TypeAlias")


if __name__ == "__main__":
    unittest.main()
