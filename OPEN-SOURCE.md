# Open source contributions

Changes I've made to other people's projects. [Back to my profile](https://github.com/murshid440).

## Merged

### [aegis-stack](https://github.com/lbedner/aegis-stack)
Generate full-stack Python apps you can hand to an agent and still understand. FastAPI, AI agents, and a built-in control plane. Contributors and their agents welcome.

- [fix: refuse bad task-history paging with 422 instead of answering wrong rows](https://github.com/lbedner/aegis-stack/pull/3043), January 2027

### [db-aimirror-mcp](https://github.com/scalingwolf/db-aimirror-mcp)
Lets AI agents query a database safely, read-only by default.

- [check\_sql: hint when whole numbers are divided](https://github.com/scalingwolf/db-aimirror-mcp/pull/330), January 2027
- [check\_sql: hint when a LIKE pattern has no wildcard](https://github.com/scalingwolf/db-aimirror-mcp/pull/326), January 2027
- [Hide IBAN bank account numbers](https://github.com/scalingwolf/db-aimirror-mcp/pull/319), December 2026
- [fix: run\_quality\_rules respects MAX\_QUERY\_COST](https://github.com/scalingwolf/db-aimirror-mcp/pull/311), December 2026
- [Mask UK National Insurance numbers](https://github.com/scalingwolf/db-aimirror-mcp/pull/305), December 2026
- [fix(execute\_tx): do not leak SET into later calls](https://github.com/scalingwolf/db-aimirror-mcp/pull/296), December 2026
- [Stop CSV exports adding an apostrophe to negative numbers](https://github.com/scalingwolf/db-aimirror-mcp/pull/294), December 2026
- [Hide international phone numbers completely instead of leaving part showing](https://github.com/scalingwolf/db-aimirror-mcp/pull/280), December 2026
- [Hide Canadian Social Insurance numbers](https://github.com/scalingwolf/db-aimirror-mcp/pull/277), December 2026
- [Hide US Social Security numbers written with dashes](https://github.com/scalingwolf/db-aimirror-mcp/pull/271), December 2026

### [gsh-framework](https://github.com/sunilgentyala/gsh-framework)
Open-source hunt playbooks and a policy-driven Sentinel reference framework for detecting runaway AI agents, unauthorized tool calls, behavioral drift, DNS exfiltration, and poisoned MCP tools. MITRE ATLAS mapped.

- [\[docs\] Add sample benign and rogue MCP telemetry examples](https://github.com/sunilgentyala/gsh-framework/pull/31), December 2026

### [ai-support-agent](https://github.com/sentdm-examples/ai-support-agent)
AI support agent on WhatsApp and SMS using the Sent SDK and MCP server (Python, TypeScript)

- [fix(guard): block curly apostrophe action claims](https://github.com/sentdm-examples/ai-support-agent/pull/24), December 2026

### [mcp-gateway-registry](https://github.com/agentic-community/mcp-gateway-registry)
Enterprise-ready MCP Gateway \& Registry that centralizes AI development tools with secure OAuth authentication, dynamic tool discovery, and unified access for both autonomous AI agents and AI coding assistants. Transform scattered MCP server chaos into governed, auditable tool access with Keycloak/Entra integration.

- [fix(auth0): don't accept a non-200 token response as success](https://github.com/agentic-community/mcp-gateway-registry/pull/2237), December 2026

### [mcpfuzz](https://github.com/NAMAN-VERMA-02/mcpfuzz)
Tests the servers that give AI agents their tools for bugs and security holes.

- [Find leaked secrets even when they are hidden in base64 data](https://github.com/NAMAN-VERMA-02/mcpfuzz/pull/24), December 2026

## Waiting for review

### [openlibrary](https://github.com/internetarchive/openlibrary)
One webpage for every book ever published!

- [Return 404 when check-in event belongs to another work](https://github.com/internetarchive/openlibrary/pull/15639)

### [free-model-aggregator](https://github.com/AryanPatelx/free-model-aggregator)
Zero-dependency Node.js 24 loopback proxy that translates OpenAI/Anthropic/Gemini wires and auto-fails over across free LLM tiers (OpenRouter :free, Groq, Cerebras, Gemini, Ollama) - plus a daily free models \& credits directory.

- [fix(wire): fall back when an Anthropic tool\_use id is blank](https://github.com/AryanPatelx/free-model-aggregator/pull/125)

### [repowise](https://github.com/repowise-dev/repowise)
More than a code graph - an open source index that joins your code to its past bugs, related changes, team decisions and production errors. For Claude Code, Codex, Cursor and any MCP client. Runs locally.

- [test: stop OPENAI\_BASE\_URL leaking between tests](https://github.com/repowise-dev/repowise/pull/9007)

### [fastagentic](https://github.com/neul-labs/fastagentic)
Build agents with any framework. Ship them with FastAgentic.

- [fix(pydanticai): restore checkpoint message history as ModelMessage objects](https://github.com/neul-labs/fastagentic/pull/165)

### [oauthlib](https://github.com/oauthlib/oauthlib)
A generic, spec-compliant, thorough implementation of the OAuth request-signing logic

- [ci: test built distributions before publishing](https://github.com/oauthlib/oauthlib/pull/1040)

### [skills](https://github.com/getsentry/skills)
Agent Skills used by the Sentry team for development.

- [fix(skill-scanner): flag homoglyph characters in check\_obfuscation](https://github.com/getsentry/skills/pull/206)

### [todoman](https://github.com/pimutils/todoman)
A to-do list for the command line, built on the standard calendar format.

- [Let people choose the symbol that marks a repeating task](https://github.com/pimutils/todoman/pull/620)

### [manubot](https://github.com/manubot/manubot)
Writes academic papers with automatic citations.

- [Export citations as plain YAML that any safe reader accepts](https://github.com/manubot/manubot/pull/392)

### [khard](https://github.com/lucc/khard)
An address book for the command line.

- [Accept a contact that has only a display name](https://github.com/lucc/khard/pull/367)
