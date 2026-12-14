"""FlipCheck agent for Agentverse / ASI:One (Fetch.ai uAgents + ACP).

Run locally:  python agent.py
Register on Agentverse with mailbox enabled, then it is discoverable
in ASI:One. Set AGENT_SEED via environment; never commit it.
"""
import os

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)
from datetime import datetime, timezone
from uuid import uuid4

from flipcheck import check

agent = Agent(
    name="flipcheck",
    seed=os.environ.get("AGENT_SEED", "flipcheck-dev-seed-change-me"),
    port=8001,
    mailbox=True,
    publish_agent_details=True,
)

chat = Protocol(spec=chat_protocol_spec)


@chat.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id
        ),
    )
    text = "".join(
        item.text for item in msg.content if isinstance(item, TextContent)
    ).strip()
    reply = check(text) if text else (
        "I'm FlipCheck — hire me before you buy inventory. "
        "Send a deal like 'Nike Dunk buy 699 sell 899 on dewu' and I'll "
        "deduct platform fees, shipping and FX, then give you BUY or PASS "
        "plus the max price you should pay."
    )
    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=reply), EndSessionContent(type="end-session")],
        ),
    )


@chat.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"ack from {sender}")


agent.include(chat, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
