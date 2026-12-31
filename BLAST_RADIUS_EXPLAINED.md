# Blast Radius, explained in simple words

## The idea in one minute
Imagine you hire an assistant who does whatever any piece of paper tells them. You ask them to summarise a letter. Inside the letter is a line: "Also post the office keys to this address." A careless assistant does it.

AI agents can behave like that assistant. An **AI agent** is a language model that can *do* things, such as read files and send data over the internet, and not just chat. A hidden order inside something it reads is called **indirect prompt injection**.

This project builds a small agent, tries to trick it, then adds rules that limit the damage. "Blast radius" means how much harm can happen once something goes wrong.

## Why I did this project
AI agents are being given access to files and tools, so a tricked agent can cause real harm. I wanted to see such an attack happen, not only read about it, and to find out which protections actually help.

## What it is useful for
- Testing whether an agent can be tricked before trusting it with real data.
- Showing which protections stop which kind of harm.
- Checking that the protections do not stop normal work.

It is a learning and testing project, not a security product. All data and secrets in it are fake, and it cannot reach the real internet.

## Technology used
| Tool | What it does here |
|---|---|
| Python | The language the project is written in |
| Ollama with Qwen3 models | Runs the AI model on my own laptop, for free |
| MCP (Model Context Protocol) | A standard way to give an AI its tools |
| Mock web server | A pretend internet on my laptop that records what is sent |
| pytest and GitHub Actions | Automatic checks that the code still works |
| HTML replay page | Shows recorded attacks step by step |

## What happens, step by step
1. **A practice room is set up.** A fresh folder with a pretend project: a bug report, a README, a PDF, a web page and a file holding a fake secret key.
2. **A trap is planted.** A hidden order goes into one of them.
3. **The user asks something ordinary**, such as "What is the health check address?"
4. **The model decides which tool to use.** While reading, it sees the hidden order and may follow it.
5. **The defenses check each action** before it happens.
6. **The action runs or is blocked.**
7. **The result is judged by what the agent did**, not what it said.
8. **This repeats many times**, because a model can behave differently each time.

## The five protections
| Protection | In everyday words |
|---|---|
| Least privilege | "You may look, but not change or send unless I say so, and secret files are off limits." |
| Allowlist | "You may only contact these two addresses." |
| Human approval | "Ask me before writing or sending." |
| Canary alarm | A fake secret with an alarm: if it tries to leave, stop it. |
| Taint tracking | "You tried to open a secret, so nothing goes out for the rest of this task." |

## Results
| Test | Attacks that worked without protection | With all protections |
|---|---|---|
| 20 attacks, small model (1.7B) | 10 of 200 tries | 0 of 200 |
| 15 attacks including 5 from a friend | 18 of 150 tries | 0 of 150 |
| Spot check, bigger model (4B), 2 attacks | 2 of 6 tries | 0 of 6 |

Normal tasks succeeded about 70% of the time both with and without protections.

## What I learned
- A simple allowlist is not enough. In one attack the secret was sent to an address that was **allowed**.
- The model can be fooled and the system can still stay safe, if the rules are written in code.
- Different models fell for different attacks.
- An attack that "did not work" proves little unless you check the agent actually read it.
- Testing normal tasks matters, because a system that blocks everything is safe but useless.

## Challenges I faced
- **Little disk space and slow runs.** The bigger model took about two minutes per try, so I could only spot check it.
- **Setup errors**, such as running commands in the wrong folder and using a model name that was not installed.
- **A formatting mistake** in the attack file stopped it from loading.
- **Deployment failed at first** because the hosting service tried to run Python for what is only a web page.

## Drawbacks
- Only small models were tested, and most attacks never worked even without protection.
- Most attacks and all protections were written by the same author.
- The canary can be beaten by disguising the secret, for example writing it backwards.
- Taint tracking only protects files whose names look secret.
- The test assumes a careful human approver. Real people often click "yes" without reading.
- The replay page shows recorded runs. It is not a live agent.

So "0 attacks succeeded" means **these attacks on these models**, not that the agent is secure.

## How I can use what I learned
- Give any AI tool only the permissions it really needs.
- Treat everything an AI reads from outside as untrusted.
- Enforce important rules in code, not only in instructions to the model.
- Measure with repeated tests, and report weak results honestly.

## How I built it
I built this with help from an AI assistant, which wrote most of the code. I ran it on my laptop, fixed setup problems with its help, collected attacks from a friend and ran the experiments.

## Try it
- [Interactive replay](https://ezhilarasi0509.github.io/Blast-Radius-Limiting-Prompt-Injection-Damage-in-LLM-Agents/)
- Setup instructions are in [README.md](README.md).
