"""
Calculator tool for performing mathematical calculations
"""
import ast
import operator
from typing import Dict, Any
from .base import SimpleTool


class CalculatorTool(SimpleTool):
    """Tool for performing safe mathematical calculations"""

    def __init__(self):
        super().__init__(
            name="calculate",
            description="Perform mathematical calculations with basic operators (+, -, *, /, %, **)"
        )

        # Safe operators mapping
        self.operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }

    def _safe_eval(self, node):
        """Safely evaluate mathematical expressions"""
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # For older Python versions
            return node.n
        elif isinstance(node, ast.BinOp):
            left = self._safe_eval(node.left)
            right = self._safe_eval(node.right)
            return self.operators[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = self._safe_eval(node.operand)
            return self.operators[type(node.op)](operand)
        else:
            raise ValueError(f"Unsupported operation: {type(node)}")

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute mathematical calculation"""
        try:
            expression = kwargs.get("expression", "").strip()

            if not expression:
                return {
                    "success": False,
                    "error": "No expression provided"
                }

            # Parse the expression safely
            try:
                node = ast.parse(expression, mode='eval')
                result = self._safe_eval(node.body)

                return {
                    "success": True,
                    "expression": expression,
                    "result": result,
                    "result_type": type(result).__name__
                }

            except (ValueError, TypeError, ZeroDivisionError, SyntaxError) as e:
                return {
                    "success": False,
                    "expression": expression,
                    "error": f"Calculation error: {str(e)}"
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }