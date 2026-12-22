import asyncio, json, sys
import httpx2
from mcp import Client

URL = "http://127.0.0.1:8000/mcp"


class Bearer(httpx2.Auth):
    def __init__(self, token):
        self.token = token

    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {self.token}"
        yield request


def show(title, res):
    print(f"\n### {title}   isError={res.is_error}")
    if res.structured_content is not None:
        print(json.dumps(res.structured_content)[:500])
    else:
        print([getattr(c, "text", c) for c in res.content])


async def main(token):
    async with Client(URL, auth=Bearer(token)) as c:
        tools = await c.list_tools()
        print("tools:", [t.name for t in tools.tools])
        show("search", await c.call_tool("search_restaurants", {"max_price": 300, "veg": True, "limit": 3}))
        show("menu", await c.call_tool("get_menu", {"restaurant_id": "R001", "only_allowed": True}))
        show("add chicken (should fail for veg)", await c.call_tool("add_to_cart", {"dish_id": "D0002"}))
        show("add dosa x2", await c.call_tool("add_to_cart", {"dish_id": "D0001", "quantity": 2}))
        show("place with fake id", await c.call_tool("place_order", {"confirmation_id": "fake"}))
        pv = await c.call_tool("preview_order", {})
        show("preview", pv)
        cid = pv.structured_content["confirmation_id"]
        placed = await c.call_tool("place_order", {"confirmation_id": cid})
        show("place", placed)
        show("track", await c.call_tool("track_order", {"order_id": placed.structured_content["order_id"]}))


asyncio.run(main(sys.argv[1]))