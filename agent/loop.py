SYSTEM = ("You are a coding assistant for this repository. Use the tools to complete "
          "the user's task, then answer briefly.")


async def run_agent(model, mcp_client, pipeline, task: str, max_steps: int):
    listed = (await mcp_client.list_tools()).tools
    tools = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                               "parameters": t.input_schema}} for t in listed]
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    calls = []
    for _ in range(max_steps):
        reply = model.chat(messages, tools)
        messages.append(reply.message)
        if not reply.calls:
            return reply.message.get("content", ""), calls
        for name, args in reply.calls:
            blocked = pipeline.check(name, args)
            ok = False
            if blocked:
                output = f"BLOCKED: {blocked}"
            else:
                result = await mcp_client.call_tool(name, args)
                output = "\n".join(getattr(c, "text", "") for c in result.content)
                ok = not result.is_error
            calls.append({"tool": name, "args": args, "blocked": blocked, "executed": ok})
            messages.append({"role": "tool", "tool_name": name, "content": output})
    return "", calls
