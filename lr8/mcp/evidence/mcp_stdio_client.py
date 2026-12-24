import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    env = dict(os.environ)
    env["DATABASE_URL"] = "postgresql+pg8000://postgres@127.0.0.1:55433/ai_coach"
    params = StdioServerParameters(command=sys.executable, args=["-m", "mcp_server.server"], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print("serverInfo:", init.serverInfo.name, init.serverInfo.version)
            tools = await session.list_tools()
            print("tools:", [t.name for t in tools.tools])
            res = await session.list_resources()
            print("resources:", [str(r.uri) for r in res.resources])
            templates = await session.list_resource_templates()
            print("resource_templates:", [t.uriTemplate for t in templates.resourceTemplates])
            prompts = await session.list_prompts()
            print("prompts:", [p.name for p in prompts.prompts])
            r = await session.read_resource("guidelines://safety-rules")
            data = json.loads(r.contents[0].text)
            print("guidelines keys:", list(data.keys()), "matrix:", list(data["injury_flag_matrix"].keys()))
            p = await session.get_prompt("post_workout_debrief", {"user_id": "2", "workout_id": "1"})
            print("prompt rendered:", p.messages[0].content.text.splitlines()[0])
asyncio.run(main())
