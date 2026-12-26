# Peach Browser

Downloads of Peach, a Chromium browser with a built-in ad blocker and an agent that works with your own AI.

**Get it at [peachbrowser.com](https://peachbrowser.com)** or from the [releases](../../releases/latest).

| Device | File |
|---|---|
| Linux (Ubuntu, Debian, Mint) | `.deb` |
| Linux (others) | `.AppImage`, updates itself |
| Android | [Google Play](https://play.google.com/store/apps/details?id=com.akyyra.carbon) |
| Windows 10 and 11 | [test version](../../releases/tag/v1.1.0-test) |
| macOS 13 or later | [test version](../../releases/tag/v1.1.0-test) |

## What is in this repository

- **Releases:** the files to download. The release called "Update feed" is read by Peach to find updates.
- **`peach-block/`:** the source code of Peach Block, the ad blocker inside Peach. It is a changed version of
  [uBlock Origin Lite](https://github.com/uBlockOrigin/uBOL-home) by Raymond Hill, under the
  [GNU GPL version 3](peach-block/LICENSE). It is not made or supported by the uBlock Origin project.
  `build.sh` fetches the original and `change.py` makes every change.
- **`branding/`:** the Peach icon and branding files.
- **`.github/workflows/build.yml`:** builds and tests the Windows and Mac versions. Peach's own source is not public.
- **`CREDITS.md`:** the other projects Peach is built on.
