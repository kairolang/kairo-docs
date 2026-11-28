# Kairo documentation

The source of the Kairo documentation at https://www.kairolang.org/docs/:
the language reference (`language/`), the toolchain (`toolchain/`), the
standard library (`library/`), installation and the implementation status.

Pages are MDX. The paths here match the site's URLs:
`language/ownership.mdx` is https://www.kairolang.org/docs/language/ownership/.
Each page's "Edit page" link opens its file here.

The website renders this repository as a git submodule at
`src/content/docs`. A few tokens are filled in by the site when it builds a
page: `%RELEASE%` is the current Kairo release, `%SEED%` the oldest release
that can build the compiler from source.

## Releases

The pages at the root document the release named in `VERSION`, the one in
development, not the latest published release. When a release ships, its docs
are frozen into `versions/<release>/` with `scripts/cut_release.py`, and
`VERSION` moves to the next release. The site serves a frozen copy at
`/docs/<release>/...`. A frozen copy changes only to correct what that
release's docs say.

## Previewing a change

Maintainers with a checkout of the website repository run its dev server
against this working copy, uncommitted edits included:

```sh
KAIRO_DOCS_DIR=/path/to/kairo-docs npm run dev
```

## License

CC BY 4.0, see `LICENSE`.
