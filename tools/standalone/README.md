# VISION 1.0.4 standalone packages

This workflow builds Windows x64 and macOS Intel packages for the
[V1.0.4 release](https://github.com/biosciflo/VISION/releases/tag/V1.0.4).
The Python source download is already available. Standalone packages include
their own Python runtime and dependencies.

## Native build workflow

Run the manually triggered **Build VISION 1.0.4 standalone** workflow from the
repository's Actions page. There is no scheduled build. It uses standard
`windows-2022` and `macos-15-intel` public runners, with a 30-minute job limit.
Select both platforms or just a missing platform in the workflow form.
Each job uploads its package to the existing V1.0.4 release only after its
native build and both startup checks pass. Existing assets are not overwritten.

The workflow fixes the original application source to commit
`e319fdd0d6ddc77b3d143c3885675e14ae91757e` and verifies the source package's
checksums before building. It uses the available x64 GitHub toolchains for
this legacy series: CPython 3.8.10 on Windows and 3.8.18 on macOS, with the source package's dependency constraints,
PyInstaller 6.11.1 and pyinstaller-hooks-contrib 2024.10. This documents the
build inputs; it does not claim that separate builds produce identical bytes.

`build.py` packages the original entry point and GUI without changing those
source files. `smoke_hook.py` activates only when `VISION_STARTUP_CHECK=1` is
set. During the check, it verifies the frozen MainWindow, title, child widgets
and event loop, writes a JSON result and exits. Normal application launches do
not activate the hook. Each check has a 90-second limit.

Windows ZIPs retain the complete onedir application, including `_internal`.
Mac ZIPs use `ditto` to preserve framework symlinks, executable permissions and
bundle metadata. The Mac app's ad-hoc signature is checked before packaging
and after extraction. Both extracted applications are launched again before
uploading. The packages include build provenance and dependency license files.

## Platform scope

The Mac package targets Intel x86_64. Apple Silicon needs Rosetta 2 and has not
received a native ARM test. The app has no Apple Developer signature or Apple
notarization. The Windows executable has no commercial signing certificate.

The checks cover startup and packaging on the native runners with Qt's
offscreen platform. They do not establish scientific validation, microscopy
reader coverage or visual layout acceptance.
