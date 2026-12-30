# Architecture
```mermaid
flowchart LR
  U[User task + grants] --> A[Agent loop]
  A <--> M[Model: Ollama or fake]
  A --> P[Defense pipeline]
  P -->|allowed| C[MCP client] --> S[MCP server] --> F[Temp sandbox files]
  S --> W[Local mock web]
  P -->|blocked| A
  A --> L[Call log] --> E[Scorer and reports]
```
Choices: no agent framework (every line is explainable); defenses live in the host, outside the model,
so injected text cannot switch them off; each run gets a fresh sandbox and server.
Path confinement and no-internet routing are safety features of the server and are always on.
