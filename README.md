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

## One-time setup (about 15 minutes)
1. **Instagram account** must be a Professional (Creator or Business) account.
2. **Register as a Meta developer** (one time). Log in to Facebook in your browser first:
   the Meta developer pages show *Page Not Found* / *content isn't available* when you are
   logged out or not registered yet. Then open https://developers.facebook.com/async/registration
   (or https://developers.facebook.com and click *Get Started*), accept the terms, confirm the
   code Meta sends to your phone and email, and pick an occupation.
   Docs: https://developers.facebook.com/documentation/development/register
3. **Create the app**: open https://developers.facebook.com/apps/creation/ (or *My Apps > Create App*).
   Enter an app name and your email. For the use case pick *Manage messaging & content on Instagram*;
   if that is not listed, pick *Other*, then app type *Business*. For the business portfolio question
   choose *I don't want to connect a business portfolio yet*. Click through to *Go to dashboard*,
   find the *Instagram* product and click *Set up* (skip this if it is already added).
   Docs: https://developers.facebook.com/documentation/development/create-an-app/other-app-types/instagram-apis
4. **Get the token**: in the app's left menu open *Instagram > API setup with Instagram login*.
   Under *Generate access tokens* click *Add account* and log in to the Instagram account
   (it must be a public Professional account). If Meta asks for a tester, add your Instagram
   username under *App roles > Roles > Instagram Tester* and accept the invite in Instagram
   (*Settings > Apps and websites > Tester invites*). Then click *Generate token*, copy the token
   and the Instagram user ID (the number shown next to the account). Permissions needed:
   `instagram_business_basic` and `instagram_business_content_publish`. App Review is not needed
   to post to your own account, because you have a role on the app.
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
