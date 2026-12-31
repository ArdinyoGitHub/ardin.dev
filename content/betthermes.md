Betthermes is a set of personal additions for [Hermes Agent](https://hermes-agent.nousresearch.com), tested on version 0.23.

## Features
- Voice input with [TinyASR](https://github.com/dkaraush/tinyasr): Turkish and English speech-to-text that runs locally on the CPU
- `/effort` changes the reasoning effort without picking the model again
- `/handoff_context` summarises the session into a file and continues from that summary
- `/hermes` runs a Hermes command from inside the terminal interface
- `/se` is a short alias for `/sessions`
- The recent-sessions list hides empty, untitled entries

## Good to know
Some of these patch Hermes itself, so run the installer again after `hermes update`.

MIT license.
