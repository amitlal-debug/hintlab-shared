"""
extract_function_features.py
============================
Extracts functions from a Solidity (.sol) contract and outputs a CSV where each
row represents a function with its extracted features (10 features max).

Extracted Features (10 max):
-----------------------------
1.  function_name        : Name of the function, constructor, fallback, or receive
2.  visibility           : public, external, internal, private, or default
3.  state_mutability     : pure, view, payable, or nonpayable
4.  num_params           : Number of input parameters
5.  num_returns          : Number of return parameters
6.  num_lines            : Total lines of code in the function
7.  num_modifiers        : Count of applied custom modifiers
8.  has_assembly         : True if function contains inline assembly
9.  has_external_call    : True if function executes external calls (.call, .transfer, etc.)
10. has_require_or_assert: True if function uses require(), assert(), or revert()

Usage:
------
    # Run built-in test on a sample contract:
    py extract_function_features.py --test

    # Extract functions from a specific .sol file:
    py extract_function_features.py path/to/Contract.sol -o contract_functions.csv
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Any

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

# ---------------------------------------------------------------------------
# Feature Extraction Engine
# ---------------------------------------------------------------------------

# Keywords to exclude when counting custom modifiers
STANDARD_MODIFIER_KEYWORDS = {
    "public", "external", "internal", "private",
    "pure", "view", "payable",
    "virtual", "override",
}


def mask_comments_and_strings(source_code: str) -> str:
    """
    Replace comment and string literal contents with spaces so that
    parentheses and curly braces inside comments/strings do not interfere
    with parsing, while keeping exact character offsets and newlines intact.
    """
    clean = list(source_code)
    # Match single-line comments, multi-line comments, and string literals
    pattern = re.compile(
        r'//.*?$|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
        re.MULTILINE | re.DOTALL,
    )
    for m in pattern.finditer(source_code):
        for i in range(m.start(), m.end()):
            if source_code[i] != "\n":
                clean[i] = " "
    return "".join(clean)


def extract_function_records(source_code: str) -> list[dict[str, Any]]:
    """
    Parse a Solidity source code string and extract each function along with
    its 10 core features.
    """
    masked_code = mask_comments_and_strings(source_code)

    # Regex to capture function/constructor/fallback/receive headers:
    # Captures: type/name, name, param list, attributes up to { or ;
    header_pattern = re.compile(
        r"(?:\b(function\s+([a-zA-Z0-9_$]+)|constructor|fallback|receive)\s*\(([^)]*)\)\s*([^{;]*)(?:\{|;))",
        re.MULTILINE,
    )

    records: list[dict[str, Any]] = []

    for match in header_pattern.finditer(masked_code):
        start_idx = match.start()
        header = match.group(0)
        fn_type = match.group(1)
        fn_name = match.group(2)
        params_str = match.group(3)
        qualifiers = match.group(4)

        # 1. Function Name
        if not fn_name:
            if "constructor" in fn_type:
                fn_name = "constructor"
            elif "fallback" in fn_type:
                fn_name = "fallback"
            elif "receive" in fn_type:
                fn_name = "receive"
            else:
                fn_name = "anonymous"

        # 2. Visibility
        vis_match = re.search(r"\b(public|external|internal|private)\b", qualifiers)
        visibility = vis_match.group(1).lower() if vis_match else "default"

        # 3. State Mutability
        mut_match = re.search(r"\b(pure|view|payable)\b", qualifiers)
        mutability = mut_match.group(1).lower() if mut_match else "nonpayable"

        # 4. Number of Parameters
        params = [p.strip() for p in params_str.split(",") if p.strip()]
        num_params = len(params)

        # 5. Number of Return Values
        returns_match = re.search(r"\breturns\s*\(([^)]*)\)", qualifiers, re.IGNORECASE)
        if returns_match:
            returns = [r.strip() for r in returns_match.group(1).split(",") if r.strip()]
            num_returns = len(returns)
        else:
            num_returns = 0

        # 6. Number of Custom Modifiers
        # Strip returns(...) and modifier arguments like (arg1, arg2)
        clean_quals = re.sub(r"\breturns\s*\([^)]*\)", "", qualifiers, flags=re.IGNORECASE)
        clean_quals = re.sub(r"\([^)]*\)", "", clean_quals)
        tokens = re.findall(r"\b[a-zA-Z_$][a-zA-Z0-9_$]*\b", clean_quals)
        modifiers = [t for t in tokens if t.lower() not in STANDARD_MODIFIER_KEYWORDS]
        num_modifiers = len(modifiers)

        # Extract function body and line count
        if header.endswith("{"):
            open_brace_idx = match.end() - 1
            depth = 1
            idx = open_brace_idx + 1
            while idx < len(masked_code) and depth > 0:
                if masked_code[idx] == "{":
                    depth += 1
                elif masked_code[idx] == "}":
                    depth -= 1
                idx += 1
            body = source_code[open_brace_idx:idx]
            total_fn_text = source_code[start_idx:idx]
        else:
            # Interface or abstract function (header only, ends in ;)
            body = ""
            total_fn_text = source_code[start_idx:match.end()]

        # 7. Total Function Lines
        num_lines = len(total_fn_text.strip().splitlines())

        # 8. Inline Assembly
        has_assembly = bool(re.search(r"\bassembly\s*\{", body))

        # 9. External Calls (.call, .delegatecall, .staticcall, .transfer, .send)
        has_external_call = bool(
            re.search(r"\.(call|delegatecall|staticcall|transfer|send)\s*[\(\{]", body)
        )

        # 10. Require / Assert / Revert guards
        has_require_or_assert = bool(
            re.search(r"\b(require|assert|revert)\s*[\(\{]", body)
        )

        records.append({
            "function_name": fn_name,
            "visibility": visibility,
            "state_mutability": mutability,
            "num_params": num_params,
            "num_returns": num_returns,
            "num_lines": num_lines,
            "num_modifiers": num_modifiers,
            "has_assembly": has_assembly,
            "has_external_call": has_external_call,
            "has_require_or_assert": has_require_or_assert,
        })

    return records


def _long_path(p: str | Path) -> str:
    """
    On Windows, prefix an absolute path with \\\\?\\ so that the OS
    bypasses the 260-character MAX_PATH limit.
    """
    path_str = os.path.abspath(str(p))
    if sys.platform == "win32":
        path_str = os.path.normpath(path_str).replace("/", "\\")
        if not path_str.startswith("\\\\?\\"):
            if path_str.startswith("\\\\"):
                path_str = "\\\\?\\UNC\\" + path_str[2:]
            else:
                path_str = "\\\\?\\" + path_str
    return path_str


def extract_functions_from_file(
    sol_path: str | Path,
    output_csv: str | Path | None = None,
) -> pd.DataFrame:
    """
    Read a .sol file, extract its functions and features, and optionally
    save the resulting DataFrame to a CSV.
    """
    safe_path = _long_path(sol_path)
    if not os.path.exists(safe_path):
        raise FileNotFoundError(f"Solidity file not found: {sol_path}")

    with open(safe_path, "r", encoding="utf-8", errors="replace") as f:
        source_code = f.read()

    records = extract_function_records(source_code)
    import pandas as pd
    df = pd.DataFrame(records)

    if output_csv is not None:
        out_safe = _long_path(output_csv)
        os.makedirs(os.path.dirname(out_safe), exist_ok=True)
        df.to_csv(out_safe, index=False)
        print(f"[OK] Exported {len(df)} functions to: {output_csv}")

    return df


# ---------------------------------------------------------------------------
# Built-In Test Contract
# ---------------------------------------------------------------------------

SAMPLE_TEST_CONTRACT = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SampleVault {
    address public owner;
    mapping(address => uint256) public balances;
    bool private locked;

    event Deposited(address indexed user, uint256 amount);
    event Withdrawn(address indexed user, uint256 amount);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier noReentrancy() {
        require(!locked, "Locked");
        locked = true;
        _;
        locked = false;
    }

    constructor(address _owner) {
        require(_owner != address(0), "Zero address");
        owner = _owner;
    }

    function deposit() public payable returns (bool) {
        require(msg.value > 0, "No value");
        balances[msg.sender] += msg.value;
        emit Deposited(msg.sender, msg.value);
        return true;
    }

    function withdraw(uint256 amount) external noReentrancy returns (bool success) {
        require(balances[msg.sender] >= amount, "Insufficient");
        balances[msg.sender] -= amount;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "Transfer failed");
        emit Withdrawn(msg.sender, amount);
        return true;
    }

    function getBalance(address account) external view returns (uint256) {
        return balances[account];
    }

    function computeBitwiseHash(bytes32 input) internal pure returns (bytes32 output) {
        assembly {
            output := keccak256(input, 32)
        }
    }

    receive() external payable {
        balances[msg.sender] += msg.value;
    }

    fallback() external payable {}
}
"""


