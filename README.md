# Kyttos landing page

Plain HTML, CSS and JavaScript. No build step, no dependencies, nothing loaded from other sites. Open `index.html`, or serve the folder.

| File | What it is |
|---|---|
| `index.html`, `styles.css`, `app.js` | The page |
| `link.js` | **The App Store link, for every page.** Empty for now |
| `check.js`, `check-data.js` | "Is yours on the list?" The data and `media/icons/` are written by `python3 build-check.py` from the app's `Catalog.swift`, plus extra words listed in that script |
| `guides/` | 35 guides: allergies, conditions and diets. Write them in `guides/pages/*.md`, then run `python3 build-check.py`, `build-guides.py` and `build-blog.py`, in that order. Every word in a page's list must get an answer from the checker |
| `parts.py` | The page frame shared by posts and guides, with `PUBLISHED` and `SITE` |
| `blog/` | Posts. Write them in `blog/posts/*.md`, then run `python3 build-blog.py`. It also puts the newest three on the home page |
| `media/` | Screens and film recorded from this repo's app in the simulator, and the rendered box scene |
| `source/` | How `media/` was made |
| `words/` | Static word pages for search, written by `python3 build-words.py`. Don't edit by hand |

**Colours** are the app's (`AppTemplate/DesignSystem/Theme.swift`), set at the top of `styles.css`. The page stays grey, white and ink. Colour means a person (their mascot) or a verdict. Pastels are backgrounds only. See D-142.

**For ads:** `?for=nuts`, `celiac`, `lactose`, `vegan`, `sugar` or `salt` opens "Who do you read labels for?" on that person. `?pick=celiac#check` opens the checker with that item ticked; any id in `check-data.js` works, several with commas.

**Reviews:** add real ones, with permission, to `REVIEWS` in `app.js`. The placeholders go away by themselves.

**Analytics:** nothing is tracked. The page fires `kyttos` events on `window` (`case`, `get`, `signup`, `pick`, `check`, `strip`) for a tool to listen to.

## Shooting the screens again
1. Copy the app somewhere else. Never apply this to the real source.
2. Apply `source/capture.patch`. Render `source/camera.html` at 1206 × 2622 in headless Chrome and save it as `Assets.xcassets/CapPack.imageset/p.png`.
3. Build for a simulator and launch with `-mainTabs -cap <scene>`: `family-tour` (the film), `family`, `family-full`, `family-word`, `rules`, `retake`, or `p-sam`, `p-leo`, `p-ana`, `p-noor`, `p-me`, `p-mom`.
4. `source/scene.html` at 1800 × 1640 is the hero background.

The box is made up. The verdicts on every screen are the app's own.

## Before it goes live
- [ ] Confirm the numbers: 32,730 printed names (engine reference, 2026-10-26) and 110 things to watch for (its bundled list)
- [ ] The engine must really work as the page says: the AI reads, fixed rules decide (engine adoption spec, rule 1)
- [ ] Some names were imported from Open Food Facts. Check its licence and credit it
- [ ] Put the true founding story in "Why we built it"
- [ ] Set `APP_STORE_URL` in `link.js`, or `SIGNUP_ENDPOINT` in `app.js` before launch. Check Apple's rules on using its logo, or switch to its official App Store badge
- [ ] Real reviews, or hide the section
- [ ] A dietitian reads the guides, the posts and the checker's answers. An allergist reads the allergy guides, and someone qualified reads halal and kosher
- [ ] Add a source for the EU/UK barley line in the malt extract post
- [ ] Privacy policy (it must name the AI service) and terms links
- [ ] Native speakers check the words in `build-words.py`
- [ ] Share image, then remove `noindex` from `index.html` and `build-words.py`, and set `PUBLISHED` and `SITE` in `parts.py` (that also writes `sitemap.xml`)
