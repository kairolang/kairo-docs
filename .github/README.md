# Kairo documentation

The source of the Kairo documentation at https://www.kairolang.org/docs/:
the language reference (`language/`), the toolchain (`toolchain/`), the
standard library (`library/`), installation and the implementation status.

Pages are MDX. The paths here match the site's URLs:
`language/ownership.mdx` is `/docs/<release>/language/ownership/` on https://www.kairolang.org, with no release in the address for the latest published release (see Releases).
Each page's "Edit page" link opens its file here.

The website renders this repository as a git submodule at
`src/content/docs`. A few tokens are filled in by the site when it builds a
page: `%RELEASE%` is the current Kairo release, `%SEED%` the oldest release
that can build the compiler from source.

## Releases

The pages at the root document the release named in `VERSION`, the one in
development, not the latest published release. When a release ships, its docs
are frozen into `versions/<release>/` with `scripts/cut_release.py`, and
`VERSION` moves to the next release. The site opens on the latest published
release's docs at `/docs/...`; every other release's, the one in development
included, is at `/docs/<release>/...` and chosen in the version picker. A
frozen copy changes only to correct what that release's docs say.

## Previewing a change

Maintainers with a checkout of the website repository run its dev server
against this working copy, uncommitted edits included:

```sh
KAIRO_DOCS_DIR=/path/to/kairo-docs npm run dev
```

## License

CC BY 4.0, see `LICENSE`.
