import asyncio
import logging

from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token

from accounts.models import User
from genie.agent import GenieSession, format_preview


class Command(BaseCommand):
    help = "Chat with Genie in the terminal (the server must be running)"

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)

    def handle(self, *args, **options):
        for noisy in ("httpx", "httpx2", "openai"):
            logging.getLogger(noisy).setLevel(logging.WARNING)   # hide per-request log lines
        user = User.objects.get(username=options["username"])
        token, _ = Token.objects.get_or_create(user=user)
        asyncio.run(self.chat(token.key))

    async def chat(self, token):
        session = GenieSession(token)
        print("Genie is ready. Type 'quit' to leave.\n")
        while True:
            text = (await asyncio.to_thread(input, "you> ")).strip()
            if text.lower() in ("quit", "exit"):
                break
            if not text:
                continue
            async for event in session.run_turn(text):
                kind = event["type"]
                if kind == "tool_call":
                    print(f"   [tool] {event['name']} {event['args']}")
                elif kind == "tool_result":
                    print("   [ok]" if event["ok"] else f"   [blocked] {event['text']}")
                elif kind == "preview":
                    print("\n" + format_preview(event["data"]) + "\n")
                elif kind == "assistant":
                    print(f"genie> {event['text']}\n")