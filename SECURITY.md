# Security

## Supported versions

| Version | Security fixes |
|---|---|
| 0.2.x (beta) | Yes |
| Older | No, please update |

## Report a problem

Please do not open a public issue for a security problem. Use **Security > Report a vulnerability** on this repository's GitHub page. Only the maintainer can read it.

Tell us the version of the mod, what happens, how to repeat it, and what somebody could do with it. This is a hobby project of one person: expect a first answer within about a week.

For anything else, such as crashes and billboards in odd places, open a normal issue with your `Karatula.log`.

## What this mod can and cannot do

A code mod for Cities: Skylines II runs with the same rights as the game. There is no sandbox, so only install mods that you trust, and get this one only from this repository or from its page on Paradox Mods.

Karatula itself:

- does not go online, and collects or sends no data;
- writes no files except its options, which the game keeps for it in `ModsSettings/Karatula`. The game also writes its log, and your city's save holds the billboards;
- reads only its own list of billboards, which is built into the mod;
- does not start other programs, uses no native code, and does not change the code of the game or of other mods;
- contains no passwords, keys or accounts.

While a billboard is in your hand, the mod tells the game to let that one kind touch a building. Every other object is checked as always. It is in `Mod/HandSystem.cs`.

The scripts in `Kit/` and `tools/` are for people who make their own pictures or build the mod themselves. They are not part of the published mod.

## Review

The source code was last reviewed for security on 29 December 2026 (version 0.2.0), as a part of the author's development workflow. That covered use of the network, files, processes and native code, loading of libraries, changes to other mods, reading of data, and secrets in the repository. The mod uses no outside packages. No open problems were found.

The review was done with AI tools. It is not an audit by an independent company, and it does not cover the game or other mods.
