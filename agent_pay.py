#!/usr/bin/env python3
"""An AI agent paying per call, with no account and no API key: x402 + USDC on Base.

The agent asks "did this customer pay?" and settles $0.003 USDC per check (or $0.001 per address check) gaslessly,
straight from its own wallet. The client refuses any price above MAX_UNITS.

Setup:
  python3 -m pip install "x402[evm,clients]"       # Python 3.10+
  export PAYER_PRIVATE_KEY=0x...                     # a throwaway Base wallet holding a few cents of USDC (no ETH needed)

Run:
  python3 agent_pay.py verify  TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 tron   # did 29.99 USDT arrive? ($0.003)
  python3 agent_pay.py address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 TRC20 # safe to send there? ($0.001)
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import sys

API = os.environ.get("PAYCHECK_BASE_URL", "https://paycheck-api-2rrb.onrender.com")
BASE_MAINNET = "eip155:8453"
MAX_UNITS = 3000  # hard cap per call: $0.003 USDC (6 decimals)


async def paid_get(path: str, params: dict, private_key: str) -> tuple[int, dict, dict]:
    import httpx
    from eth_account import Account
    from x402 import x402Client
    from x402.client_base import max_amount
    from x402.http.clients.httpx import x402AsyncTransport
    from x402.mechanisms.evm.exact import ExactEvmClientScheme
    from x402.mechanisms.evm.signers import EthAccountSigner

    client = x402Client()
    client.register(BASE_MAINNET, ExactEvmClientScheme(EthAccountSigner(Account.from_key(private_key))))
    client.register_policy(max_amount(MAX_UNITS))
    # The transport sees the 402, signs a USDC authorization within the cap, and retries the request.
    async with httpx.AsyncClient(base_url=API, transport=x402AsyncTransport(client), timeout=60) as http:
        r = await http.get(path, params=params)
    receipt = r.headers.get("payment-response")
    receipt = json.loads(base64.b64decode(receipt + "=" * (-len(receipt) % 4))) if receipt else {}
    return r.status_code, r.json(), receipt


def main() -> int:
    key = os.environ.get("PAYER_PRIVATE_KEY", "").strip()
    if len(sys.argv) < 3 or not key:
        print(__doc__)
        return 2
    kind, args = sys.argv[1], sys.argv[2:]
    if kind == "verify" and len(args) >= 2:
        path, params = "/v1/payment/verify", {"to": args[0], "amount": args[1], "chain": args[2] if len(args) > 2 else "tron"}
    elif kind == "address":
        path, params = "/v1/address/check", {"address": args[0], **({"network": args[1]} if len(args) > 1 else {})}
    else:
        print(__doc__)
        return 2

    try:
        status, body, receipt = asyncio.run(paid_get(path, params, key if key.startswith("0x") else "0x" + key))
    except ImportError:
        print('Missing packages. Run: python3 -m pip install "x402[evm,clients]"')
        return 2
    except Exception as e:  # noqa: BLE001 - e.g. price above the cap, empty wallet, network error
        print(f"Payment not made: {e}")
        return 1
    print(json.dumps(body, indent=2))
    if receipt.get("transaction"):
        print(f"\nPaid on Base: https://basescan.org/tx/{receipt['transaction']}")
    return 0 if status == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
