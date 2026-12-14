# FlipCheck — the agent you hire before you buy inventory 🎄

**Merry Shipmas 2026 · Fetch.ai "Get your agent hired" + Nebius power-up (planned)**

Resellers lose money on deals that *look* profitable: a ¥850 → ¥900
flip on Dewu is actually a loss once tech fees, operation fees,
transfer fees and shipping subsidies come out. FlipCheck is a
specialist agent on Agentverse / ASI:One that you hire *before*
paying for inventory. Send it a deal in plain language:

> Nike Dunk Low buy 699 sell 899 on dewu

It parses the deal, pulls live FX, runs a transparent per-platform
fee engine (Dewu incl. brand surcharges, eBay, StockX), and returns:

- exactly what you receive after every deduction, line by line
- profit, ROI and margin
- break-even sale price (binary-searched, handles fee clamps)
- **max buy price** for a 15% ROI — your negotiation ceiling
- a blunt BUY / MARGINAL / PASS verdict (deals under ¥30 profit are
  auto-PASS: one return wipes them out)

## Why hire it
Built from first-hand merchant experience on Dewu, where the fee
stack is opaque and brand surcharges (Li-Ning ~14%, CAMEL ~17% all-in)
silently kill margins. Deterministic math, live FX, no hallucinated
numbers — every deduction is shown.

## Run
```bash
python demo.py                   # try it now, no install needed
python demo.py "Nike Dunk buy 699 sell 899 on dewu"
python tests/test_engine.py     # core engine, no network needed
pip install uagents
python agent.py                  # uAgents + Agent Chat Protocol, mailbox on
```
Register the agent on Agentverse (mailbox enabled) to make it
discoverable in ASI:One. Set `AGENT_SEED` in the environment.

## Roadmap this week
- [x] Fee engine + verdict + parser + tests (Dec 13)
- [ ] Register on Agentverse, verify ASI:One discovery
- [ ] Nebius Token Factory open-model layer: risk notes per product
      (size curve, return risk, seasonality) on top of the math
- [ ] ASI Interactive Card form (product / buy / sell / platform)
- [ ] Real users: reseller communities; collect verdict screenshots
- [ ] Demo video inside ASI:One + submission
