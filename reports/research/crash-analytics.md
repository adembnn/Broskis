# Crash reporting and analytics for an offline Capacitor game

Research ticket: [#7](https://github.com/adembnn/Broskis/issues/7) (child of map #1). Date: 2026-10-25.
**Decision it unblocks:** does BROSKIS v1 send **nothing**, **crash reports only**, or **analytics too**?
Context: Three.js + Vite + TS inside a Capacitor Android WebView, zero network calls today, audience 13+,
own Play Console account, no ads, no IAP.

## TL;DR

- **Recommendation: v1 sends nothing.** Rely on **Android vitals** (free, no SDK, already in Play Console)
  for native crashes, ANRs and WebView renderer kills, plus a **local-only JS error log** for testers.
  The Data safety form stays "No data collected / No data shared", and the privacy policy stays one paragraph.
- If we need **JS error stack traces from real players** (the most likely failure class for a WebGL game),
  the only option that captures them automatically is **Sentry** (`@sentry/capacitor`). Crashlytics only
  sees JS errors we forward by hand.
- **Analytics** (Firebase Analytics, GameAnalytics) is the costliest step for the form and the policy, and
  Voodoo may impose its own SDK later (out of map #1). Don't add it to v1.

## Comparison

| Option | Native crash | JS error in WebView | APK weight (est.) | Network | Cost | Data safety: what we must declare |
|---|---|---|---|---|---|---|
| **None + Android vitals** | Yes (opted-in users) | No (only if it kills the renderer) | 0 | None from our app | Free | **No data collected** |
| **Firebase Crashlytics** (`@capacitor-firebase/crashlytics`) | Yes | Only via manual `recordException` | Native SDK + Firebase core, not measured | HTTPS to Google, sent on next launch | No-cost product | Crash logs, Diagnostics, **Device or other IDs** (FID) |
| **Sentry** (`@sentry/capacitor`) | Yes (wraps `sentry-android`) | **Yes, automatic** | JS bundle + `sentry-android` (NDK .so ≈ 0.8 MB/ABI), not measured | HTTPS to sentry.io (EU or US) | Free tier: 5k errors/month, 1 user | Crash logs, Diagnostics, probably Device or other IDs; IP unless disabled |
| **GameAnalytics JS** (`gameanalytics` npm) | No | Only via manual error events | ≈53 KB minified JS | HTTPS to api.gameanalytics.com, offline queue | Free core tier | App interactions, Other actions, Diagnostics, Device or other IDs |
| **Firebase Analytics** | No | No | Native SDK, not measured | HTTPS to Google | No-cost product | App interactions, Device or other IDs, **Advertising ID** (+ AD_ID declaration), approx. location |
| **Self-hosted** (own endpoint or GlitchTip) | Only with a native SDK | Yes (`window.onerror`) | A few KB | HTTPS to our server | Hosting cost + upkeep | Crash logs, Diagnostics (collected, not shared) |

"Not measured": weights depend on R8 shrinking and ABI splits. Measure with an AAB before/after
(`npx cap sync android && cd android && ./gradlew bundleRelease`, then compare in Play Console > App size).

## Details per option

### 1. Nothing in the app + Android vitals (baseline)
- Google collects stability data at OS level "when a user allows it", and shows it in Play Console and the
  Reporting API. It includes "crashes before SDK initialization", but "only uses data from users who agreed
  to share data". Source: https://developer.android.com/topic/performance/vitals
- User-perceived crash rate is a **core vital** that affects Play visibility (bad thresholds: 1.09% overall,
  8% per phone model). Source: https://developer.android.com/google/play/vitals/crash
- **WebView renderer kills show up as app crashes.** Capacitor's `BridgeWebViewClient.onRenderProcessGone`
  returns `false` unless a plugin handles it, and Android kills the app process when it gets `false`.
  So a GPU or memory crash in the Three.js renderer counts in vitals. Source:
  https://github.com/ionic-team/capacitor/blob/main/android/capacitor/src/main/java/com/getcapacitor/BridgeWebViewClient.java
  and https://developer.android.com/reference/android/webkit/WebViewClient#onRenderProcessGone(android.webkit.WebView,%20android.webkit.RenderProcessGoneDetail)
- **Blind spot:** an uncaught JS exception doesn't crash the app (frozen screen, broken HUD), so vitals never sees it.
- Data safety: "Collect" means "transmitting data from your app off a user's device". Data processed only
  on the device does not need to be disclosed. Vitals is collected by the OS, not by our app.
  Source: https://support.google.com/googleplay/android-developer/answer/10787469
- Privacy policy still **mandatory**: "Even developers with apps that do not collect any user data must
  complete this form and provide a link to their privacy policy" (same page).
- Cheap add-on, still zero network: a `window.onerror` + `unhandledrejection` ring buffer kept in
  `localStorage`, shown on a hidden debug screen. Testers screenshot it. Not "collection" under Google's definition.

### 2. Firebase Crashlytics via Capacitor
- Plugin: `@capacitor-firebase/crashlytics` 8.5.2 (Capawesome, **unofficial**, Capacitor 8).
  Source: https://github.com/capawesome-team/capacitor-firebase/blob/main/packages/crashlytics/README.md
- **JS errors are not caught automatically.** The README offers `recordException(...)` "including JavaScript
  stack traces generated by stacktrace.js" (non-fatal reports), and says Crashlytics "does not provide a Web SDK".
  We would have to wire `window.onerror` → `stacktrace-js` → `recordException` ourselves, with no source-map
  symbolication for minified Vite output (same README).
- Collection can be turned off at runtime (`setEnabled`) to wait for consent; takes effect on next launch.
- Automatic data (Firebase's own disclosure): stack traces, app state and device metadata at crash time,
  a Crashlytics installation UUID; also pulls in the **Firebase installations SDK** (FID) and the
  **Firebase sessions SDK** (app and device metadata, foreground time, network type).
  Source: https://firebase.google.com/docs/android/play-data-disclosure
- Google's Data safety type list names "Firebase installation ID" as an example of **Device or other IDs**
  (10787469). Expected form: Crash logs + Diagnostics + Device or other IDs, collected, encrypted in transit,
  purpose App functionality / Analytics. Not "shared" if Google acts as our service provider (exemption,
  same page).
- Requires a Firebase project + `google-services.json` + Gradle plugin. Cost: Crashlytics is listed among
  Firebase's no-cost products. Source: https://firebase.google.com/pricing

### 3. Sentry Capacitor SDK
- `@sentry/capacitor` 4.4.0, official; Android side depends on `io.sentry:sentry-android:8.61.0`.
  Source: https://github.com/getsentry/sentry-capacitor (README + `android/build.gradle`)
- **Captures JS errors automatically:** "automatically reports errors, uncaught exceptions, and unhandled
  rejections", plus native crashes through the Android SDK; supports source-map upload so minified Vite
  stacks become readable. Source: https://docs.sentry.io/platforms/javascript/guides/capacitor/
- Default data to switch off: the SDK "sends the user's IP address" unless `dataCollection: { userInfo: false }`;
  sends User-Agent; no `user.id` unless we set it. Do not enable Replay, Tracing or Feedback (the setup
  snippet turns them on). Source: https://docs.sentry.io/platforms/javascript/guides/capacitor/data-management/data-collected/
- Weight: `sentry-android` includes the NDK module by default (≈800 KB of `.so` per ABI, reported by a user
  in 2021). An AAB only ships one ABI per device. Source: https://github.com/getsentry/sentry-java/issues/1341
- Cost: Developer plan free, 1 user, **5k errors/month**, 30-day lookback. Team plan $26/month for 50k.
  Source: https://sentry.io/pricing/
- Expected form: Crash logs + Diagnostics (+ Device or other IDs if the native SDK's installation ID is
  sent: to confirm on a test build). Sentry acts as our processor, so collected, not shared.

### 4. GameAnalytics (JS SDK)
- npm `gameanalytics` 5.0.0; `GameAnalytics.min.js` is 53 KB; it "expects to be run in a browser
  environment". Source: https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/open-source-sdks/javascript
- Built for game design metrics: Progression (start/fail/complete), Design, Resource (currency flow),
  Error (manual stack traces), Health (FPS). Source: https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/platform-sdks/android/event-tracking
- Auto-generates a user id, queues events offline and sends them later (Android doc, same family):
  https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/platform-sdks/android
- No native crash capture. Free tier "with no MAU limits"; paid tiers from $499/month.
  Source: https://www.gameanalytics.com/pricing
- Expected form: App interactions + Other actions (gameplay) + Diagnostics + Device or other IDs.
  No official Data safety mapping published by GameAnalytics was found: we would derive it from network captures.

### 5. Firebase Analytics (Google Analytics for Firebase)
- Collects automatically: app-instance ID, **Android Advertising ID** (can be disabled), coarse location
  from masked IP, IAP events, screen views and sessions. Source: https://support.google.com/analytics/answer/11582702
- The SDK merges the `AD_ID` permission into the manifest, which triggers the Play Console Advertising ID
  declaration. Source: https://support.google.com/googleplay/android-developer/answer/6048248
- Worst fit for a no-ads game: more form lines, an ad identifier, and possible EU consent duties.

### 6. Minimal self-hosted
- `window.onerror` → `fetch` to our own endpoint (a serverless function), or GlitchTip (Sentry-compatible,
  open source) with the Sentry SDK pointed at it. We become the only processor; same form lines as Sentry
  (Crash logs, Diagnostics), never "shared". Downsides: a server to run, a retention policy to write,
  no native crashes without a native SDK. Only worth it if vendor terms become a blocker.

## What each choice forces in Play Console and the privacy policy

| | Nothing | Crash reports only | Analytics too |
|---|---|---|---|
| Data safety header | "No data collected", "No data shared" | Collects: Crash logs, Diagnostics (+ Device IDs for Crashlytics) | Adds App interactions, Other actions, Device IDs (+ Advertising ID for Firebase) |
| Shared? | No | No, if the vendor is our service provider (10787469 exemption) | No for GameAnalytics/Firebase as processors; check vendor terms |
| Optional vs required | n/a | "Optional" **only if every user** can opt out or in (10787469) | Same |
| Privacy policy | Must exist, says "we collect nothing" | Must list vendor, data types, purpose, retention, deletion contact | Same + analytics purposes; must match the form (User Data policy, https://support.google.com/googleplay/android-developer/answer/10144311) |
| Extra declarations | None | None | Advertising ID form if `AD_ID` is merged |
| Consent UI | None | Recommended in the EU (see below) | Very likely in the EU |

**13+ audience.** Families policy duties apply to apps whose target audience includes children. Declaring
13+ keeps us out of them, but "if you choose to include imagery and terminology in your app that could be
considered targeting children, this may impact Google Play's assessment of your declared target audience".
Source: https://support.google.com/googleplay/android-developer/answer/9893335
A cartoon game is exposed to that review: the fewer SDKs we have, the less a reclassification costs us.

**EU consent (not settled here, flag for legal check).** An installation ID read from the device, plus an IP,
is pseudonymous personal data under GDPR. Storing or reading it on the device may need consent under ePrivacy
Art. 5(3) unless strictly necessary. Crashlytics `setEnabled` and Sentry's lazy `init` both allow an
opt-in toggle. Not verified against EDPB/CNIL texts in this ticket.

## Recommendation

1. **v1 sends nothing.** Android vitals covers native crashes, ANRs and renderer kills at zero form cost.
   Add a local JS error ring buffer + hidden debug screen for testers.
2. **Fallback if the closed test shows unexplained freezes:** Sentry only, `userInfo: false`, no
   Replay/Tracing/Feedback, behind a "Send crash reports" toggle (makes the data "Optional" in the form).
   Form becomes Crash logs + Diagnostics. Crashlytics is second choice: it doesn't catch JS errors.
3. **No analytics in v1.** Progression metrics (where players quit chapter 1) can come from the Voodoo
   test tooling or a later release. Adding GameAnalytics later is a one-day job plus a form update.

## Open questions for Adem
1. Does the Voodoo test require their own SDK or analytics? If yes, this whole choice moves to them (out of map #1).
2. Is an in-game "Send crash reports" toggle acceptable on the settings screen if we ever enable Sentry?
