# Taking a website or web app apart

For a site whose behaviour is in its client-side code: an interactive story, a visualisation, an explanatory article, a web game, a single-page app. The goal is usually to understand how it works, to rebuild part of it, or to explain it. For a security review of a site someone else operates, the limits in the security reference apply: read what the site serves to every visitor, and do not probe its backend.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Save the files and their hashes before analysing. Cite places as module plus offset in the saved original.
- Look for source maps first.
- Build the module inventory and read from it, smallest content modules first.
- Fetch like a visitor: ordinary requests, a visitor's rate, nothing the page itself would not fetch. Stop at a challenge or a limit.
- Keep "read in the code" and "measured in the running page" apart for every value.
- In a rebuild, every constant is marked as read, measured or chosen.
```

## Keep a copy first

A site changes or disappears, and nothing found in it can be checked later without the files.

- Fetch the page, the scripts and the stylesheets with ordinary requests at a polite rate, keep the site's folder structure, and record the date and the hash of the main script. This is the input, as a binary would be.
- List the assets (images, audio, video, data) from the code before downloading any. Download only what the job needs, slowly.
- Third-party analytics and tag scripts are not part of the target. Note them and leave them.
- The site's code and assets belong to its makers. They stay local and out of public repositories.

## Source maps first

Look at the end of each script for a source-map comment, and for a map file beside the script. With a map that embeds the sources, a short script writes the original source tree to disk, with file names, and the job changes from reading minified code to reading source. Check every script and chunk; a site may publish maps for some and not for others.

## What kind of bundle

Open the page: it is often a short shell with one or two scripts. Then look at the head of the main script and count its lines.

- A loader that defines modules by name keeps every module name and dependency list as strings.
- A bundler that wraps modules in an array or object keeps the module boundaries; names survive only in development builds or with a source map.
- Chunked output with hashed file names keeps chunk boundaries and few names.

A minifier renames local variables and keeps strings and property names: module names, object keys, event names, asset paths, class names, URL parameters and error messages are all still there. Format the script before reading parts of it, keep the original for offsets and hashes, and cite places as module name plus offset in the original, since line numbers of a formatted copy are not stable.

## Module inventory

For a bundle with module boundaries, the first artefact is a table: name or index, offset, size, dependencies, asset paths mentioned. A regular expression over the module definitions gives it in a few lines of script. Such a table typically shows:

- the libraries and their share of the bytes;
- an engine layer that the content is built on, and which of its modules everything depends on;
- content modules, often named or numbered in the order of the experience;
- one large module that assembles them;
- the entry points: modules nothing depends on.

Read from this table, not from the top of the file. Start with the two or three smallest content modules in full to learn how one is written, then the engine modules they call, then the large assembler. An analysis that goes straight to the largest function never sees the structure around it.

Sizes from such a split are approximate: code between two definitions is counted with the first.

## Configuration and switches

- A configuration module often maps the host name to an environment and sets base paths. It names the staging host and shows what changes per environment.
- Search for reads of the query string, the fragment, local storage and cookies. URL parameters are the usual gate for a developer panel or a special mode on a site.
- Developer libraries in a production bundle (a parameter-tuning panel, a frame-rate meter, a logging overlay) mean that tuning tools were built and may still be reachable. A tuning panel is also the authors' own statement of which parameters matter; opening it on the page is an ordinary visit and worth doing.

## The running page

A website can be run and observed without building anything.

- A headless browser gives screenshots at a fixed viewport, the list of network requests, the console, and the evaluation of an expression in the page. The app's global objects (a scene graph, a store) can be read there, often more quickly than reading the code that builds them.
- For an animation, control the inputs before comparing anything: fix the viewport and pixel ratio, set the scroll position by script, and replace the clock and the random generator when they drive what is drawn.
- A value logged from the live page is an observation; the same number in the source is a reading. Record which one a value is.
- A performance trace shows which functions run per frame, which is the narrow point of an animated page.

## Interfaces the page talks to

The network list of the running page shows the requests the site itself makes. Reading the responses that the page receives as an ordinary visitor is observation. Recording them over time, or replaying them at a higher rate, puts load on someone's server: keep to the rate of a visitor, cache what you fetched, and stop at a challenge page or a rate limit.

## Recreating an interactive piece

When the target is an explanatory article or an interactive graphic and the goal is to learn how it was made:

- Inventory its source artefacts: scripts, shaders, data, the structure of the text.
- Map the concepts and their order: which idea each figure introduces and what it depends on.
- Cite code by place for each mechanism (camera, easing and inertia constants, shaders), so that the recreation's choices can be traced.

## A rebuild

Rebuilding one scene or mechanism as a small page of our own is a good way to understand it. Three rules keep it honest:

- **Every constant has a source**: read from the original (with its place), measured in the running original, or chosen by us. Mark each.
- **Compare with the original by image**: screenshots of both at the same viewport, position and time, and a difference image. Looking at the rebuild alone confirms only that it draws something plausible.
- **Say what was left out.**

The rebuild reference has more.

## Web games

A browser game has state that changes over time. The methods of the harness reference apply, with the page itself as the harness: script the input, freeze the clock, snapshot the state, and record which code ran.

## Before you report

- The input is saved with date and hash.
- The overview covers the whole bundle, with the share that was read stated.
- Each constant in a rebuild has its source.
- A rebuild was compared with the original by image at controlled state, or is marked as not compared.
- Switches and modes found in the code say whether they were tried in a browser.
