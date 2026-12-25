# The post office

The report form in the game sends to this small script. It runs on Cloudflare Workers, checks what comes in and writes it into
the issue list of the game's GitHub page. Only the script knows the GitHub key. Nothing in this folder ends up in the game.

## Setting it up, once

You need Node.js on the PC. Open a terminal in this folder for steps 3 to 6.

1. **GitHub key.** On github.com: your picture > Settings > Developer settings > Personal access tokens > Fine-grained tokens >
   Generate new token. Repository access: "Only select repositories", and pick Grim-and-Garden. Permissions > Repository
   permissions > Issues: "Read and write". Nothing else. Copy the key; GitHub shows it once.
2. **Labels.** On the game's GitHub page: Issues > Labels. There must be three: `from the game`, `bug`, `idea`. Make the missing ones.
3. **Cloudflare.** Make a free account on cloudflare.com, then run `npx wrangler login` and allow it in the browser.
4. **Put it online:** `npx wrangler deploy`. At the end it prints the address, something like
   `https://grim-and-garden-post.<your name>.workers.dev`.
5. **Hand it the key:** `npx wrangler secret put GITHUB_KEY`, then paste the key from step 1. It is stored at Cloudflare only.
   Never write it into a file here.
6. **Tell the game:** put the address from step 4 into `ADDRESS` at the top of `ui/report.gd`. Until then a released game shows no
   button, and the developers' version writes reports into a file.
7. **Try it** with one report from the developers' version, then close that issue.

## The same without a terminal, in the browser (done like this on Dec 25, 2026)

Steps 1 and 2 as above. Then on Cloudflare: Workers & Pages > Create application > GitHub > this repository. Name `grim-and-garden-post`, no
build command, deploy command `npx wrangler deploy`, and under the advanced settings **root directory `relay`**. Without that the build looks at
the whole game and stops with "Could not detect a directory containing static files". Then Settings > Variables and Secrets > Add: type Secret,
name `GITHUB_KEY`. The address opened in a browser answers `{"error":"only reports"}`.

## Good to know

- The key runs out on the day you chose in step 1. Then the form says "The post office is having a bad day (502)". Make a new key and
  repeat step 5. The game needs no update.
- To stop all reports at once, delete the worker in the Cloudflare dashboard, or the key on GitHub.
- One sender gets two reports a minute through, everybody together twenty. Cloudflare counts that roughly and for each of its
  places, so a stubborn person can still make a mess; deleting the key ends it.
- The issue holds what the player typed and what the form shows: version, world, difficulty, graphics, graphics card, seed. The
  sender's address is only used for counting. The script neither keeps it nor passes it on.
- `tests/fake_relay.mjs` runs this same script on your own PC with a made-up GitHub, for the tests.
