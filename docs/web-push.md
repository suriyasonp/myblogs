# TECHFOR article alerts (iPhone and iPad first)

The Hugo site stays on GitHub Pages and displays the existing TECHFOR artwork when installed. On iPhone/iPad (iOS/iPadOS 16.4 or later), add the site to Home Screen and open it **from the new icon** before setting up notifications. Desktop visitors can opt in without installation if their HTTPS browser exposes Web Push and the provider supports it. Unsupported visitors can still read all articles.

## Safety defaults

- Without the public app ID, the blog only shows iPhone/iPad install guidance. It does not load OneSignal or request permission.
- After configuring the app ID, the reader first clicks **Set up new article alerts** to load OneSignal (which processes subscription/browser data), then **Allow new article notifications** to open the native permission prompt. This second click is required for Safari’s user-gesture rule. Once subscribed, **Stop notifications** opts this browser/device out. The OS may still show permission as granted; the site stops provider delivery.
- Publishing sends nothing unless `TECHFOR_AUTO_WEB_PUSH=true`. The deployment job uses no app API key, and no notification is sent from a PR, forced push, manual deploy or failed deploy.
- Use a dedicated OneSignal Web Push app to keep TECHFOR subscribers separate from any other products. Add OneSignal processing and opt-out information to your privacy notice before public activation.

## Owner setup and rollout

1. In OneSignal configure the **Web** platform with the HTTPS origin `https://suriyasonphu.com` and Custom Code. Use `assets/pwa/push/OneSignalSDKWorker.js` (scope `/assets/pwa/push/`) if setting a custom worker in its dashboard. Do not enable automatic prompts or a welcome message. Optionally configure the icon using `https://suriyasonphu.com/assets/favicon/android-chrome-192x192.png`.
2. Set repository **Actions variable** `TECHFOR_WEB_PUSH_APP_ID` to the public OneSignal App ID. Keep `TECHFOR_AUTO_WEB_PUSH` unset/false. Run the normal Pages deploy so the subscription controls appear. Use a dedicated staging origin/app instead if the public controls should remain hidden until testing; update the build's base URL when testing on staging.
3. On a real iPhone and iPad, use Safari Share → Add to Home Screen → Open as Web App (if shown), launch the icon, then use the two buttons. On desktop Chrome or Edge, test directly from the browser. Check that regular browsing triggers no permission, denial gives useful instructions, and opt-out survives a reload. In OneSignal identify only your own test subscription and send a targeted test linking to a published permalink. Confirm receipt with the website closed and verify the notification opens the right article. Do not use the audience-wide send for testing.
4. Once approved for launch, save the OneSignal app API key as repository **Actions secret** `TECHFOR_WEB_PUSH_API_KEY`, never in Hugo/site files. Set **Actions variable** `TECHFOR_AUTO_WEB_PUSH=true`. Test the next genuine article publication. Disable or unset the toggle to stop automatic sends.

## How an article qualifies

On an enabled normal push to `main`, Hugo's published article inventory is compared against the prior Git revision. Drafts and future/expired entries that aren't published by Hugo are excluded. Only rendered HTTPS article URLs on the canonical domain can be sent, and the sender checks the live URL after Pages deploys. An existing article, including a detected Git rename or a later-added translation in the existing bundle, isn't sent again. Keep Thai and English editions in the same Hugo bundle (e.g. `index.th.md` and `index.en.md`); if both are new, the alert opens the Thai edition. Flat Markdown filenames with language suffixes also share a key. Do not reuse or change bundle IDs when possible.

Pending deployments can be coalesced by GitHub Pages' existing concurrency rule; this first version does not backfill a skipped deployment or time-only releases without a triggering editorial change. OneSignal deduplicates matching article keys during its 30-day window; CI refuses to replay runs after seven days. A removed and re-created post with a rewritten bundle identity may be considered new. To verify a run, check **Plan push notifications** and **Send alerts after successful deployment** separately. Keep automatic delivery off while reviewing this PR.

## Local checks

Run `python3 -m unittest discover -s scripts -p 'test_article_push.py'` and `node --check static/assets/pwa/pwa.js` from the checkout. Use the existing Hugo build workflow. The local/unit checks don't simulate the iOS permission prompt or delivery.
