# x402 stablecoin payment check: an API AI agents can pay per call

A live, production x402 endpoint your agent can call **without an account or API key**. It pays **$0.003 USDC on Base** per payment check (or $0.001 per address check). Gasless, settled by the Coinbase CDP facilitator, and listed in the [x402 Bazaar](https://docs.cdp.coinbase.com/x402/bazaar).

What it answers:

- **"Did this customer pay?"** `GET /v1/payment/verify`: did `amount` USDT/USDC reach `to` on Tron, Ethereum, Base, BSC, Polygon, Arbitrum or Solana? Returns `paid / pending / confirming / partial / overpaid / already_claimed`, with the tx, sender, confirmations and an explorer link.
- **"Is it safe to send here?"** `GET /v1/address/check`: checksum, wrong-network (a `0x…` address on TRC20), missing memo/tag, and an OFAC sanctions match.

## Try the 402 yourself

```bash
curl -i "https://paycheck-api-2rrb.onrender.com/v1/address/check?address=0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045&network=TRC20"
```

You get `HTTP 402` with a `PAYMENT-REQUIRED` header (x402 v2: `exact` scheme, `eip155:8453`, USDC). Any x402 client pays it and retries automatically.

## Pay per call from Python (~40 lines)

```bash
python3 -m pip install "x402[evm,clients]"
export PAYER_PRIVATE_KEY=0x...   # throwaway Base wallet, a few cents of USDC, no ETH needed

python3 agent_pay.py verify  TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 tron
python3 agent_pay.py address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 TRC20
```

[`agent_pay.py`](agent_pay.py) registers the EVM `exact` scheme with a **hard price cap** (`max_amount(3000)` = $0.003), so the agent can never be charged more than that per call. It prints the BaseScan link for each settlement.

Use a throwaway wallet with a small balance, never your main wallet.

## Use it as an MCP tool (Claude Desktop, Cursor, Windsurf, Cline)

```json
{
  "mcpServers": {
    "stablecoin-paycheck": {
      "command": "npx",
      "args": ["-y", "stablecoin-paycheck-mcp"],
      "env": { "PAYCHECK_API_KEY": "" }
    }
  }
}
```

Claude Code: `claude mcp add stablecoin-paycheck -- npx -y stablecoin-paycheck-mcp`

Tools: `verify_stablecoin_payment`, `check_crypto_address`, `list_supported_chains`. With an empty key it runs on the free preview (5 real calls per day per IP). Then try: *"Did 29.99 USDT TRC20 arrive at TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE in the last hour?"*

## Other ways to pay

| | |
|---|---|
| Free preview | 5 real calls/day per IP, `POST /preview`, no signup |
| Prepaid key (card) | $15 for 5,000 calls at https://paycheck-api-2rrb.onrender.com/#pricing |
| x402 | $0.003 verify, $0.001 address check, USDC on Base, no account |

Discovery: [openapi.json](https://paycheck-api-2rrb.onrender.com/openapi.json) · [llms.txt](https://paycheck-api-2rrb.onrender.com/llms.txt) · [docs](https://paycheck-api-2rrb.onrender.com/docs) · MCP Registry · [Glama](https://glama.ai/mcp/servers/Verticle51/stablecoin-paycheck-mcp)

Read-only and non-custodial. Source for the MCP server and SDKs: [stablecoin-paycheck-mcp](https://github.com/Verticle51/stablecoin-paycheck-mcp). Plain HTTP examples without x402: [verify-usdt-trc20-payment](https://github.com/Verticle51/verify-usdt-trc20-payment).

MIT licensed.
