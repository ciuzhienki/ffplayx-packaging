<!-- region TEMPLATE MANAGED -->
<!-- endregion -->

# FFplayx Packaging

<!-- Optional. A banner and badges. -->

<!-- The project description. -->

This repository builds packages for [FFplayx](https://github.com/ciuzhienki/ffplayx).

<!-- Optional when this is a supporting repository. The 2 to 5 ideas that the project rests on, each a plain sentence on what it does and by which means. -->

<!-- Optional. Major platform constraints. -->

Packages target Linux (`x86_64` and `aarch64`, Flatpak, Fedora RPM, and Debian and Ubuntu packages) and Windows (`x64` and `arm64`, MSI and standalone executable).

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

Every package builds the desktop player from the FFplayx version recorded in `upstream.env` (`main` before the first release, then a release tag such as `v0.1.0`), paired with a package release number (`PACKAGE_RELEASE`), reusing desktop metadata and icons directly from FFplayx. CI builds every format on every push, pull request, and weekly schedule, checks the Flatpak with the Flathub linter, and installs the Debian packages from a signed APT repository on the stable Debian, the latest Ubuntu LTS, and the LTS before it. A tag publishes every package of every format as a signed release, publishes the APT repository at `apt.ciuzhienki.org`, and has [Copr](https://copr.fedorainfracloud.org/coprs/ciuzhienki/ffplayx/) build and publish the RPM.

<!-- Optional. Cite test results or other evidence under `docs/` to demonstrate the project's advantages. -->

## Install

<!-- Optional. What readers install by hand first. -->

<!-- The commands that lead to one visible result, with what confirms that they worked. Outline any security considerations, if applicable. -->

On Windows, install with WinGet, which installs the shared FFmpeg of BtbN that FFplayx loads first, and updates with `winget upgrade`:

```powershell
winget install ciuzhienki.FFplayx
```

Or, without administrator rights, with Scoop from [`scoop-bucket`](https://github.com/ciuzhienki/scoop-bucket), with a shared FFmpeg 9 unless one is installed, and update with `scoop update *`:

```powershell
scoop bucket add ciuzhienki https://github.com/ciuzhienki/scoop-bucket
scoop install ciuzhienki/ffmpeg-shared-9
scoop install ciuzhienki/ffplayx
```

On Fedora, install from [Copr](https://copr.fedorainfracloud.org/coprs/ciuzhienki/ffplayx/), which updates with the system:

```sh
sudo dnf copr enable ciuzhienki/ffplayx
sudo dnf install ffplayx
```

For full codec support (such as H.264 and AAC), swap `ffmpeg-free` for `ffmpeg` from RPM Fusion.

On the stable Debian, the latest Ubuntu LTS, or the LTS before it, add the APT repository, which updates with the system:

```sh
sudo install -d /etc/apt/keyrings
curl -fsSL https://apt.ciuzhienki.org/ffplayx-archive-keyring.asc | sudo tee /etc/apt/keyrings/ffplayx-archive-keyring.asc >/dev/null
printf 'Types: deb\nURIs: https://apt.ciuzhienki.org\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/ffplayx-archive-keyring.asc\n' \
  "$(. /etc/os-release && echo "$VERSION_CODENAME")" | sudo tee /etc/apt/sources.list.d/ffplayx.sources >/dev/null
sudo apt update && sudo apt install ffplayx
```

Every package is also in the latest [release](https://github.com/ciuzhienki/ffplayx-packaging/releases/latest), for the Flatpak and Windows, or a system without the repositories above; the artifacts of [CI](https://github.com/ciuzhienki/ffplayx-packaging/actions/workflows/ci.yml) hold those of each run, named `<format>-<platform>-<architecture>`, such as `windows-x64`. Unlike the repositories, a downloaded package does not update itself. Verify downloads with `cosign` and `SHA256SUMS`:

```sh
cosign verify-blob --bundle SHA256SUMS.sigstore.json \
  --certificate-identity-regexp '^https://github.com/ciuzhienki/ffplayx-packaging/' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
```

- **Flatpak:** `flatpak install --user ffplayx-<version>-<release>-<arch>.flatpak`, then `flatpak run org.ciuzhienki.ffplayx` (installs the GNOME runtime from Flathub on first use if needed).
- **Windows:** Install a shared FFmpeg 9 first, with `winget install BtbN.FFmpeg.LGPL.Shared.9.0` or `scoop install ffmpeg-shared`, and the Visual C++ runtime unless another program did, with `winget install Microsoft.VCRedist.2015+.x64` (or `.arm64`). Then install the MSI, which adds `ffplayx` to the Start menu and `PATH` and offers it in Open with, or run the standalone `ffplayx-<version>-<release>-<arch>.exe`, which `ffplayx --register` offers in Open with for the current user.
- **RPM or Debian package:** `sudo dnf install ./ffplayx-<version>-<release>.<dist>.<arch>.rpm`, or `sudo apt install ./ffplayx_<version>-<release>~<system>_<arch>.deb`, where `<system>`, such as `debian.13~trixie`, names the release of Debian or Ubuntu that the package is for.

## Usage

<!-- The few common use cases in the order that readers meet them, each in a subsection if there are several. Link to `docs/` or the help output for the rest, without repeating examples or listing every option. Outline any security considerations, if applicable. -->

### Build a Package

Each format can also be built locally with [mise](https://mise.jdx.dev) after `mise trust && mise install && mise run init`:

- **Flatpak:** Run `mise run package:flatpak` with `flatpak-builder` (run `mise run update:crates` first while `upstream.env` points to a branch) to write `dist/ffplayx-<arch>.flatpak`; with `flatpak-builder-lint` or `org.flatpak.Builder` installed, it also runs the Flathub linter.
- **RPM:** On Fedora, run `mise run package:srpm`, then `sudo dnf builddep dist/*.src.rpm` and `rpmbuild --rebuild dist/*.src.rpm`.
- **Debian package:** On one of those releases, with Rust from `rustup`, `dpkg-dev`, `debhelper`, and a checkout of FFplayx in `ffplayx/`, run `mise run package:deb -- ffplayx`; as root, it installs the build dependencies itself.
- **Windows:** In Git Bash with Rust, LLVM, the .NET SDK, and a checkout of FFplayx in `ffplayx/`, run `mise run package:windows -- ffplayx`.

### Release

Each new FFplayx release is packaged and published without review:

1. The [release webhook](docs/webhook.md) starts the [Follow](.github/workflows/follow.yml) workflow once FFplayx publishes a release. The daily [Update](.github/workflows/update.yml) workflow catches a release that the webhook missed.
2. A pull request points every package at the release, and [CI](.github/workflows/ci.yml) builds and tests them on its branch.
3. Once CI passes, Follow moves `main` to that commit and tags it `v<version>-1`, which publishes the tested packages as a GitHub release and in the APT repository, triggers the Copr RPM build, and opens a pull request of the version to WinGet. The Scoop bucket takes the release in its own daily update.

If `main` already points at the latest release, such as after a merge by hand, Follow tags it as soon as CI passes there.

- **Look for a release now:** `gh workflow run follow.yml --repo ciuzhienki/ffplayx-packaging --ref main`. This also resumes a run that stopped halfway.
- **Hold a release:** Convert its pull request to a draft. To go on, mark it as ready and run Follow. To pause every release, disable Follow.
- **Fix a failure:** Rerun the failed jobs, or push a fix to `main`. After a fix on the branch of the pull request, run Follow.
- **Update the GNOME runtime:** Merge the pull request that Update opens, or run `mise run update:runtime` locally.
- **Release a change to the packages alone:** Raise `PACKAGE_RELEASE` in `upstream.env` and push it to `main`. Then run `mise run release`, which waits for CI and tags `v<version>-<release>`, and `git push origin v<version>-<release>`. The RPM spec takes the number, and the version and license of FFplayx, from `scripts/package/srpm`.

[OpenTofu](https://opentofu.org) deploys the webhook from `infra/` with `tofu -chdir=infra init` and `tofu -chdir=infra apply`, as [`docs/webhook.md`](docs/webhook.md#deploy) describes with the tokens that it needs.

## Maintenance

<!-- Maintenance status. By default, write: "This is a personal project maintained during spare time." -->

This is a personal project maintained during spare time.

## Contributing

Follow the style guides in [`docs/style/`](docs/style/).

<!-- The channels for contributions and communication. By default, write: "Open an issue before adding a feature; pull requests are welcome for other changes." -->

Open an issue before adding a feature; pull requests that fix a package are welcome.

<!-- Optional. Some exceptions. -->

Report player bugs to [FFplayx](https://github.com/ciuzhienki/ffplayx/issues), and packaging-only issues (such as a missing Flatpak permission or RPM dependency) here.
