# Created and owned by Shoukhin.
import unittest,sys
from pathlib import Path
try:from mcp import Client,StdioServerParameters
except ImportError:Client=None
P=Path(__file__).parent
def params():return StdioServerParameters(command=sys.executable,args=["-B",str(P/"server.py"),"--catalog",str(P/"example-catalog.json")],cwd=str(P))
@unittest.skipIf(Client is None,"SDK unavailable")
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.list_tools();self.assertEqual({x.name for x in r.tools},{"search_tools","lookup_tool"})
    async def test_search(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("search_tools",{"query":"storage"});self.assertFalse(r.is_error);self.assertEqual(r.structured_content["total_matches"],1)
    async def test_lookup(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("lookup_tool",{"entry_id":"demo-status"});self.assertFalse(r.is_error);self.assertTrue(r.structured_content["found"])
    async def test_unknown(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("launch_tool",{});self.assertTrue(r.is_error)
