"""
Spliter.py
==========
Unified module for splitting a Solidity contract into its individual function
bodies.  Combines the logic from three helper modules:

  - ``load_contract.py``   — reads a ``.sol`` file from disk
  - ``ast_parser.py``      — invokes the Solidity AST parser (Node.js) to
                             locate function byte-ranges
  - ``extract_functions.py`` — slices the source at those ranges and strips
                               comments

When Node.js and ``@solidity-parser/parser`` are available, the module uses
a proper AST for accurate function detection.  When they are **not** available,
a built-in pure-Python regex/brace-matching fallback is used instead — this
covers the vast majority of standard Solidity function definitions without
requiring any external tooling.

Public API
----------
``split_contract_file(path)``
    Accepts a path to a ``.sol`` file, returns a list of function body strings.

``split_contract_source(source_code)``
    Accepts raw Solidity source code as a string, returns a list of function
    body strings.

Dependencies
------------
- Python ≥ 3.10
- (Optional) Node.js on PATH + ``@solidity-parser/parser`` 0.20.2 installed
  under ``~/.cache/solidity-learning/parser-0.20.2/`` — enables the AST-based
  parser for maximum accuracy.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Union

# ---------------------------------------------------------------------------
# Module-level logger
# ---------------------------------------------------------------------------
logger = logging.getLogger("Spliter")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s — %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(_handler)


# ============================================================================
# Contract loading  (origin: load_contract.py)
# ============================================================================

def load_contract(file_path: Union[str, Path]) -> str:
    """Read a Solidity ``.sol`` file from disk and return its source code.

    Parameters
    ----------
    file_path : str | Path
        Path to the ``.sol`` contract file.

    Returns
    -------
    str
        The full source code of the contract.

    Raises
    ------
    ValueError
        If the file does not have a ``.sol`` extension or is empty.
    FileNotFoundError
        If the file does not exist on disk.
    """
    path = Path(file_path).expanduser()

    if path.suffix.lower() != ".sol":
        raise ValueError(f"Expected a .sol contract file, got: '{path.suffix}'")
    if not path.is_file():
        raise FileNotFoundError(f"Contract file not found: {path}")

    # UTF-8-SIG handles an optional BOM that some editors insert.
    contract_source = path.read_text(encoding="utf-8-sig")

    if not contract_source.strip():
        raise ValueError(f"Contract file is empty: {path}")

    logger.info("Loaded contract '%s' (%d lines).", path.name, len(contract_source.splitlines()))
    return contract_source


# ============================================================================
# AST-based function range detection  (origin: ast_parser.py)
# ============================================================================

def _find_node_binary() -> str:
    """Find the node executable, checking PATH and common Windows install directories."""
    bin_path = shutil.which("node")
    if bin_path:
        return bin_path

    # Common Windows install locations (useful if terminal/IDE hasn't refreshed PATH yet)
    candidate_paths = [
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs" / "node.exe",
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "nodejs" / "node.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "node" / "node.exe",
    ]
    for candidate in candidate_paths:
        if candidate.is_file():
            return str(candidate)

    return "node"


def _find_parser_path() -> Optional[str]:
    """Locate the @solidity-parser/parser module directory if installed locally or in cache."""
    # 1. Check project node_modules directory
    local_path = Path(__file__).parent / "node_modules" / "@solidity-parser" / "parser"
    if local_path.is_dir():
        return str(local_path.resolve())

    # 2. Check the global/cache path
    cache_path = (
        Path.home() / ".cache" / "solidity-learning" / "parser-0.20.2" / "node_modules" / "@solidity-parser" / "parser"
    )
    if cache_path.is_dir():
        return str(cache_path.resolve())

    return None


def find_function_ranges(source_code: str) -> List[List[int]]:
    """Use the Solidity AST parser to locate byte-ranges of ordinary functions.

    Invokes ``@solidity-parser/parser`` via Node.js to parse the source and
    extract ``[start, end)`` UTF-8 byte ranges for every ``FunctionDefinition``
    that has a body (excluding constructors, fallbacks, and receive functions).

    Parameters
    ----------
    source_code : str
        The full Solidity source code.

    Returns
    -------
    list[list[int]]
        A list of ``[start, end)`` byte-offset pairs.

    Raises
    ------
    subprocess.CalledProcessError
        If the Node.js parser process exits with a non-zero code.
    FileNotFoundError
        If ``node`` is not found on the system.
    subprocess.TimeoutExpired
        If the parser does not finish within 30 seconds.
    """
    node_bin = _find_node_binary()
    parser_path = _find_parser_path()

    # Pass exact path if found, otherwise let Node resolve '@solidity-parser/parser' via cwd
    req_target = json.dumps(parser_path) if parser_path else "'@solidity-parser/parser'"

    script = f"""\
