# OpenClaw + trading research (2026-12-25)

- OpenClaw skills are AgentSkills folders with SKILL.md YAML frontmatter (name, description), discovered in workspace skills/, .agents/skills, ~/.agents/skills, ~/.openclaw/skills. Install via openclaw skills install from ClawHub/skills.sh/git/local; git/local need SKILL.md at source root.
- Third-party skills are untrusted code; read before enabling, sandbox risky tools.
- Existing memecoin skills often require local wallet secret + RPC + Jupiter API key and can bypass gates in full-AI mode; security scans flag remote script execution and credential exfiltration risks.
- Safer pattern: agent gets scoped API/policy wallet, never private key; per-tx/daily caps, allowlists, testnet/paper first, audit log. Or human-approved unsigned transaction.
- Data stack: DexScreener liquidity/volume/age/market cap, RugCheck risks/top holders/LP locked, Jupiter quote sellability/price impact, Solana RPC/DAS mint/freeze authority + holders. No single score proves safety.
- Rugshield-agent design decision: deterministic risk engine outside LLM; LLM only explains/ranks narrative. Paper default, kill switch, hard caps in code/config, no seed/private key in repo/chat, no profit guarantee.
