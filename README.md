# Rare Geometry website

Plain HTML, CSS and a little JavaScript. No framework, nothing loaded from other sites, no trackers, cookies or
analytics. Published free with **GitHub Pages** at **https://raregeometry.github.io**.

One strip of folded paper runs through the site. It opens into the RG logo at the top of the home page, runs down
beside the products and folds into a small model at each one, then folds back into the logo at the end.

```
index.html                    home: the six products, what is true of all of them, help, about
shipready/  snapbuild/  bearing/  interactra/  responsive-fx/  photoworthy/
  index.html                  the product's page
  docs/                       its manual (made from what ships in the package, see below)
  demo/                       a playable demo (Shipready and Bearing only)
docs/index.html               every manual in one place, with one search over all of them
support/index.html            how to get help and report a bug
404.html                      "page not found"
styles.css                    all the looks (colours and the logo at the top)
assets/fold.js                the paper strip: WebGL, our own code. Without WebGL the flat logo shows instead
assets/site.js                what answers to the visitor: the demos, switchers, sliders and the picture viewer
assets/docs.js                the manuals: search, "on this page", copy buttons
assets/font/                  the two typefaces, cut from Mona Sans (licence: OFL.txt)
assets/art/                   the folded paper pictures, one per product
assets/clip/                  short silent recordings of the products (MP4) with a still (WebP), and the trailers
assets/shot/<product>/        clean captures of games and editor windows
assets/ui/                    the pages of the menu that works on the home page
assets/img/                   icons, the pictures shown when a link is shared (social.jpg, og-image.jpg), older pictures
tools/build.py                makes every page from tools/pages/ and the products' manuals
tools/pages/                  the words of each hand-written page
.nojekyll                     tells GitHub Pages to serve the files as they are
```

The other folders (`save-kit`, `footstep-kit` and so on) hold old addresses that send visitors to the right page. Keep
them: they are linked from the Asset Store and from inside shipped packages.

## See it on your computer

Double-click `index.html`; it opens in your browser and everything works.

## Change the words

Edit the page in `tools/pages/`, then run:

```
python tools/build.py
```

That writes the finished pages with the shared header, footer and picture sizes, and puts manual pages in the current
look. (Editing `index.html` and the other finished pages directly also works, but the next build overwrites it.)

Facts used on several pages sit at the top of `tools/build.py`: links, the email address, versions, and each product's
status. `"status": "live"` means it can be bought on the Asset Store today; anything else says nothing about the store.

The build prints a warning for a long dash. Write a comma, a colon or "3 to 5" instead.

## Pictures

- Everything that shows a product is a real capture or recording. The paper art is for the studio's look only.
- A capture is a WebP in `assets/shot/<product>/`. A whole screen is up to 1600 wide and also has a `-960.webp` copy.
  An editor window stands alone at its own size. Look for file paths and names in it before publishing.
- In a page: `{{shot:name|what it shows|caption}}`, `{{window:name|what it shows|caption}}`,
  `{{compare:before|after|Before|After|what it shows}}`, `{{scrub:one two three|what it shows|label}}`.
- In a manual: add a line to `DOC_IMAGES` in `tools/build.py`. Names joined with `+` stand side by side.

## Update a manual

Each manual is made from what ships in the package, so it always matches the product:

- `Documentation/*.md`: the pages. `Documentation/docs.json`, if there, sets their order and sidebar groups.
- `Documentation/Images/`: pictures the pages use (`![caption](Images/name.png)` in the .md).
- `CHANGELOG.md`: the Changelog page.
- The `[Shortcut]` attributes and the `MouseControls` list in the editor code: the Keyboard shortcuts page.

```
pip install markdown          (once)
python tools/build.py --docs snapbuild="<the product's folder in its Unity project>"
```

**A new product:** add an entry to `PRODUCTS` and one to `LINEUP_ART` in `tools/build.py`, its page to `tools/pages/`,
its colours to `styles.css` (`--accent` and `--deep`), and build with `--docs <its-slug>=<its product folder>`.

## Motion

- Scrolling is the browser's own. Nothing moves the page for the visitor.
- With "reduce motion" switched on in the system, pictures change without moving and recordings wait for a press.
- The strip stops drawing when nothing moves, when the tab is hidden and when it is off screen.
- Keep the first visit to the home page under 700 KB. Recordings load when the visitor gets near them.

## Publish

GitHub Pages serves the `main` branch of `raregeometry/raregeometry.github.io`: push to `main` and the site updates
within a minute or two. Settings > Pages: Source **Deploy from a branch**, branch **main**, folder **/ (root)**.

**The old address.** https://marklromano.github.io is a separate small repository that forwards every old link to the
same page here. Keep it and its GitHub Pages site switched on: an early version of a package has it built in.
