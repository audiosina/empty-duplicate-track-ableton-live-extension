# Audiosina Empty Duplicate Track

An Ableton Live 12 extension that adds **Duplicate Track Without Clips** to the
track header context menu.

Live's own Duplicate brings the clips along. This one copies the track with
its devices, mixer settings, routing and name, then strips every clip from the
copy: session slots, arrangement clips and take lanes. Duplicating a group
track empties its children too.

## Get Started

Learn about building extensions: https://ableton.github.io/extensions-sdk/

## Setup

The path to Ableton Live's Extension Host module is stored in `.env` as
`EXTENSION_HOST_PATH`. The generator filled this in for you; edit it if your
install moves.

## Scripts

```sh
npm start                  # build + run in Live's Extension Host
npm run build              # production bundle of src/extension.ts
npm run build:dev          # dev bundle (sourcemaps, not minified)
npm run package            # build for production + create a .ablx archive
```

Or through the Makefile:

```sh
make start                 # dev loop
make version               # show the version in manifest.json / package.json
make bump-patch            # bump both together (also bump-minor, bump-major)
make release               # build the .ablx and assemble release/
```
