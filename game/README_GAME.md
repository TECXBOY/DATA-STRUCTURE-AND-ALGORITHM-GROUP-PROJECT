# Hanoi Vault

Hanoi Vault is a portrait, touch-friendly Pygame CE game that reuses the algorithms in `../code/`.
Progress is kept in memory for the current session only.

## Run on desktop

From the repository root, install the runtime once and start the game:

```sh
python -m pip install pygame-ce
python game/main.py
```

The logical canvas is 540 × 960 and scales with letterboxing when the window is resized.

## Build and preview for the web

Install the pygbag build tool, then run this command from the repository root:

```sh
python -m pip install pygbag
python -m pygbag --cdn https://pygame-web.github.io/cdn/0.9.3/ game
python game/patch_web_build.py
```

Pygbag builds the WebAssembly site under `game/build/web` and serves a local preview URL.
The patch command fixes pygbag 0.9.3's template reference to a missing BrowserFS file.
Open the preview URL in a browser after patching. The page loads BrowserFS 1.4.3 from jsDelivr.
`game/code/` contains links to the original algorithm modules; pygbag bundles those same
sources for the browser build without maintaining copies.

## Deploy to GitHub Pages

1. Build the game and run `python game/patch_web_build.py` as above.
2. Commit the generated `game/build/web` contents to the source branch.
3. From the repository root, publish the web directory as the root of `gh-pages`:

   ```sh
   git subtree push --prefix game/build/web origin gh-pages
   ```

4. In the repository's **Settings → Pages**, choose **Deploy from a branch**, select
   `gh-pages` and the `/(root)` folder, then save. GitHub Pages will show the published URL.

## Add to Home Screen

- **iPhone / Safari:** Open the published HTTPS URL in Safari, tap **Share**, choose
  **Add to Home Screen**, then tap **Add**.
- **Android / Chrome:** Open the published HTTPS URL in Chrome, open the menu, choose
  **Add to Home screen** (or **Install app** if offered), then confirm.

## Controls

Tap buttons and game objects. Drag vertically to scroll the tree and read-only output or
the graph adjacency matrix. Desktop mouse input is supported for development.
