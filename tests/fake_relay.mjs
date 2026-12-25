// The relay's own script (relay/worker.js) on this PC, with a made-up GitHub behind it. Nothing leaves the machine.
//   node tests/fake_relay.mjs <port> <file for what GitHub would have got>
// /ok works, /limit has seen too many, /broken has a wrong key, /silent never answers, /rubbish answers nonsense.
// Ends by itself after ten minutes, or on /stop.
import { createServer } from "node:http"
import { writeFileSync } from "node:fs"
import worker from "../relay/worker.js"

const [port, file] = process.argv.slice(2)
let number = 40
const got = []
let refuse = false

globalThis.fetch = async (url, options) => {
  if (refuse) return new Response("{}", { status: 401 })
  got.push({ url: String(url), headers: options.headers, issue: JSON.parse(options.body) })
  writeFileSync(file, JSON.stringify(got, null, 2))
  return new Response(JSON.stringify({ number: ++number }), { status: 201 })
}

createServer(async (request, response) => {
  if (request.url === "/stop") { response.end("bye"); process.exit(0) }
  if (request.url === "/silent") return
  if (request.url === "/rubbish") { response.end("<html>welcome to the hotel network</html>"); return }
  const parts = []
  for await (const part of request) parts.push(part)
  refuse = request.url === "/broken"
  const always = { limit: async () => ({ success: true }) }
  const never = { limit: async () => ({ success: false }) }
  const answer = await worker.fetch(new Request("http://relay/", { method: request.method, headers: { "Content-Type": "application/json" }, body: request.method === "POST" ? Buffer.concat(parts) : undefined }),
    { GITHUB_KEY: "a made-up key", REPO: "nobody/nothing", EACH: request.url === "/limit" ? never : always, ALL: always })
  response.writeHead(answer.status, { "Content-Type": "application/json" })
  response.end(await answer.text())
}).listen(Number(port), "127.0.0.1", () => console.log("listening"))
setTimeout(() => process.exit(0), 600000).unref()
