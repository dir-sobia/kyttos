# Legal drafts for Kyttos

_Written 2026-12-17. **Drafts, not legal advice.** A lawyer who knows consumer, health-data and app-store law in the launch countries must review both before they are published._

| File | What it is |
|---|---|
| [privacy-policy.md](privacy-policy.md) | Full Privacy Policy |
| [terms-of-use.md](terms-of-use.md) | Full Terms of Use, including Apple's required terms and the auto-renewal wording |
| [consumer-health-data-policy.md](consumer-health-data-policy.md) | Short US policy for Washington, Nevada and similar laws, linked from the Privacy Policy |

## What the drafts assume

They follow the owner's brief (an AI API forms part of the verdict, ingredient data and user data on Supabase, no name or age sent to third parties) and the real design in `docs/concept-two/engine-adoption-spec.md`:

- No sign-up: Supabase anonymous sign-in, a random ID in the Keychain (spec §4.9).
- AI label reading by Google Gemini through Supabase Edge Functions, behind an in-app permission (spec §11a, D-134).
- Subscriptions through Apple and RevenueCat (spec §4.9).
- PostHog for usage events (owner, 2026-12-17): no names, rules, photos, label contents or results in events; no session replay.
- Optional Sign in with Apple from Settings to move data to a new iPhone; the Keychain ID restores data on the same iPhone (owner, 2026-12-17). Google sign-in removed: not planned.
- "Wrong result?" feedback with an optional photo (spec §11).
- "Erase all data" deletes from the phone and the server.

## Rule names do go to the AI (owner confirmed, 2026-12-17)

The first brief said nothing the user was asked goes to a third party. The owner then confirmed the spec is right: `find-issues` sends the **rule cards** for the people scanned (for example "milk", "gluten") to the AI on some scans, and `resolve-custom-rule` sends a typed custom rule once. Neither carries a name, age or ID. Section 4 of the Privacy Policy says this and stays as written.

## To fill in before publishing

Every `[BRACKETED]` item:

- Privacy and support emails. (Company name and address removed at the owner's request, 2026-12-17: the provider is described as "the developer named as the seller on the App Store page".)
- Effective date.
- Retention periods and minimum age are now set (24 months inactive, 90-day logs, 30-day backups, age 18). Change them only if the server can't keep them.
- Governing law is Pakistan (owner is an individual seller there, 2026-12-17); consumers keep their own country's mandatory protections, and US users go to individual arbitration. Liability cap: fees paid in 12 months or USD 50.
- Where the account ID is shown in Settings (the policy tells people to quote it in requests; **the app needs to show it somewhere**).

## How the drafts protect us (and where wording can't)

Added 2026-12-17 at the owner's request ("treat these docs as our shields"):

- A box at the top of the Terms with the six points that matter: second look, not medical advice, can be wrong, "Good" isn't "safe", your decision, never rely on it alone.
- §3: no professional relationship, not a regulated product, not a food-safety service, not individual advice, and condition or diet names are a convenience, not a standard.
- §4.1: what the user acknowledges each time they scan, including use at their own risk.
- §12: third-party acts, a one-year time limit, a release, and the cap.
- §13: indemnity covers profiles made for other people and results passed on.
- §18.1: US arbitration, class action waiver, jury waiver, 30-day opt-out.

**Limits to be honest about:**

- No wording excludes liability for injury caused by our own negligence in the UK and EU, and US courts look hard at it too. §12 says so itself; a clause that overreaches can be struck out whole.
- A court asks whether the person actually saw and agreed. The Terms help only if the app shows the key points and gets a tap of agreement (onboarding has the "is and isn't" screen; there is no "I agree to the Terms" step yet).
- The app, the App Store page and the landing page must never say more than the Terms do. One "safe to eat" in an advert undoes pages of disclaimers.
- With no company, the owner is personally the seller and personally liable. A limited company and product liability insurance protect more than any clause here.

## Owner's answers (2026-12-17)

- Seller: an individual App Store account based in Pakistan. Governing law: Pakistan.
- Supabase region: eu-central-1 (Frankfurt).
- Launch: worldwide (US, Canada, EU and the rest). The Privacy Policy has Canada and "other countries" sections; the Terms say results may differ by region, which covers the plan to tune evaluation per region.

## To check or do before publishing

1. **Gemini terms.** The "no training" line is only true on the paid API tier with the right data terms. Confirm the plan, sign Google's data processing terms, and check how long it keeps requests.
2. **Data processing agreements** with Supabase, Google and RevenueCat.
3. **Health data consent (EEA/UK).** Storing allergy and condition rules on the server needs explicit consent, separate from the AI permission. The mock has no such step today.
4. **Washington and Nevada.** Launching in the US needs a separate Consumer Health Data Privacy Policy linked from the app and the site.
5. **Inactivity deletion** has to exist as a real server job if the policy promises it.
6. **App Privacy label** in App Store Connect must match section 2 (health data, photos, identifiers, purchases, diagnostics; linked to the user; not used for tracking).
7. **Links.** Both documents need public URLs, linked in App Store Connect, in Settings and on the paywall (App Review 3.1.2, 5.1.1).
8. **Any analytics or crash SDK** added later must be added to section 5 of the policy first.
9. **EU and UK representatives.** A seller with no office in the EU or UK that handles health data of people there must usually name a representative in each (GDPR Art. 27). Low-cost services do this. Add their details to Privacy Policy §9.1 before launching there.
10. **Health-data consent step.** The Privacy Policy and the US health data policy both say the app asks before storing rules on the server. The mock only asks before AI reading; that consent needs to cover storage too, or get its own line.
11. **PostHog setup must match the policy:** EU cloud (owner, 2026-12-17; named in Privacy §6), session replay off, autocapture off or filtered so no typed text or rule names leak, IP not stored ("Discard client IP data"), a 12-month retention, and person profiles deleted on Erase all data.
12. **Analytics switch.** The policy promises Settings › Privacy › Share usage data. In the EEA and UK, ask before sending events (off until agreed) or rely on the switch only after a lawyer confirms it.
13. **App Privacy label:** add "Product interaction" and "Other usage data" (analytics, linked to the user, not tracking) and, for Sign in with Apple, "Email address" and "User ID".
14. **Sign in with Apple deletion (App Review 5.1.1(v)):** Erase all data must revoke the Apple token through Apple's REST API.
