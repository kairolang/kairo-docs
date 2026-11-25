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

## Previewing a change

With a checkout of the website next to this one, run the website's dev server
against this working copy, uncommitted edits included:

```sh
KAIRO_DOCS_DIR=/path/to/kairo-docs npm run dev
```

## License

CC BY 4.0, see `LICENSE`.
