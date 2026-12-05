<!-- region TEMPLATE MANAGED -->
<!-- endregion -->

# FFplayx Packaging

<!-- Optional. A banner and badges. -->

<!-- The project description. -->

This repository builds packages for [FFplayx](https://github.com/ciuzhienki/ffplayx).

<!-- Optional when this is a supporting repository. The 2 to 5 ideas that the project rests on, each a plain sentence on what it does and by which means. -->

<!-- Optional. Major platform constraints. -->

Packages target Linux (`x86_64`, Flatpak and Fedora RPM) and Windows (`x64`, MSI and standalone executable).

## Table of Contents

<!-- Update based on the headings, and add anchors for easy reference. -->

- [FFplayx Packaging](#ffplayx-packaging)
  - [Table of Contents](#table-of-contents)
  - [Background](#background)
  - [Install](#install)
  - [Usage](#usage)
    - [Build a Package](#build-a-package)
    - [Release](#release)
  - [Maintenance](#maintenance)
  - [Contributing](#contributing)

## Background

<!-- Optional when this is a supporting repository. Why the project exists, and when to choose the closest alternatives instead. -->

<!-- How this project works. The mental model that users need, with a small example or diagram, and the terms that Install and Usage rely on. Internal architecture belongs in `CONTRIBUTING.md`. -->

Every package builds the desktop player from the FFplayx version recorded in `upstream.env` (`main` before the first release, then a release tag such as `v0.1.0`), paired with a package release number (`PACKAGE_RELEASE`), reusing desktop metadata and icons directly from FFplayx. CI builds all three formats on every push, pull request, and weekly schedule, and publishes signed releases on tags.

<!-- Optional. Cite test results or other evidence under `docs/` to demonstrate the project's advantages. -->

## Install

<!-- Optional. What readers install by hand first. -->

On Windows, install a shared FFmpeg build first with Scoop (`scoop install ffmpeg-shared`) or WinGet (`winget install BtbN.FFmpeg.LGPL.Shared.9.0`).

<!-- The commands that lead to one visible result, with what confirms that they worked. Outline any security considerations, if applicable. -->

Download a package from the latest [release](https://github.com/ciuzhienki/ffplayx-packaging/releases/latest) (or, before the first release, from the artifacts of [CI](https://github.com/ciuzhienki/ffplayx-packaging/actions/workflows/ci.yml)). Verify downloads with `cosign` and `SHA256SUMS`:

```sh
cosign verify-blob --bundle SHA256SUMS.sigstore.json \
  --certificate-identity-regexp '^https://github.com/ciuzhienki/ffplayx-packaging/' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
```

- **Flatpak:** `flatpak install --user ffplayx-<version>-x86_64.flatpak`, then `flatpak run org.ciuzhienki.ffplayx` (installs the GNOME runtime from Flathub on first use if needed).
- **Fedora:** `sudo dnf install ./ffplayx-<version>.x86_64.rpm`. For full codec support (such as H.264 and AAC), swap `ffmpeg-free` for `ffmpeg` from RPM Fusion.
- **Windows:** Install the MSI or run the standalone `ffplayx-<version>-x64.exe`.

## Usage

<!-- The few common use cases in the order that readers meet them, each in a subsection if there are several. Link to `docs/` or the help output for the rest, without repeating examples or listing every option. Outline any security considerations, if applicable. -->

### Build a Package

Each format can also be built locally with [mise](https://mise.jdx.dev) after `mise trust && mise install && mise run init`:

- **Flatpak:** Run `mise run package:flatpak` with `flatpak-builder` (run `mise run update:crates` first while `upstream.env` points to a branch) to write `dist/ffplayx.flatpak`.
- **RPM:** On Fedora, run `mise run package:srpm`, then `sudo dnf builddep dist/*.src.rpm` and `rpmbuild --rebuild dist/*.src.rpm`.
- **Windows:** In Git Bash with Rust, LLVM, the .NET SDK, and a checkout of FFplayx in `ffplayx/`, run `mise run package:windows -- ffplayx`.

### Release

1. The daily [Update](.github/workflows/update.yml) workflow opens a pull request when a new FFplayx release or a new GNOME runtime appears, or run `mise run update:upstream -- v<version>` or `mise run update:runtime` locally.
2. Once CI passes and the change is on `main`, run `mise run release` (which tags `v<version>-<release>`) and `git push --follow-tags` to publish the release and trigger the Copr RPM build. For a packaging-only update to the same FFplayx version, raise `PACKAGE_RELEASE` in `upstream.env` first; the RPM spec takes it, and the version and license of FFplayx, from `scripts/package/srpm`.

## Maintenance

<!-- Maintenance status. By default, write: "This is a personal project maintained during spare time." -->

This is a personal project maintained during spare time.

## Contributing

Follow the style guides in [`docs/style/`](docs/style/).

<!-- The channels for contributions and communication. By default, write: "Open an issue before adding a feature; pull requests are welcome for other changes." -->

Open an issue before adding a feature; pull requests that fix a package are welcome.

<!-- Optional. Some exceptions. -->

Report player bugs to [FFplayx](https://github.com/ciuzhienki/ffplayx/issues), and packaging-only issues (such as a missing Flatpak permission or RPM dependency) here.
