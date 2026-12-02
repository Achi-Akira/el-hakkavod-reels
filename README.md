# el-hakkavod-reels

A free, serverless Instagram reel scheduler that runs on GitHub Actions.
Videos are hosted on this repo's GitHub Pages site, and a workflow publishes them
to Instagram at the times in `schedule.json`. No paid service, no computer left on.

## How it works
1. Put the finished video in `v/` and add an entry to `schedule.json`
   (`at` is the post time with its UTC offset, e.g. `2026-12-03T09:00:00-06:00` for 9 AM Central).
2. Every 15 minutes `.github/workflows/post.yml` checks for posts whose time has passed,
   publishes them through Instagram's official API, records the permalink in `schedule.json`
   and deletes the video file.
3. Statuses: `scheduled` (will post), `posted`, `failed` (3 failed tries), `missed`
   (more than 6 hours late), `check` or `paused` (left alone).

## One-time setup (about 10 minutes)
1. **Instagram account** must be a Professional (Creator or Business) account.
2. **Meta developer app**: go to https://developers.facebook.com/apps, click *Create app*,
   choose the use case *Manage messaging & content on Instagram*, and finish creating it.
3. **Add yourself as a tester**: in the app, open *App roles > Roles*, add your Instagram
   username as an *Instagram Tester*, then accept the invite in Instagram
   (*Settings > Apps and websites > Tester invites*).
4. **Get the token**: in the app, open *Instagram > API setup with Instagram login*,
   click *Add account*, log in, then *Generate token*. Copy the token and your Instagram
   user ID shown there. Permissions needed: `instagram_business_basic` and
   `instagram_business_content_publish`.
5. **Add repo secrets** (*Settings > Secrets and variables > Actions > New repository secret*):
   - `IG_ACCESS_TOKEN`: the token
   - `IG_USER_ID`: the Instagram user ID
   - optional `GH_PAT`: a fine-grained GitHub token with *Secrets: read and write* on this repo,
     so the token refresh workflow can keep `IG_ACCESS_TOKEN` alive past 60 days.
6. **GitHub Pages**: *Settings > Pages > Deploy from a branch > main / (root)*.
7. Test: *Actions > Post scheduled reels > Run workflow* with *dry run* ticked.

Never commit tokens to the repo. They only go in Actions secrets.

## Use it for your own account
Fork this repo, empty `v/` and `schedule.json`, and follow the setup above with your own app.
