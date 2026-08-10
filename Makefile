.PHONY: start build package release version \
        bump-major bump-minor bump-patch live-log

# Needs the beta Live with Preferences -> Extensions -> Developer Mode enabled,
# and there is no hot reload: every source change needs a Ctrl-C and a re-run.
start:
	npm run start

build:
	npm run build

package:
	npm run package

# What to run when shipping. `package` builds first, and make-release refuses
# to assemble anything when manifest.json and package.json disagree.
release: package
	@python3 scripts/make-release.py

version:
	@python3 scripts/bump-version.py --show

# Bump both manifest.json and package.json together, then `make release`.
bump-major:
	@python3 scripts/bump-version.py major

bump-minor:
	@python3 scripts/bump-version.py minor

bump-patch:
	@python3 scripts/bump-version.py patch

live-log:
	tail -f ~/Library/Preferences/Ableton/Live\ 12.4.5b10/ExtensionHost.txt
