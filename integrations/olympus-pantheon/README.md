# Olympus Session Themes

A client plugin for Hermes Desktop and the Hermes WebApp. It previews the matching palette while an Olympus chat has focus. Core retains the saved appearance. The focused pane sets the window palette in split view. The active Planning Room main tab takes precedence over the last focused chat.

| Focus | Pantheon artwork |
| --- | --- |
| Zeus and Planning Room | Olympus |
| Olympus Hermes | Caduceus |
| Apollo, Athena, Aphrodite, Hestia and Hephaestus | Their own themes |
| Prometheus | Helios with a blue flame accent |

## Build and validate

Use the installed [Hermes Pantheon](https://github.com/Adolanium/hermes-pantheon) 0.5.0 source and the [bundled MIT notice](PANTHEON-LICENSE.txt). The builder checks the exact upstream digest and extracts only the eight palettes, terminal colours and hero images. It omits bundled fonts, uses the host typography and leaves the upstream plugin untouched.

From this directory, point `PANTHEON_JS` at the local Pantheon desktop/plugin.js file. Use Python 3 and Node 20 or newer.

```sh
python3 build.py "$PANTHEON_JS" > plugin.js
node --input-type=module --check < plugin.js
node test.mjs plugin.js
```

Copy the tested output to `desktop-plugins/olympus-session-themes/plugin.js` under the Hermes home serving the client. Check for an existing installation and preserve it before replacing anything. Use the Plugins rescan control and check **Olympus Session Themes**. The separate Pantheon plugin can stay off. A separate native desktop host needs its own copy.

## Checks and rollback

Check Core, each of the eight profiles, the canonical Planning Room and a return to Core. The native theme preview avoids writing a preference on every switch. The tab strip observer is restricted to the main tab strip. A layout with different tab identifiers may need a selector update. Narrow windows keep the colours and omit the banner to preserve chat space. The benchmark covers routing with a simulated SDK and excludes browser painting.

To revert, switch off **Olympus Session Themes**, then move only its directory outside the desktop plugin directory and rescan. Restore the previous copy if one existed. No profile, gateway or Kanban state migration is required.
