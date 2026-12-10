# OLM for Mac

[日本語](README.md) (Japanese is the primary version; this is a translation)

This is an unofficial port that allows the "OLM Tools" After Effects plugins, originally for Windows, to be used on Mac. It runs on both Apple Silicon and Intel Macs.

> [!WARNING]
> Before using these plugins for important work, please be sure to back up your project.

## Plugins

| Plugin | Bit depth | Notes |
|---|---|---|
| ColorKeep | 8 / 16 / 32 bpc | |
| OLMBlur | 8 / 16 / 32 bpc | |
| OLMColorKey | 8 / 16 / 32 bpc | |
| OLMDirectionalBlur | 8 / 16 / 32 bpc | |
| OLMDistanceGradation | 8 / 16 / 32 bpc | |
| OLMKiraKira | 8 / 16 / 32 bpc | |
| OLMRadialBlur | 8 / 16 / 32 bpc | Rotation mode at high quality is heavy and can take over a minute per 1080p frame |
| OLMSmoother | 8 / 16 bpc | No 32 bpc support (same as the Windows version). In a 32 bpc comp, AE converts the bit depth for it |
| OLMSmoother2 | 8 / 16 / 32 bpc | |
| OLMToonDilate | 8 / 16 / 32 bpc | |
| OLM Anti Anti Alias | 8 / 16 / 32 bpc | New in v1.1.0. The three palette buttons have not yet been tested inside After Effects |
| OLM UV Map | 8 / 16 / 32 bpc | New in v1.1.0 |

## Compatibility with the Windows version

We are developing this port by analyzing the original plugins, aiming for output that is bit-for-bit identical to the Windows version for the same footage and settings.

We compare the results of the original plugin running in an emulator with those of the Mac version across thousands of random combinations of footage, settings, sizes and preview resolutions. In every case the Windows version can render, the outputs match. Please see [How we verify](docs/BETA_SUPPORT.en.md) for details, and [Known limitations](KNOWN_LIMITATIONS.en.md) for known limitations.

## Rust version (in development)

The Rust version under [`rust/`](rust/README.md) supports the 2026-11-12 update of OLM Tools. That update added OLM UV Map and OLM Anti Anti Alias and updated ColorKeep, OLMColorKey, OLMDistanceGradation and OLMSmoother2.

v1.1.0 ships only the two new plugins (OLM Anti Anti Alias and OLM UV Map) from the Rust version. The other ten are the same as in v1.0.0 and are based on OLM Tools as they were before the update.

- For all 12 plugins, we compared the output with the latest original plugins running in an emulator. At every bit depth each plugin supports, the output is bit-for-bit identical wherever the original can render.
- It builds for Windows (x64) and Mac (Apple Silicon and Intel), and automated tests confirm the same results on each.
- For the two new plugins, we confirmed in After Effects 2026 on Mac (Apple Silicon) that exported frames at 8, 16 and 32 bpc match the original plugins. The Rust versions of the other ten will replace the v1.0.0 plugins when all of the following are met:
  - All 12 plugins work in After Effects on Windows and on Mac (Apple Silicon and Intel), and their exported frames match the original plugins.
  - Projects saved with the original plugins or with v1.0.0 open with their settings intact.
  - The output also matches the originals at Draft render quality.
  - Release ZIP files for Mac and Windows, install guides and known-limitation notes are ready.

For validation details and build instructions, see the [Rust README](rust/README.md).

## Requirements

- macOS 11 or later is supported.
- Tested with After Effects 2026 (26.3). Other versions are untested.
- Only CPU rendering is supported (GPU rendering is not supported).

## Installation

Please quit After Effects, then copy the 12 `.plugin` files from the release ZIP into the following folder:

```text
~/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore/
```

> [!NOTE]
> The plugins are not signed or notarized by Apple, so macOS Gatekeeper may show a warning dialog and block them from loading. Signing requires a paid Apple developer membership, so there are no plans for it at the moment. Please see the [installation guide](docs/INSTALL_EN.md) for what to do if macOS blocks them, and for detailed steps.

## Reporting problems

Please report problems via [Issues](https://github.com/onmokoworks/OLM-for-mac/issues). It would be helpful if you could provide the following information:

- macOS and After Effects versions, and whether your Mac is Apple Silicon or Intel
- Plugin name, bit depth, comp size and preview resolution
- The effect settings
- Steps to reproduce, and any warning text or crash log
- If you can share them, the smallest project and footage that show the problem

If the result looks different from the Windows version, please also attach an image rendered by the Windows version with the same footage and settings. It makes the cause much easier to find.

## License

- This port inherits the original OLM plugins' license (Apache License 2.0, by OLM Digital). The license text is in [LICENSE](LICENSE).
- This is an unofficial port. It has no connection with OLM Digital and is not authorized or endorsed by them.