def run_test(output_csv: Path | None = None) -> pd.DataFrame:
    """Run extraction on the built-in test contract and verify results."""
    print("=" * 70)
    print("  RUNNING BUILT-IN CONTRACT TEST")
    print("=" * 70)

    records = extract_function_records(SAMPLE_TEST_CONTRACT)
    import pandas as pd
    df = pd.DataFrame(records)

    print(f"\nExtracted {len(df)} functions:")
    print("-" * 70)
    print(df.to_string(index=False))
    print("-" * 70)

    # Verification assertions
    assert len(df) == 7, f"Expected 7 functions, got {len(df)}"
    fn_map = {row["function_name"]: row for _, row in df.iterrows()}

    # Check constructor
    assert "constructor" in fn_map
    assert fn_map["constructor"]["num_params"] == 1
    assert fn_map["constructor"]["has_require_or_assert"] is True

    # Check deposit
    assert "deposit" in fn_map
    assert fn_map["deposit"]["state_mutability"] == "payable"
    assert fn_map["deposit"]["num_returns"] == 1

    # Check withdraw
    assert "withdraw" in fn_map
    assert fn_map["withdraw"]["num_modifiers"] == 1  # noReentrancy
    assert fn_map["withdraw"]["has_external_call"] is True

    # Check getBalance
    assert "getBalance" in fn_map
    assert fn_map["getBalance"]["state_mutability"] == "view"

    # Check computeBitwiseHash (inline assembly)
    assert "computeBitwiseHash" in fn_map
    assert fn_map["computeBitwiseHash"]["has_assembly"] is True
    assert fn_map["computeBitwiseHash"]["state_mutability"] == "pure"

    print("\n[PASS] All verification assertions passed successfully!")

    if output_csv is not None:
        out = Path(output_csv).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        print(f"[OK] Test results saved to: {out}")

    return df


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract functions and 10 features from a Solidity (.sol) contract into a CSV."
    )
    parser.add_argument(
        "sol_file",
        nargs="?",
        type=Path,
        help="Path to the .sol file to analyze.",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Path to output CSV file.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the built-in test on a sample contract.",
    )
    args = parser.parse_args()

    # If --test or no file provided, run test
    if args.test or args.sol_file is None:
        out = args.output or Path("./test_functions.csv")
        run_test(output_csv=out)
    else:
        out = args.output or Path(f"{args.sol_file.stem}_functions.csv")
        extract_functions_from_file(args.sol_file, output_csv=out)


if __name__ == "__main__":
    main()
