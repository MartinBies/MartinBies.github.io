# Martin Bies’s academic portfolio

Jekyll generates this static site for <https://martinbies.github.io/>. Edit the home page in `index.md`, interior pages in `_pages/`, shared navigation in `_data/navigation.yml`, and contact details in `_config.yml`. The shared layout, local stylesheet, and small disclosure script are in `_layouts/` and `assets/`. Public downloads retain their paths under `Materials/`.

## Install and preview

Use Ruby **3.3.14** (see `.ruby-version`), Bundler **2.5.4**, and the committed lockfile. On Linux, install a C/C++ toolchain, Ruby development headers, and development packages for OpenSSL, zlib and libyaml when building Ruby from source. With that Ruby active, run from the repository root:

```sh
gem install bundler -v 2.5.4 --no-document
BUNDLE_FROZEN=true bundle _2.5.4_ install
bundle exec rake preview
```

Open <http://127.0.0.1:4000>. Stop LiveReload with Ctrl+C. To use other ports, run `PORT=4100 LIVERELOAD_PORT=35730 bundle exec rake preview`. The development preview permits LiveReload. To inspect the production policy, serve the built files:

```sh
bundle exec rake build
python3 -m http.server 4100 --bind 127.0.0.1 --directory _site
```

## Validate

```sh
./scripts/test
python3 -m venv .venv
.venv/bin/pip install -r scripts/browser-requirements.txt
.venv/bin/python scripts/browser_test.py
bundle exec rake audit
```

The first command cleans and builds once in production mode, checks generated HTML, dates, fragments, assets, downloads, sitemap and metadata, then runs security regression tests. It exits nonzero on failure. `bundle exec rake check` runs the build and HTML validator alone. To inspect **existing output** without rebuilding, run `bundle exec ruby scripts/check_site.rb _site`. Tests that render hostile metadata use an isolated in-memory render and do not replace the production artifact.

The browser suite needs Python 3 with venv and an installed **Google Chrome stable**. It starts a temporary loopback server, opens the existing production output, and checks keyboard focus, disclosure behavior, navigation without JavaScript, and reflow. The Ruby and browser assertions run offline after installation. Check external destinations separately, retrying HEAD failures with GET and investigating publisher blocks before changing citation links.

Auditing needs Git and network access. The audit clones RubySec’s current database into a temporary directory, prints the database commit, and scans the lockfile. A refresh failure reports an incomplete audit; an advisory reports the affected gem and advisory. Both fail the job. Findings apply to build/validation dependencies. Review updates and rerun the complete suite.

## GitHub Pages transition and publishing

The review baseline used **Deploy from a branch → master → /(root)**. Repository workflow files alone do not switch that setting or enable required checks. An administrator can perform the following cutover after independent review:

1. Submit the reviewed commits as a PR targeting `master`. Allow Actions to run the pinned actions if repository policy requires it. Wait for **Validate site** and **audit / Audit locked gems**. Use the exact check names GitHub displays for this repository when configuring protections.
2. Under **Settings → Rules → Rulesets** (or **Branches → Branch protection**), protect `master`. Require a pull request, both successful checks from GitHub Actions, and an up-to-date branch before merging. Apply the rule to administrators as appropriate and review bypass permissions. Under **Settings → Environments → github-pages → Deployment branches and tags**, permit only the `master` branch.
3. Before merging, set **Settings → Pages → Build and deployment → Source → GitHub Actions**. This replaces the managed branch publisher. Use the committed workflow as the only publisher. If the UI offers workflow templates, skip generating another workflow.
4. Merge the approved PR. On a push to `master`, the workflow builds once, runs the same checks on `_site`, and uploads those files as the `github-pages` artifact. The deployment job consumes that run’s artifact after validation and the independent audit succeed. Its token has only Pages write and OIDC permissions. PR and weekly runs have read access and no deployment job can run on those events.
5. Check the **Portfolio** workflow and **github-pages** deployment for the merged SHA. Verify the public homepage, Software, an existing PDF and an unknown URL (custom 404 with HTTP 404). Confirm the Pages source still reads GitHub Actions and there is only one publisher.

Dependabot checks action and gem updates monthly. Inspect upstream action release changes, including composite actions’ nested pins, before accepting a new full SHA. Review browser-tool and Ruby patch versions periodically. Ruby 3.3 support is scheduled to end in March 2027; test the next supported series with this lockfile and its standard-library dependencies before switching. The Monday audit runs independently of publication.

## Rollback

For a content regression, create a PR restoring the last known-good content and assets, keeping the validation workflow. Restore corresponding checks for any intentionally reverted design contract. Pass both checks, merge and verify the resulting deployment SHA. A failed validation or audit does not run the deployment job. Inspect its log and fix or revert the failing change through a PR.

To undo the **entire cutover**, record the current state and last successful baseline SHA. Prepare a revert PR against `master` restoring that baseline source, including removal of the new publisher. Build/test that tree locally before proceeding. An administrator must first adjust required checks that exist only in the workflow being reverted. Wait for or cancel any in-flight publication, merge the reviewed revert, then select **Settings → Pages → Source → Deploy from a branch → master → /(root) → Save**. Verify the managed build and public routes. The restored managed pipeline has its original validation limitations.

## Security review (23 October 2026)

- Updated JSON from 2.21.1 to a patched release for
  [CVE-2026-71847](https://github.com/rubysec/ruby-advisory-db/blob/master/gems/json/CVE-2026-71847.yml).
- Removed the unused remote-theme/Rubyzip dependency chain affected by
  [CVE-2026-85396](https://github.com/rubysec/ruby-advisory-db/blob/master/gems/rubyzip/CVE-2026-85396.yml).
  These findings concern build tooling, not a demonstrated exploit against the
  static website.
- Escaped layout metadata in text and attribute contexts. Repository authors
  remain trusted: Markdown page bodies intentionally support HTML.
- Closed validator gaps for inline event handlers and CSS-selector interpretation
  of fragment identifiers.

No PHP source, Composer dependencies, or PHP server configuration was found in
this repository. It generates static files for GitHub Pages and does not use a
PHP request runtime. The [21 October PHP advisory](https://www.php.net/archive/2026.php#2026-10-21-5)
for CVE-2026-109618 and CVE-2026-109619 therefore requires no PHP patch in this
project. This assessment does not cover other applications or hosting accounts.

## Copyright

Copyright © Martin Bies. All rights reserved. No license is granted for the
website source, design, or personal and academic materials unless explicitly
stated otherwise. Development dependencies recorded in `Gemfile.lock` are not
part of the published website and remain subject to their respective licenses.
