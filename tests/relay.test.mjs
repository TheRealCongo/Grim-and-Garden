// The relay's rules, without any network: node --test tests/relay.test.mjs
import test from "node:test"
import assert from "node:assert"
import worker from "../relay/worker.js"

let sent = null
let status = 201
globalThis.fetch = async (url, options) => { sent = { url, options, issue: JSON.parse(options.body) }; return new Response('{"number": 7}', { status }) }
const yes = { limit: async () => ({ success: true }) }
const no = { limit: async () => ({ success: false }) }
const env = { GITHUB_KEY: "k", REPO: "a/b", EACH: yes, ALL: yes }
const post = (body, more = {}, method = "POST") => { sent = null; return worker.fetch(new Request("http://x/", { method, body: method === "POST" ? body : undefined, headers: { "CF-Connecting-IP": "203.0.113.9" } }), { ...env, ...more }) }
const letter = (more = {}) => JSON.stringify({ kind: "bug", text: "The turnip walked through a wall.", about: { version: "BETA 1.1", seed: "-12" }, ...more })

test("a good report becomes an issue", async () => {
  const answer = await post(letter())
  assert.equal(answer.status, 201)
  assert.deepEqual(await answer.json(), { number: 7 })
  assert.equal(sent.url, "https://api.github.com/repos/a/b/issues")
  assert.deepEqual(sent.issue.labels, ["from the game", "bug"])
  assert.equal(sent.issue.title, "Bug: The turnip walked through a wall.")
  assert.match(sent.issue.body, /seed: +-12/)
  assert.ok(!JSON.stringify(sent.issue).includes("203.0.113.9"), "the sender's address stays out of it")
})
test("names, links and formatting do nothing", async () => {
  await post(letter({ kind: "idea", text: "@somebody see https://bad.example and www.bad.example\n```\n# big [x](http://y) <img src=z> @org/team ![a](b)\u202e\u200b\u0000", about: { card: "```\n@me\n# hi", more: "secret" } }))
  const { title, body } = sent.issue
  assert.ok(!/@/.test(title + body) && !/:\/\/|www\./.test(title + body) && !/[\u202e\u200b\u0000]/.test(title + body))
  assert.equal(body.match(/```/g).length, 4, "the two blocks cannot be left")
  assert.ok(!/[<>[\]#*]/.test(title))
  assert.ok(!body.includes("secret"), "nothing but what is agreed")
})
test("sizes", async () => {
  assert.equal((await post(letter({ text: "short" }))).status, 400)
  assert.equal((await post(letter({ text: " \u200b".repeat(20) }))).status, 400)
  assert.equal((await post(letter({ text: "x".repeat(1000) }))).status, 201)
  assert.ok(sent.issue.title.length < 80 && sent.issue.body.split("\n").every(line => line.length <= 100))
  assert.equal((await post(letter({ text: "x".repeat(1001) }))).status, 413)
  assert.equal((await post("x".repeat(9000))).status, 413)
  assert.equal(sent, null)
})
test("rubbish", async () => {
  for (const body of ["", "no", "null", "[]", "7", letter({ kind: "toString" }), letter({ kind: ["bug"] }), letter({ text: 7 })]) assert.equal((await post(body)).status, 400, body)
  assert.equal((await post(null, {}, "GET")).status, 405)
  assert.equal((await post(letter({ about: null }))).status, 201)
})
test("limits, and what goes wrong", async () => {
  assert.equal((await post(letter(), { EACH: no })).status, 429)
  assert.equal((await post(letter(), { ALL: no })).status, 429)
  assert.equal((await post(letter(), { GITHUB_KEY: undefined })).status, 500)
  assert.equal((await post(letter(), { EACH: undefined })).status, 500)
  status = 401
  assert.equal((await post(letter())).status, 502)
  status = 201
})
