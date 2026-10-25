# Measuring BROSKIS performance on real Android phones we don't own

Research for issue #9 · 2026-10-25 · sources checked on that date.
**Decision it unblocks:** the *measurement step* and the *performance budget* of the v1 spec (wayfinder map #1).
Background: `reports/R1-portage-android.md` §2 and "Incertain" #1-3, `reports/R7-defauts-avant-store.md` #19-25.

## TL;DR

- **One measuring tool, several ways to reach the phone.** We already have the measuring tool: `tools/perf/saccades.mjs`. It injects a `requestAnimationFrame` frame-time recorder and a `longtask` observer, starts a match through `gameHooks`, and computes the average frame rate, the 1 % low, the worst frame and the number of tasks over 50 ms. Today it drives desktop Chromium. Playwright's experimental Android API can attach the same page object to **an Android WebView over ADB** ([playwright.dev/docs/api/class-android](https://playwright.dev/docs/api/class-android), [class-androidwebview](https://playwright.dev/docs/api/class-androidwebview)). So any service that gives us **ADB** (the Android debug bridge, a command-line link to the phone) gives us the same numbers as the desktop bench.
- **Recommended main path: Google's Android Device Streaming.** It is free for 30 min per month on a no-cost Firebase project, then $0.15/min. The phones are real, the catalog includes Galaxy A13/A15/A16, moto g24/g53 and Nord CE 2 Lite, and ADB runs on our own PC, so an agent can drive the whole run.
- **Recommended for regression runs: a Firebase Test Lab *game loop***. It is free for 5 runs per day on physical phones. Its built-in frame-rate metric doesn't see a WebView, so the game logs its own numbers to logcat (the Android system log). Test Lab is **deprecated and shuts down on 2027-09-30**, which is enough for v1. Its replacement, Developer Device Platform, is in preview and doesn't list game loops yet.
- **Free backup: Samsung Remote Test Lab** (free daily credits, ADB through its Remote Debug Bridge). Its weakness: Galaxy phones only, booked by hand.
- **Not worth it for measuring:**
  - **BrowserStack, AWS Device Farm, LambdaTest/TestMu AI:** paid after a small trial, with few or unverified mid-range phones. BrowserStack's rendering metrics are built around 60 fps, not our 30 fps target.
  - **The Play pre-launch report:** use it as the final gate (crashes, cold start), not as our frame-rate gauge.

## How the measurement works (same for every option)

1. **Build:** a debug APK, or a "perf" flavour of the Capacitor build. Capacitor turns on WebView debugging automatically in development builds (`webContentsDebuggingEnabled`, [capacitorjs.com/docs/config](https://capacitorjs.com/docs/config)). Chrome only lists WebViews where the app called `WebView.setWebContentsDebuggingEnabled(true)`, and that is independent of the manifest's `debuggable` flag ([developer.chrome.com/docs/devtools/remote-debugging/webviews](https://developer.chrome.com/docs/devtools/remote-debugging/webviews)).
2. **Drive (when ADB is available):**
   - `adb install`, then launch the app;
   - Playwright `_android.devices()` → `device.webView({ pkg })` → `page()`;
   - inject the `saccades.mjs` recorder, call `gameHooks.startMatch(...)`, wait N seconds, read `window.__mes`.

   It is the same code path as the desktop bench, so numbers compare 1:1 with R7 #19.
3. **Drive (no ADB, batch services):** the game runs the scenario itself, then prints one JSON summary line with `console.log`.
   - Capacitor forwards console output to logcat when `loggingBehavior` allows it. The default is debug builds only; `'production'` turns it on in all builds ([capacitorjs.com/docs/config](https://capacitorjs.com/docs/config)).
   - Every batch service below returns the logcat.
4. **Check against the system, if needed:** `adb shell dumpsys SurfaceFlinger --timestats -enable/-dump` gives a histogram of the time between two displayed frames, and an average frame rate, for each screen layer. It doesn't depend on our JS ([developer.android.com/topic/performance/vitals/slow-session](https://developer.android.com/topic/performance/vitals/slow-session)). Not yet tried on a WebView layer (see Uncertain).
5. **Load time:**
   - a `performance.now()` mark at "ready" and at "first fight frame", logged like the rest;
   - plus Android's cold start, read from `adb shell am start -W`, or from Test Lab's "App startup time".

## Comparison

| Option | Price / free tier | Real mid-range phones (examples) | Frame timings from our WebView | Can an agent drive it? |
|---|---|---|---|---|
| **Android Device Streaming** (Google, via Android Studio or the `android device remote` CLI) | **30 free min / project / month** on Spark (free plan, no card). Blaze (pay-as-you-go plan): same 30 min, then **$0.15/min** ([quotas](https://firebase.google.com/docs/test-lab/usage-quotas-pricing)) | Catalog marked "Streaming": Galaxy A13, A15, A16, A32, A52 5G; moto g24, g53 5G, g(9) play, g 5G 2022; OnePlus Nord CE 2 Lite; realme C53 ([catalog](https://docs.cloud.google.com/developer-device-platform/device-catalog)) | **Yes, full.** ADB over SSL to our PC ([android-device-streaming](https://developer.android.com/studio/run/android-device-streaming)), so Playwright/CDP, Chrome tracing and `dumpsys` all work | **Yes**: CLI reservation, plus Google's DDP agent skill that reserves devices and runs shell commands ([agent-skill](https://docs.cloud.google.com/developer-device-platform/agent-skill)). Adem logs in to gcloud once |
| **Firebase Test Lab · game loop** | Spark: **5 physical + 10 virtual runs/day**. Blaze: 30 free physical min/day, then **$5/h per phone** ([quotas](https://firebase.google.com/docs/test-lab/usage-quotas-pricing)) | Same Google lab ("Automation" column): also Galaxy A10, A12, A25, A54, moto g54, Nord CE 3 Lite | **Our own logs only.** Test Lab's FPS metric "requires … a SurfaceView" ([analyzing-results](https://firebase.google.com/docs/test-lab/android/analyzing-results)), and a WebView isn't one. Game loop: intent `com.google.intent.action.TEST_LOOP` + scenario number, a result file at `launchIntent.getData()`, logcat captured ([game-loop](https://firebase.google.com/docs/test-lab/android/game-loop)) | **Yes**: `gcloud firebase test android run --type=game-loop --device model=…`, results in Cloud Storage |
| ↳ **Developer Device Platform** (Test Lab's successor) | Preview. Needs "a paid Google Cloud account" ([overview](https://docs.cloud.google.com/developer-device-platform/overview)) | Same catalog, 270 configurations | Device Run accepts only instrumentation and *Android executable* in preview, **no game loop** ([migrate](https://docs.cloud.google.com/developer-device-platform/device-run/migrate)). An executable shell script can launch the app and pull logcat, `dumpsys` and `bugreport` ([android-executable](https://docs.cloud.google.com/developer-device-platform/device-run/android-executable)) | Yes (`gcloud beta device-run`). This is where we move after v1 |
| **Samsung Remote Test Lab** | Free: virtual credits, "10 credits once per day" ([Samsung blog 2023](https://developer.samsung.com/sdp/blog/en/2023/11/16/testing-watch-faces-in-remote-test-lab-through-watch-face-studio)) | Galaxy range only; mid-range availability not checked (the public page highlights flagships) ([remote-test-lab](https://developer.samsung.com/remote-test-lab)) | **Yes**: the Remote Debug Bridge gives `adb connect localhost:<port>` ([RDB blog](https://developer.samsung.com/remote-test-lab/blog/en/2022/07/13/connect-to-devices-on-remote-test-lab-using-rdb-in-android-studio)), so the same Playwright path works | Partly: booking happens by hand in the web client, then an agent can work over ADB |
| **Play Console pre-launch report** | Free with a Play developer account | Chosen by Google, not by us | Accepts a **Robo script or a game loop** ([answer 9842757](https://support.google.com/googleplay/android-developer/answer/9842757)), and we get logcat. Runs "subject to capacity" | Automatic on every upload. Use it as the release gate |
| **BrowserStack App Live / App Automate** | Trial: **30 min App Live, 100 min App Automate** ([FAQ](https://www.browserstack.com/support/faq/plans-pricing/plans/what-do-i-get-with-a-free-trial)). App Automate "Desktop & Mobile" **$175/mo** yearly ([pricing](https://www.browserstack.com/pricing?product=app-automate)) | The public list is mostly flagships. Mid-range seen: Galaxy M32, Moto G71 5G ([list](https://www.browserstack.com/list-of-browsers-and-platforms/app_automate)) | The WebView Inspector (Pro plan, Android 13+) shows console and DOM ([docs](https://www.browserstack.com/docs/app-live/session-debugging/webview-inspector)). App Performance gives slow frames (≥16.67 ms) and frozen frames (≥700 ms) ([metrics](https://www.browserstack.com/docs/app-performance/app-performance-guides/perf-metrics-list)), measured against 60 fps, not our 30 | Yes through Appium (the WebView context can run our JS) |
| **AWS Device Farm** | **1,000 free minutes, once**, then **$0.17/device-min** or $250/slot/month ([pricing](https://aws.amazon.com/device-farm/pricing/)) | List only renders with JS: **not verified** ([device-list](https://aws.amazon.com/device-farm/device-list/)) | Custom test host comes with `adb` and Node 16-24 ([host software](https://docs.aws.amazon.com/devicefarm/latest/developerguide/custom-test-environments-hosts-software.html)), so Playwright `_android` on the host should work (**not tried**). Logcat in the reports ([reports](https://docs.aws.amazon.com/devicefarm/latest/developerguide/how-to-use-reports.html)) | Yes (CLI/API, YAML test spec) |
| **LambdaTest → TestMu AI** (renamed) | Limited free plan. Real Device Live **$39/mo** yearly, Real Device automation **$199/mo** ([pricing.md](https://www.testmuai.com/pricing.md)) | "10,000+" claimed, no mid-range list checked | Nothing specific to WebView frame timing found in first-party docs | Yes (Appium) |

The GPUs of the catalog phones come from the makers' spec sheets, not from the catalog itself. Confirm them with `devices describe` before choosing.
- **Mali-G52 class:** Galaxy A13 (Exynos 850), moto g24 (Helio G85), Galaxy A32 (Helio G80).
- **Mali-G57 class:** Galaxy A15 (Helio G99), moto g 5G 2022 (Dimensity 700).
- **Adreno 610:** moto g(9) play (Snapdragon 662).
- **Adreno 619 class:** moto g53 (SD 480+), Galaxy A52 5G (SD 750G), Nord CE 2 Lite (SD 695).

So the Adreno 610-618 / Mali-G52-G57 range of R1 is covered by phones we can stream.

## Recommended measurement step for the spec

1. **Reference set (3 phones, all streamable):**
   - **moto g24** (Mali-G52, low end of the target);
   - **Galaxy A15** (Mali-G57, the best-selling profile);
   - **moto g53 5G** (Adreno 619).
2. **Run:** a perf build, ADB through Device Streaming, then `saccades.mjs` adapted to Playwright `_android`.
   - The match: 1 match against a band of bots at the default `bas` quality tier, about 60 s.
   - Repeat 3 times back to back to catch heating (R1 "Incertain" #3).
   - Cost: about 3-5 min per phone, so the free 30 min/month covers **one full pass per month**.
3. **Regression on every release candidate:** a Test Lab game loop on the same 3 phones (5 free runs/day).
   - The scenario number makes the activity call `gameHooks.startMatch` once the WebView is ready.
   - The JSON summary goes out through `console.log` to logcat.
   - The CI reads it and fails when the budget is missed.
4. **Release gate:** the Play pre-launch report with the same game loop. It checks crashes and cold start on Google's choice of phones.

## Proposed budget, for Adem to confirm (not decided)

- **Average frame rate ≥ 30 fps** in solo at the `bas` tier, on the 3 reference phones. This is R1's target; Google itself names 30 fps as a frame-time target for games ([slow-session](https://developer.android.com/topic/performance/vitals/slow-session)).
- **Slow frames:** fewer than 25 % of frames slower than 34 ms, and **1 % low ≥ 20 fps**. Play's "slow session" for games is "more than 25 % of frames" missing the target frame time, for example 50 ms (20 fps) or 34 ms (30 fps) ([same page](https://developer.android.com/topic/performance/vitals/slow-session)).
- **Worst frame ≤ 250 ms** after the first fight frame. Today it is 983 ms with a 4× slower CPU (R7 #19). Our own threshold.
- **≤ 5 tasks over 50 ms per match.** Today: 41 (R7 #19). Our own threshold.
- **Load:** cold start to the home screen ≤ 5 s, and first fight ≤ 8 s on the moto g24. Today on desktop with a 4× slower CPU: ready in 3.9 s, first fight in 8.3 s (R7 #25). Our own thresholds.
- **Heating:** the 3rd match keeps ≥ 85 % of the 1st match's average frame rate. R1 reports about 18 % loss after 90 s on a Galaxy A52.

## Uncertain, and what settles it

1. **Does a streamed phone run slower because it is streaming?** Encoding the screen video costs the phone resources. Nothing first-party gives a number. Settle it: compare Device Streaming with a Test Lab game loop (no streaming) on the same model.
2. **Does SurfaceFlinger `--timestats` show the WebView's frames** on a layer we can name? The doc's example uses a SurfaceView. Settle it with one dump during a streamed session.
3. **Will Test Lab's FPS metric really stay empty for a WebView?** The doc's requirement points that way. One free run settles it.
4. **Mid-range Galaxy models in Samsung RTL** and the **AWS device list**: not checked, both pages need a login or JavaScript.
5. **Developer Device Platform price after preview**: not published (the pricing page returns 404).

## Questions for Adem

1. Can I use a **free Firebase project (Spark plan, no card)** for Device Streaming and Test Lab?
   - a. Yes, you log in to gcloud and Android Studio once (my recommendation).
   - b. No, Samsung RTL only (Galaxy only, manual booking).

   Default if you don't answer: (b), with no account created.
2. Reference set:
   - a. moto g24 + Galaxy A15 + moto g53 (recommended);
   - b. add the moto g(9) play (Adreno 610, older and weaker).
3. The budget above:
   - a. accept it as the spec's starting point;
   - b. tighten it to 60 fps on Adreno 619.

   Default: (a).
