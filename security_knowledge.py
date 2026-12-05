"""Fixed, code-independent security knowledge for Hint 4 (no ML dependencies).

Change the version whenever the card text changes. Source references and the
development/evaluation policy are documented in docs/HINT4_SECURITY_KNOWLEDGE.md.
"""
import hashlib


SECURITY_KNOWLEDGE_KEY = "fixed_security_knowledge"
SECURITY_KNOWLEDGE_VERSION = "solidity-security-card-v1"
SECURITY_KNOWLEDGE_TEXT = """General Solidity security reference, not findings about this contract.
Check exploit conditions and effective safeguards; a suspicious pattern alone does not establish a vulnerability. Use only the supplied code and context; missing context alone is not proof of a flaw.

1. Reentrancy: An external interaction may permit re-entry while relevant state is inconsistent. Check reachable callbacks, shared state, checks-effects-interactions, and effective reentrancy guards; an external call alone is not a flaw.
2. Access control: Check whether unauthorized callers can perform sensitive actions or change owners, roles, or permissions. Consider every reachable entry point and authorization check.
3. Arithmetic: Check exploitable overflow/underflow, narrowing conversions, units, and rounding. Solidity >=0.8 normally reverts on arithmetic overflow/underflow; older versions and unchecked blocks can wrap. Examine actual bounds and checks; unchecked is not a safeguard.
4. Time dependence: Check whether feasible changes to block time can exploit a sensitive decision or randomness source. A timestamp comparison or deadline alone is not a flaw.
5. Delegatecall: Target code executes using the caller's storage. Check target selection, upgrade permissions, and storage compatibility; authorized delegation alone is not a flaw.
6. Price oracles: Check whether attacker-influenced, stale, or invalid prices can affect an economic decision. Examine the price source, validation, and resistance to manipulation.
7. Accounting and state consistency: Check balances, shares, fees, claims, and related totals for incorrect formulas, rounding consequences, repeated payouts, or missing and inconsistent updates. Consider intended economic relationships and safeguards.
8. Atomicity and ordering: Check whether interleaving separate transactions or flows can invalidate assumptions between steps and cause harm. Transactions execute sequentially; this is not simultaneous EVM execution. Consider ordering, intermediate states, and protections across the whole workflow.
9. Identifier uniqueness: Where an identifier must be unique, check whether reuse can overwrite records, mix ownership, or repeat a one-time action. Check enforced uniqueness and lifecycle rules.
10. Implementation-specific logic: Check whether the implementation violates intended business rules or relationships supported by the supplied context. Do not invent requirements when intent is unavailable.
11. External-call failures: Low-level calls and send can report failure without reverting the caller automatically. Check return values and whether failure handling preserves consistent state and payments.

Apply these checks to the actual code and account for effective protections. This reference supplies no contract-specific prediction or ground-truth label."""
SECURITY_KNOWLEDGE_SHA256 = hashlib.sha256(SECURITY_KNOWLEDGE_TEXT.encode("utf-8")).hexdigest()


def hint_fixed_security_knowledge(contract_code: str) -> dict:
    """Return the same fresh payload for every input, including empty source.

    The common hinter API accepts code, but this hint deliberately does not read
    it. Neither example IDs nor labels enter card generation.
    """
    return {
        "version": SECURITY_KNOWLEDGE_VERSION,
        "sha256": SECURITY_KNOWLEDGE_SHA256,
        "content": SECURITY_KNOWLEDGE_TEXT,
    }


def validate_security_card(card: dict) -> dict:
    """Validate and copy an explicitly selected, code-independent card."""
    if set(card) != {"version", "sha256", "content"}:
        raise ValueError("Security card must contain version, sha256 and content")
    if not all(isinstance(card[k], str) and card[k].strip() for k in card):
        raise ValueError("Security card fields must be nonempty strings")
    if hashlib.sha256(card["content"].encode("utf-8")).hexdigest() != card["sha256"]:
        raise ValueError("Security card checksum mismatch")
    return dict(card)
