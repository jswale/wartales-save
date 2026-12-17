# Wartales: co-op to solo

Converts a co-op [Wartales](https://store.steampowered.com/app/1527950/) save into a single-player save.

**Online: https://jswale.github.io/wartales-save/**

## Usage

1. **Keep a copy** of your original save.
2. Open the page and drop your `.dat` file (or click to choose it).
3. Download the `…_solo.dat` file.
4. Put it in the game's save folder, next to the original.

The conversion runs entirely in your browser: your save is never uploaded. A recent browser is required.

## Command line

The same process is available in Python 3, with no dependencies:

```sh
python convert.py my_save.dat [output.dat]
```

## How it works

The file (`WTA` format) holds three chunks scrambled with a 4-byte word XOR: the header, the signature and the zlib-compressed body. The tool:

1. decodes the chunks and checks that the signature (derived from SHA-1) matches the body;
2. replaces the header's `multi` field (the player list) with `n` (null), which is how the game marks a single-player save;
3. re-encodes and reassembles the file. The body and signature are not modified.

A save that is already single-player, corrupt or in an unexpected format is rejected with a message.

## Disclaimer

Unofficial tool, not affiliated with Shiro Games. Wartales and its artwork (loaded from Steam's servers) belong to © Shiro Games. Use at your own risk.