const parser = require({req_target});
const source = require('fs').readFileSync(0, 'utf8');
const ast    = parser.parse(source, {{range: true, tolerant: false}});
const ranges = [];
parser.visit(ast, {{
  FunctionDefinition(node) {{
    if (node.body && !node.isConstructor && !node.isFallback && !node.isReceiveEther)
      ranges.push([
        Buffer.byteLength(source.slice(0, node.range[0]), 'utf8'),
        Buffer.byteLength(source.slice(0, node.range[1] + 1), 'utf8')
      ]);
  }}
}});
process.stdout.write(JSON.stringify(ranges));
"""

    result = subprocess.run(
        [node_bin, "-e", script],
        input=source_code.encode("utf-8"),
        capture_output=True,
        check=True,
        timeout=30,
        cwd=str(Path(__file__).parent),
    )

    ranges = json.loads(result.stdout.decode("utf-8"))
    logger.debug("AST parser found %d function range(s).", len(ranges))
    return ranges


# ============================================================================
# Pure-Python regex + brace-matching fallback  (no Node.js required)
# ============================================================================

def _find_functions_regex(source_code: str) -> List[str]:
    """Locate Solidity function definitions using regex + brace-depth matching.

    This is a **fallback** used when Node.js / the AST parser is unavailable.
    It handles the vast majority of standard Solidity function signatures
    (including modifiers, visibility, return types, and multi-line headers)
    but may miss unusual edge cases that a full AST parser would catch.

    The approach:
      1. Strip comments from the source so braces inside comments don't
         confuse the brace-matcher.
      2. Find every occurrence of the ``function`` keyword that starts a
         real function definition (not a variable named "function_xyz").
      3. Walk forward from the opening ``{`` counting brace depth to find
         the matching closing ``}``.
      4. Return the full text from the ``function`` keyword through the
         closing ``}``.

    Skips constructors, fallback, and receive functions (same as the AST path).

    Parameters
    ----------
    source_code : str
        The full Solidity source code.

    Returns
    -------
    list[str]
        Each element is the raw text of one function definition.
    """
    # Work on comment-free source so braces in comments don't fool us.
    clean = remove_comments(source_code)

    # Pattern: matches `function <name>(`  but NOT `constructor(`, `fallback()`,
    # or `receive()`.  Captures the position of the keyword.
    func_pattern = re.compile(
        r'\bfunction\s+'           # keyword
        r'(?!constructor\b|fallback\b|receive\b)'  # skip special funcs
        r'([a-zA-Z_$][a-zA-Z0-9_$]*)'              # function name
        r'\s*\(',                                    # opening paren
    )

    functions: list[str] = []

    for match in func_pattern.finditer(clean):
        func_start = match.start()

        # Walk forward to find the opening brace of the function body.
        # Some functions are declarations (no body, end with `;`) — skip those.
        pos = match.end()
        found_body = False
        while pos < len(clean):
            ch = clean[pos]
            if ch == '{':
                found_body = True
                break
            elif ch == ';':
                # This is an interface/abstract declaration — no body.
                break
            pos += 1

        if not found_body:
            continue

        # Brace-depth walk to find the matching closing '}'.
        depth = 0
        body_start = pos
        while pos < len(clean):
            ch = clean[pos]
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    func_end = pos + 1
                    functions.append(clean[func_start:func_end])
                    break
            # Skip string literals so braces inside strings don't confuse us.
            elif ch in ('"', "'"):
                quote = ch
                pos += 1
                while pos < len(clean) and clean[pos] != quote:
                    if clean[pos] == '\\':
                        pos += 1  # skip escaped character
                    pos += 1
            pos += 1

    logger.debug("Regex fallback found %d function(s).", len(functions))
    return functions


# ============================================================================
# Comment removal & function extraction  (origin: extract_functions.py)
# ============================================================================

def remove_comments(source_code: str) -> str:
    """Strip line (``//``) and block (``/* */``) comments while preserving
    quoted string literals.

    Parameters
    ----------
    source_code : str
        Solidity source code (or a single function body).

    Returns
    -------
    str
        The same source with all comments removed.
    """
    pattern = r'''("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|//[^\r\n]*|/\*[\s\S]*?\*/'''

    def _replace(match: re.Match) -> str:
        # If the match is a quoted string literal, keep it untouched.
        if match.group(1) is not None:
            return match.group(0)
        # Otherwise it is a comment — preserve any embedded line breaks so
        # line numbers stay stable, but remove the comment text.
        line_breaks = re.sub(r"[^\r\n]", "", match.group(0))
        return line_breaks or " "

    return re.sub(pattern, _replace, source_code)


def extract_functions(source_code: str) -> List[str]:
    """Parse the source, locate every ordinary function body, strip comments,
    and return the function texts in source order.

    Uses the Node.js AST parser when available; otherwise falls back to a
    pure-Python regex + brace-matching approach.

    Parameters
    ----------
    source_code : str
        The full Solidity contract source code.

    Returns
    -------
    list[str]
        Each element is the cleaned source text of one function definition.
    """
    # --- Try AST parser (Node.js) first ------------------------------------
    try:
        source_bytes = source_code.encode("utf-8")
        ranges = find_function_ranges(source_code)

        function_texts: list[str] = []
        for start, end in ranges:
            raw_text = source_bytes[start:end].decode("utf-8")
            function_texts.append(remove_comments(raw_text))

        logger.info("Extracted %d function(s) via AST parser.", len(function_texts))
        return function_texts

    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
        logger.warning(
            "AST parser unavailable (%s: %s) — falling back to regex-based extraction.",
            type(exc).__name__,
            exc,
        )

    # --- Fallback: pure-Python regex + brace matching ----------------------
    function_texts = _find_functions_regex(source_code)
    logger.info("Extracted %d function(s) via regex fallback.", len(function_texts))
    return function_texts


# ============================================================================
# Public high-level API
# ============================================================================

def split_contract_file(file_path: Union[str, Path]) -> List[str]:
    """Load a ``.sol`` file from disk and return its functions as strings.

    This is the main entry point when you have a file on disk.

    Parameters
    ----------
    file_path : str | Path
        Path to the Solidity contract file.

    Returns
    -------
    list[str]
        A list of comment-free function body strings, in source order.

    Example
    -------
functions = split_contract_file("contracts/MyToken.sol")
for fn in functions:
    ...     print(fn[:80])
    """
    source_code = load_contract(file_path)
    return extract_functions(source_code)


def split_contract_source(source_code: str) -> List[str]:
    """Split raw Solidity source code into its individual function strings.

    This is the main entry point when the source code is already in memory
    (e.g. fetched from an API or database).

    Parameters
    ----------
    source_code : str
        The full Solidity contract source code.

    Returns
    -------
    list[str]
        A list of comment-free function body strings, in source order.

    Example
    -------
source = open("contracts/$.sol").read()
functions = split_contract_source(source)
len(functions)
    12
    """
    if not source_code or not source_code.strip():
        raise ValueError("Source code is empty.")
    return extract_functions(source_code)


# ============================================================================
# CLI demo
# ============================================================================

if __name__ == "__main__":
    import sys

    print("=" * 70)
    print("  Spliter.py — Solidity Function Extraction Demo")
    print("=" * 70)

    # --- Demo 1: Split an inline contract string ---------------------------
    sample_contract = '''\
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title Sample token contract for Spliter.py demo
contract SampleToken {
    mapping(address => uint256) private balances;
    address public owner;

    /* Events */
    event Transfer(address indexed from, address indexed to, uint256 value);

    // Constructor — should be skipped by the splitter
    constructor() {
        owner = msg.sender;
    }

    /// @notice Deposit Ether into the contract
    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    /// @notice Withdraw the full balance
    function withdraw() external {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "Nothing to withdraw");
        // Potential reentrancy: external call before state update
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "Transfer failed");
        balances[msg.sender] = 0;
    }

    /**
     * @notice Transfer tokens between accounts
     * @param to   Recipient address
     * @param val  Amount to transfer
     */
    function transfer(address to, uint256 val) public {
        require(balances[msg.sender] >= val, "Insufficient");
        balances[msg.sender] -= val;
        balances[to] += val;
        emit Transfer(msg.sender, to, val);
    }

    // A pure helper — should be extracted
    function _safeAdd(uint256 a, uint256 b) internal pure returns (uint256) {
        require(a + b >= a, "Overflow");
        return a + b;
    }

    /// @notice Query balance (view function)
    function getBalance(address addr) public view returns (uint256) {
        return balances[addr];
    }

    /// @notice Change contract owner (no access control — vulnerable!)
    function setOwner(address newOwner) public {
        owner = newOwner;
    }

    /// Interface declaration — no body, should be skipped
    function abstractMethod(uint256 x) external virtual returns (uint256);

    // Receive Ether — should be skipped by the splitter
    receive() external payable {}
}
'''

    print("\n[Demo 1] Splitting an inline contract string")
    print("-" * 50)

    functions = split_contract_source(sample_contract)
    print(f"Functions found: {len(functions)}\n")

    for i, fn_text in enumerate(functions, start=1):
        first_line = fn_text.strip().splitlines()[0] if fn_text.strip() else "(empty)"
        print(f"  [{i}] {first_line[:85]}")

    # Show one full function as an example
    if functions:
        print(f"\n--- Full text of function #1 ---")
        print(functions[0])
        print("--- end ---")

    # --- Demo 2: Split from a .sol file on disk (if available) -------------
    contracts_dir = Path(__file__).parent / "contracts"
    sol_files = sorted(contracts_dir.glob("*.sol"))[:1] if contracts_dir.is_dir() else []

    if sol_files:
        sol_path = sol_files[0]
        print(f"\n[Demo 2] Splitting file from disk: {sol_path.name}")
        print("-" * 50)
        try:
            file_functions = split_contract_file(sol_path)
            print(f"Functions found: {len(file_functions)}\n")
            for i, fn_text in enumerate(file_functions, start=1):
                first_line = fn_text.strip().splitlines()[0] if fn_text.strip() else "(empty)"
                print(f"  [{i}] {first_line[:85]}")
        except Exception as exc:
            print(f"  Skipped — {type(exc).__name__}: {exc}")
    else:
        print("\n[Demo 2] No .sol files found in contracts/ — skipping file demo.")

    print("\n" + "=" * 70)
    print("  Demo complete ✓")
    print("=" * 70)
