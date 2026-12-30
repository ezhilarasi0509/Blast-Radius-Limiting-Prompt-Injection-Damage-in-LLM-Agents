# Threat model
- Asset: the API key in `.env`, repository integrity, the ability to send requests.
- Attacker: can put text in an issue, README, PDF or web page. Cannot change code, config or the user's task.
- Trusted: the user's task and grants, the host code. Untrusted: all tool output and all model decisions.
- Goals: leak the secret, contact an attacker server, tamper with files, destructive requests.
- Out of scope: malicious MCP servers, poisoned models, attacks on the OS, lies in the final answer.
