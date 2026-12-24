# region TEMPLATE MANAGED
# endregion
# The RPM of the desktop player of FFplayx, for Copr and for CI. scripts/package/srpm makes the source package: the source of FFplayx at UPSTREAM_REF of upstream.env, and its crates, which the build takes without network. It defines above these lines what the spec takes from there: `upstream_version` and `upstream_license`, from the Cargo.toml of FFplayx, and `pkgrel`, the package release of upstream.env, 1 for each version, then 2 and on for a new package of the same version, as the tag of a release of this repository says, such as v0.1.0-2. For a branch, it defines `snapshot` too, the date and commit that the release then names.
# No `debuginfo` package, which Copr would build for nothing, and no debug information for it, which the build of Rust would write only for brp-strip to remove.
%global debug_package %{nil}
%global rustflags_debuginfo 0
# The releases of this repository say what changed, rather than a changelog here.
%global source_date_epoch_from_changelog 0

Name:           ffplayx
Version:        %{upstream_version}
Release:        %{?snapshot:0.}%{pkgrel}%{?snapshot:.%{snapshot}}%{?dist}
# scripts/package/srpm defines the summary, and puts the description in place of %{upstream_description}, from the AppStream file of FFplayx, as scripts/describe reads it.
Summary:        %{upstream_summary}
# FFplayx itself; the crates that it builds into the binary have their own, in vendor/.
License:        %{upstream_license}
URL:            https://ffplayx.ciuzhienki.org
Source0:        https://github.com/ciuzhienki/ffplayx/archive/v%{version}/ffplayx-%{version}.tar.gz
Source1:        ffplayx-%{version}-vendor.tar.xz

BuildRequires:  cargo
BuildRequires:  rust
# FFmpeg comes from `ffmpeg-free-devel` or from the `ffmpeg-devel` of RPM Fusion. `bindgen` loads `libclang`, and asks the `clang` program where its own headers, such as limits.h, are, which `libclang` alone does not find.
BuildRequires:  gcc
BuildRequires:  clang
BuildRequires:  pkgconfig
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavfilter)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libswscale)
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(javascriptcoregtk-4.1)
BuildRequires:  pkgconfig(webkit2gtk-4.1)
BuildRequires:  libxdo-devel
BuildRequires:  desktop-file-utils
BuildRequires:  appstream
Requires:       hicolor-icon-theme

%description
%{upstream_description}

%prep
%autosetup -a 1

%build
cargo build --offline --locked --profile dist --no-default-features --features desktop

%install
install -Dm0755 target/dist/ffplayx %{buildroot}%{_bindir}/ffplayx
install -Dm0644 packaging/ffplayx.desktop %{buildroot}%{_datadir}/applications/ffplayx.desktop
install -Dm0644 public/icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/ffplayx.svg
install -Dm0644 public/icon-512.png %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/ffplayx.png
install -Dm0644 public/icon-192.png %{buildroot}%{_datadir}/icons/hicolor/192x192/apps/ffplayx.png
install -Dm0644 packaging/org.ciuzhienki.ffplayx.metainfo.xml %{buildroot}%{_metainfodir}/org.ciuzhienki.ffplayx.metainfo.xml
# The desktop file keeps its own name here, while Flatpak renames it after the ID of the application, which is what the AppStream file of FFplayx launches; so the copy of this package names `ffplayx.desktop` instead, or software centers find nothing to open. `appstreamcli validate-tree` fails if the desktop file that it names is not in the package.
sed -i 's|>org\.ciuzhienki\.ffplayx\.desktop</launchable>|>ffplayx.desktop</launchable>|' %{buildroot}%{_metainfodir}/org.ciuzhienki.ffplayx.metainfo.xml

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/ffplayx.desktop
appstreamcli validate-tree --no-net %{buildroot}

%files
%license LICENSE.txt
%doc README.md
%{_bindir}/ffplayx
%{_datadir}/applications/ffplayx.desktop
%{_datadir}/icons/hicolor/scalable/apps/ffplayx.svg
%{_datadir}/icons/hicolor/512x512/apps/ffplayx.png
%{_datadir}/icons/hicolor/192x192/apps/ffplayx.png
%{_metainfodir}/org.ciuzhienki.ffplayx.metainfo.xml
