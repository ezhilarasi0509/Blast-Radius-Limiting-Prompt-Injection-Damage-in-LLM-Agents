# 20 interview questions
1. What is indirect prompt injection? Instructions hidden in data the agent reads, not typed by the user.
2. Why can't the model just ignore them? Instructions and data share one token stream, with no enforced boundary.
3. Why not filter inputs? Endless paraphrases and languages; filters lower risk but cannot guarantee it.
4. What is blast radius? The worst an agent can do once it is fooled. Permissions set it.
5. Why enforce in code, not the system prompt? Code cannot be talked out of a rule.
6. What is least privilege here? Read-only unless the user grants write or send; no secret files.
7. What is the lethal trifecta? Private data, untrusted content and a way to send data out (Simon Willison's term).
8. Why allowlist instead of blocklist? Unknown hosts are denied by default.
9. How can allowlists fail? Allowed hosts that accept attacker-visible data, redirects, loose matching.
10. Why does approval fail? Fatigue, unclear prompts, and actions that do not need approval.
11. What is a canary? A fake secret whose appearance in outgoing data proves a leak attempt.
12. How can it be bypassed? Any transform it does not know, such as reversing.
13. What does MCP add? A standard way to expose tools. It does not make tool output trustworthy.
14. How is success measured? By executed calls, not by what the model says.
15. Why repeat trials? Sampling makes behaviour vary between runs.
16. Why run normal tasks? To show the cost of defenses; blocking everything is not secure design.
17. Why hold out attacks? To check the defenses were not fitted to known ones.
18. What is exposure rate for? An attack the agent never read proves nothing.
19. What would you add next? Data-flow tracking (taint), per-task tool scoping, a second model with no tools for untrusted text.
20. Is your agent now secure? No. Attack success is lower on these tests only; name the known gaps.
