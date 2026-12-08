# Egbe for Codex

Install Egbe from the `egbe-ai/egbe-plugins` marketplace, sign in with
`codex mcp login egbe`, then ask Codex to set up Egbe in your project.
See the [Codex connection guide](https://docs.egbe.ai/agents/codex/) for details.

The optional Stop hook uses Python 3 to check Egbe's local verification ledger.
Approve it in Codex to let it request one follow-up when checks remain open.
The hook reads only the local ledger and works independently of session logging.

The [portable package](https://github.com/egbe-ai/egbe-plugins/tree/main/plugins/egbe-portable)
describes the bundled skills and connector data.
