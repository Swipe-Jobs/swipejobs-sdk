import readline from "node:readline";

export const DEFAULT_MCP_URL = "https://swipejobs.ru/mcp";

/**
 * Zero-dependency stdio MCP bridge forwarding JSON-RPC 2.0 lines to https://swipejobs.ru/mcp.
 * @param {string} [mcpUrl]
 */
export async function runStdioBridge(mcpUrl, apiKey) {
  const endpoint = (mcpUrl || process.env.SWIPEJOBS_MCP_URL || DEFAULT_MCP_URL).trim();
  const key = (apiKey !== undefined ? apiKey : process.env.SWIPEJOBS_API_KEY || "").trim() || null;
  let sessionId = null;

  const rl = readline.createInterface({
    input: process.stdin,
    crlfDelay: Infinity,
  });

  for await (const rawLine of rl) {
    const line = rawLine.trim();
    if (!line) continue;

    let payload;
    try {
      payload = JSON.parse(line);
    } catch {
      process.stdout.write(
        JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }) + "\n"
      );
      continue;
    }

    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json",
      "User-Agent": "swipejobs-node-mcp/0.1.1",
    };
    if (key) headers["X-API-Key"] = key;
    if (sessionId) headers["Mcp-Session-Id"] = sessionId;

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
      });
      const sid = res.headers.get("mcp-session-id");
      if (sid) sessionId = sid;
      if (res.status === 202) continue;
      const text = (await res.text()).trim();
      if (text) {
        process.stdout.write(text + "\n");
      }
    } catch (err) {
      if (payload && typeof payload === "object" && payload.id !== undefined && payload.id !== null) {
        process.stdout.write(
          JSON.stringify({
            jsonrpc: "2.0",
            id: payload.id,
            error: { code: -32000, message: err instanceof Error ? err.message : String(err) },
          }) + "\n"
        );
      }
    }
  }
}
