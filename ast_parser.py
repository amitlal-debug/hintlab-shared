"""Locate ordinary function bodies using @solidity-parser/parser 0.20.2."""
import json
import subprocess
from pathlib import Path


def find_function_ranges(source_code: str) -> list[list[int]]:
    """Return UTF-8 byte ranges [start, end), independently of the parser's AST format."""
    parser_path = Path.home() / ".cache/solidity-learning/parser-0.20.2/node_modules/@solidity-parser/parser"
    script = f"""const parser = require({json.dumps(str(parser_path))});
const source = require('fs').readFileSync(0, 'utf8');
const ast = parser.parse(source, {{range: true, tolerant: false}});
const ranges = [];
parser.visit(ast, {{FunctionDefinition(node) {{
  if (node.body && !node.isConstructor && !node.isFallback && !node.isReceiveEther)
    ranges.push([Buffer.byteLength(source.slice(0, node.range[0]), 'utf8'), Buffer.byteLength(source.slice(0, node.range[1] + 1), 'utf8')]);
}} }});
process.stdout.write(JSON.stringify(ranges));"""
    result = subprocess.run(["node", "-e", script], input=source_code, encoding="utf-8", capture_output=True, check=True, timeout=30)
    return json.loads(result.stdout)
