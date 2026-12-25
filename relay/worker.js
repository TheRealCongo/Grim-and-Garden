// The post office of Grim & Garden: takes a report from the game and writes it into the issue list on GitHub.
// Runs as a Cloudflare Worker. The GitHub key is the secret setting GITHUB_KEY and appears in no file. See README.md.

const MOST_BYTES = 8192
const SHORTEST = 10
const LONGEST = 1000
const KINDS = { bug: "Bug", idea: "Idea" }
const ABOUT = ["version", "world", "difficulty", "graphics", "engine", "card", "seed"]

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return say(405, { error: "only reports" })
    if (!env.GITHUB_KEY || !env.REPO || !env.EACH || !env.ALL) return say(500, { error: "not set up" })
    // the sender's address is only used to count with; it is not kept and not passed on
    const from = request.headers.get("CF-Connecting-IP") || "unknown"
    if (!(await env.EACH.limit({ key: from })).success || !(await env.ALL.limit({ key: "all" })).success)
      return say(429, { error: "too many" })

    const raw = await read(request)
    if (raw === null) return say(413, { error: "too large" })
    let letter
    try { letter = JSON.parse(raw) } catch { return say(400, { error: "not a report" }) }
    if (letter === null || typeof letter !== "object" || typeof letter.kind !== "string" || !Object.hasOwn(KINDS, letter.kind) || typeof letter.text !== "string")
      return say(400, { error: "not a report" })
    if ([...letter.text].length > LONGEST) return say(413, { error: "too long" })
    const text = harmless(letter.text)
    if (text.length < SHORTEST) return say(400, { error: "too short" })

    const about = letter.about !== null && typeof letter.about === "object" ? letter.about : {}
    const facts = ABOUT.map(what => `${(what + ":").padEnd(12)}${oneLine(about[what], 120) || "not said"}`)
    const answer = await fetch(`https://api.github.com/repos/${env.REPO}/issues`, {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${env.GITHUB_KEY}`,
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "grim-and-garden-relay",
      },
      body: JSON.stringify({
        title: `${KINDS[letter.kind]}: ${oneLine(letter.text, 70)}`,
        body: "Sent with the form in the game.\n\n" + block(text) + "\n\n" + block(facts.join("\n")),
        labels: ["from the game", letter.kind],
      }),
    })
    if (answer.status !== 201) {
      console.log("GitHub said", answer.status)
      return say(502, { error: "not written down" })
    }
    return say(201, { number: (await answer.json()).number })
  },
}

function say(status, what) {
  return new Response(JSON.stringify(what), { status, headers: { "Content-Type": "application/json" } })
}

// The body as text, or null as soon as it is too large, whatever its header claims.
async function read(request) {
  if (!request.body) return ""
  const parts = []
  let size = 0
  for await (const part of request.body) {
    size += part.length
    if (size > MOST_BYTES) return null
    parts.push(part)
  }
  const all = new Uint8Array(size)
  let at = 0
  for (const part of parts) { all.set(part, at); at += part.length }
  return new TextDecoder().decode(all)
}

// Nobody gets called, nothing can be clicked, nothing gets formatted, and nothing invisible stays in it.
function harmless(text) {
  return text.normalize("NFC")
    .replace(/\r\n?/g, "\n")
    .replace(/[^\P{C}\n]/gu, "")
    .replace(/@/g, "(at)")
    .replace(/:\/\//g, ": //")
    .replace(/www\./gi, "www .")
    .replace(/`/g, "'")
    .replace(/\n{3,}/g, "\n\n")
    .trim()
}

function oneLine(text, longest) {
  if (typeof text !== "string") return ""
  const line = harmless(text).replace(/\s+/g, " ").replace(/[<>[\]*_#|\\]/g, "")
  const letters = [...line]
  return letters.length > longest ? letters.slice(0, longest - 3).join("") + "..." : line
}

// As it was typed, in a code block, where GitHub leaves everything alone. Long lines are broken so that they can be read.
function block(text) {
  const lines = text.split("\n").flatMap(line => line.match(/.{1,96}(?:\s|$)|.{1,96}/gu) || [""])
  return "```text\n" + lines.map(line => line.trimEnd()).join("\n") + "\n```"
}
