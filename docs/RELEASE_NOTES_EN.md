# OLM for Mac release notes

December 2026 (v1.1.0)

[日本語](RELEASE_NOTES_JA.md)

This is an unofficial Mac port of the Windows After Effects plugin suite "OLM Tools". It is a Universal binary that runs on both Apple Silicon and Intel, supporting macOS 11 and later.

## Changes since v1.0.0

Adds OLM Anti Anti Alias and OLM UV Map, the two plugins introduced in the 2026-11-12 update of OLM Tools.

- OLM Anti Anti Alias: removes anti-aliasing so the image uses only the colors you specify or that it finds automatically. It has three buttons for managing the palette.
- OLM UV Map: maps a texture from another layer using the UV coordinates written in a layer. Interpolation can be Nearest Neighbor, Bilinear or Trilinear.

These two ship ahead of the rest of the Rust version. The other ten plugins are the exact same files as in v1.0.0 and are based on OLM Tools as they were before the 2026-11-12 update.

## Bundled plugins

Includes 12 plugins: ColorKeep, OLMBlur, OLMColorKey, OLMDirectionalBlur, OLMDistanceGradation, OLMKiraKira, OLMRadialBlur, OLMSmoother, OLMSmoother2, OLMToonDilate, OLM Anti Anti Alias, and OLM UV Map.

OLMSmoother supports 8 and 16 bpc, while the other 11 plugins support 8, 16, and 32 bpc.

## Verification of the two new plugins

Output is compared bit-by-bit against the original Windows plugins. For details, see [Verification methods and results](BETA_SUPPORT.en.md).

- Against the originals running in an emulator, 206 cases at each of 8, 16 and 32 bpc all matched.
- In After Effects 2026 on Mac (Apple Silicon), 54 exported cases all matched the originals' results. Reopening the saved projects kept every setting.
- The three palette buttons of Anti Anti Alias work as specified, and Undo and Redo work after pressing them.
- Not yet checked: Intel Macs, Draft quality, and comparison with After Effects on Windows.

## Limitations and installation

GPU rendering is not supported. Other limitations are documented in [known limitations](../KNOWN_LIMITATIONS.en.md).

For installation instructions, see the [installation guide](INSTALL_EN.md). Because this build is not signed with an Apple Developer ID or notarized, instructions for handling Gatekeeper are also included there. If you have v1.0.0 installed, just add the two new plugins (the other ten are the same as in v1.0.0, so overwriting them is fine too).

## License

Inherits the license of the original OLM plugins (Apache License 2.0 by OLM Digital). The full text is available in [LICENSE](../LICENSE). Licenses for other software included in the two new plugins are in THIRD_PARTY_NOTICES.txt and UCRTMATH-NOTICE in the release ZIP. This is an unofficial port and is not affiliated with, authorized, or approved by OLM Digital.
