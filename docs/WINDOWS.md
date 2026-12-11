# Building games on Windows

Published-route snapshot: **1 November 2026**, PadMint **v0.5.29**.

This page answers one question: **which game builds can run on a Windows
computer with PadMint?** It is about the *build computer*. The result is an
iPhone/iPad `.ipa` (or, for KartPad, an Android pack), not a Windows desktop
game.

On Windows and Linux, the downloaded launcher runs PadMint on the player's
computer and opens its interface in a browser at `127.0.0.1`. Local tools and
builds run on that computer. GitHub Cloud Build is a separate hosted route.

For the whole remaining queue (Mac, Windows, Linux, Chromebooks, UI text and
open decisions), see [What PadMint still needs](REMAINING.md).

The app uses these labels ([Build-route wording](BUILD_ROUTE_COPY.md) records
the exact copy):

- **Build here** (the game page says **Build on this Windows PC**): the game's
  published recipe supports local compilation on this PC. A short note beside
  the build gives the route's known limits; the six new routes say they have no
  device or native x64 check yet.
- **GitHub Cloud Build**: GitHub compiles the app on a temporary Mac for your
  GitHub copy of PadMint; you start the run on GitHub. Your game files are never
  uploaded. DarkPad currently requires a private copy and uses your Actions
  allowance.
- **This iPhone/iPad build needs an Apple Silicon Mac**: the app is built on an
  M1 or newer Mac with Xcode, unless the game's project documents another route.

## Every game from a Windows PC: running list

Updated **1 November 2026** for PadMint **0.5.29**, from the live catalog audit
(`scripts/audit-catalog.py`) and each game's open pull requests. This is the
work queue for "every game can be built from Windows". A game moves to **Build
here** only after the gates in [Active queue](#active-queue) are met.

**Today, from Windows** (counts updated 28 November for PadMint 0.6.11): 25 of
the 31 games with build routes can produce an iPhone/iPad app (8 built locally,
17 on GitHub's Mac), and all 8 ready-made apps install with Sideloadly. Six
other games still need an Apple Silicon Mac for iPhone/iPad: SnapPad, AnnePad,
Ottsel, AgePad (which has a known Steam-version blocker), NightPad and SunPad,
whose 0.4.0 engine builds only on a Mac for now. EctoPad is a separate paused
entry. The eight local Windows builds are experimental: a maintainer has built
each one only on Windows 11 ARM64. SunPad 0.3.0 was the only one whose
Windows-built copy a maintainer installed and played on an iPad.

| Game (port) | From Windows today | Why there is no local Windows build yet | Next fix |
|---|---|---|---|
| Mario Kart Wii (KartPad) | **Build here**: Android game data, iPhone/iPad (experimental) | — | Physical-device check of a Windows-built IPA |
| 19 games on the shared workflow: BallPad, BarrelPad, BellPad, BrawlerPad, CTRPad, ETPad, F0X, GalaxyPad, HarkinianPad, MaskPad, OpenRCT2 Touch, OpenTTDPad, PaperPad, SpaghettiPad, StarshipPad, SunPad, TheftPad, TribesPad, UTP | **GitHub Cloud Build** | The app's engine still needs Apple's SDK to compile; the game is added in the app, so GitHub's Mac can build it | None for players. Local builds follow [spaghettipad#29](https://github.com/chrissotraidis/spaghettipad/pull/29) (merged); PaperPad's pinned downloads wait for [paperpad#24](https://github.com/chrissotraidis/paperpad/pull/24) |
| Perfect Dark (DarkPad) | **GitHub Cloud Build**, private copy of PadMint (0.5.27) | Same as above | A private manual run, then install and play it |
| Halo (HaloPad) | Xbox edition: **HaloPad's own GitHub workflow** | Custom Edition converts the PC game with Wine and Mac tools | No Windows design for Custom Edition yet |
| Conker's Bad Fur Day (SquirrelPad) | **Build here** (experimental), [squirrelpad v0.2.0](https://github.com/chrissotraidis/squirrelpad/releases/tag/v0.2.0) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (103 s). Next: install and play a Windows-built copy on a device |
| GoldenEye 007 (GoldenPad) | **Build here** (experimental), [goldenpad v0.3.0](https://github.com/chrissotraidis/goldenpad/releases/tag/v0.3.0) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (126 s). Next: install and play a Windows-built copy on a device |
| Banjo-Kazooie (BearBirdPad) | **Build here** (experimental), [bearbirdpad v0.3.0](https://github.com/chrissotraidis/bearbirdpad/releases/tag/v0.3.0) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (155 s). Next: install and play a Windows-built copy on a device |
| Donkey Kong 64 (BananaPad) | **Build here** (experimental), [bananapad v0.3.0](https://github.com/chrissotraidis/bananapad/releases/tag/v0.3.0) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (134 s). Next: install and play a Windows-built copy on a device |
| Super Mario Sunshine (SunPad) | Apple Silicon Mac since [sunpad v0.4.0](https://github.com/chrissotraidis/sunpad/releases/tag/v0.4.0) | Its new engine compiles the Super Mario Sunshine decompilation with an LLVM pass plugin, which Clang on Windows can't load, and includes system headers the open-source SDK lacks | A standalone pointer-pass tool and those headers (SunPad's task E8.5). SunPad 0.3.0, on the legacy engine, built on Windows 11 ARM64 and was played on an iPad Pro |
| Super Smash Bros. Melee (MeleePad) | **Build here** (experimental), [meleepad v0.3.0](https://github.com/chrissotraidis/meleepad/releases/tag/v0.3.0) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (3,863 s). Next: install and play a Windows-built copy on a device |
| Pokémon Snap (SnapPad) | Apple Silicon Mac | Reads the ROM while compiling; its decompilation tools still come from a private, locally verified bundle | [snappad#12](https://github.com/chrissotraidis/snappad/pull/12): publish those tools through PadMint's managed tools, then add Windows hosts to the recipe. SnapPad's release pause still applies |
| The Wind Waker (BlueWake) | **Build here** (experimental), [bluewake v0.11.0](https://github.com/chrissotraidis/bluewake/releases/tag/v0.11.0). BlueWake also has ready-to-play Windows and Linux desktop downloads | — | The recipe declares Windows ARM64 and x64 since 0.11.0 (8 November), and PadMint lists them from 0.6.2. The Windows proof ([bluewake#100](https://github.com/chrissotraidis/bluewake/pull/100)) took 2 h 19 min on Windows 11 ARM64 from the original disc, and a contributor built and played an x64 copy. Next: a maintainer installs and plays a Windows-built copy on a device |
| Pokémon Stadium (AnnePad) | Apple Silicon Mac | Reads the ROM while compiling | [annepad#20](https://github.com/chrissotraidis/annepad/pull/20): on 1 Nov one Windows script took the ROM to the game module in 25 min on Windows 11 ARM64 (exact ROM rebuild, generated code matching Mac, module accepted by a matching shell). Next: publish PadMint's IDO, binutils and Rabbitizer builds, then the shell, recipe and device check |
| Dinosaur Planet (DinoPad) | **Build here** (experimental), [dinopad v0.3.1](https://github.com/chrissotraidis/dinopad/releases/tag/v0.3.1) | — | PadMint built the published release from the player's file on Windows 11 ARM64 (196 s). Next: install and play a Windows-built copy on a device |
| Jak and Daxter (Ottsel) | Apple Silicon Mac | Reads the disc while compiling, and its iOS app links the compiled game code | [ottsel#7](https://github.com/chrissotraidis/ottsel/pull/7): on 31 Oct Windows 11 ARM64 extracted, decompiled and compiled the owner's disc, and the game code matched the Mac byte for byte after two compiler fixes. Next: a device check of the changed Mac output, then a game-free app with the compiled game in a private library |
| Age of Empires II: DE (AgePad) | Apple Silicon Mac | Adds the player's installed **Mac** Steam edition and Steam for Mac's libraries to the app | [agepad#15](https://github.com/chrissotraidis/agepad/pull/15): the Steam libraries now download from Valve's public packages on any computer. On 31 Oct, 6 of 8 pinned Steam files no longer matched an installed Steam, so the v0.1.0 Mac route currently fails after Steam updates. Next: an iPad run, a base-app release with the new pins, then the Mac game via SteamCMD on Windows |
| 007: Nightfire (NightPad) | Apple Silicon Mac | Added in 0.5.30; its recipe declares only Mac | Finish its iPad gameplay check first, then assess a Windows route |
| Metroid Prime (EctoPad) | Paused | Its engine (Metaforce) is private until its developers publish it | Wait for Metaforce |
| 8 ready-made apps: CaesarPad, DaggerPad, DevilTouch, Emerald Tablet, KidPad, PeonPad, RAtouch, VaultPad | **No build needed**: download and install with Sideloadly | — | — |

## Managed Windows tools still to publish

SnapPad's and AnnePad's Windows routes rebuild the original N64 ROM from its
decompilation before generating code, which needs the original IDO compilers and
MIPS tools. PadMint does not publish these yet: SnapPad reads a private, locally
verified tool bundle (`scripts/build-windows-module.py --tools`), and AnnePad's
`scripts/build-windows-module.py` takes their paths. The tools, and where PadMint stands:

| Tool | PadMint today |
|---|---|
| IDO 5.3 and 7.1 compilers | Producer and synthetic checks in `scripts/ido-windows`; on 1 Nov it built both in 81 s on Windows 11 ARM64 and they compiled AnnePad's matching ROM; not published |
| Rabbitizer wheel with the unsigned-value fix: `1.14.3+padmint.1` (SnapPad), `1.16.2+padmint.1` (AnnePad) | Producer in `scripts/rabbitizer-windows`; [#227](https://github.com/chrissotraidis/padmint/pull/227) adds the 1.16.2 pin, built on Windows 11 ARM64 on 1 Nov; not published |
| asm-processor (Python implementation) | Preparation in `scripts/asm-processor-windows`; not published |
| MIPS binutils 2.46.1: `as`, `ld`, `ar`, `objcopy`, `strip`, `readelf`, `objdump` | Producer in `scripts/binutils-windows` ([#225](https://github.com/chrissotraidis/padmint/pull/225)): Windows builds give byte-identical fixture outputs to a native build on x64 and ARM64, and built AnnePad's matching ROM; not published |
| Make, Bash and coreutils (MSYS2) | AnnePad only: its script stages 19 pinned MSYS2 packages in the build folder itself, checked against MSYS2's SHA-256 |
| pigment64 0.6.3 | No producer needed: upstream's own [Windows release](https://github.com/decompals/pigment64/releases/tag/0.6.3) archives (`aarch64-pc-windows-msvc` SHA-256 `26dda627…1e86`, `x86_64-pc-windows-msvc` `8feb7c61…4bfc`). On 1 Nov both converted a test image to RGBA16, RGBA32, I8 and IA16 byte-identically to the Mac's 0.6.3 on Windows 11 ARM64. Pinned in `tools.lock.json` by [#226](https://github.com/chrissotraidis/padmint/pull/226), and PadMint installed it on Windows 11 ARM64 |
| uv 0.12.6 (SnapPad's Mac version) | No producer needed: Astral's Windows x64 and ARM64 zips; checksums match Astral's `.sha256` files (`6dda514f…253a`, `df7cb9f2…a6ef`) and both start on Windows 11 ARM64. Pinned in `tools.lock.json` by [#226](https://github.com/chrissotraidis/padmint/pull/226), and PadMint installed it on Windows 11 ARM64 |
| `cpp` | Nothing to add: SnapPad calls it as `cpp -E -x assembler-with-cpp`, which PadMint's managed Clang 21.1.8 already does on Windows (checked 1 Nov) |
| setuptools 80.9.0, wheel 0.45.1, packaging 25.0 build wheels | No producer needed: pure-Python wheels from PyPI, checked against PyPI's SHA-256. Not yet in `tools.lock.json` |

The first four rows (IDO, Rabbitizer, asm-processor and binutils) still need
a pinned, checksummed archive published by PadMint, and the owner's approval to publish
tool binaries. pigment64 and uv are pinned by #226; the build wheels still need
entries pointing at PyPI. Then the SnapPad and AnnePad recipes can declare Windows hosts
the way GoldenPad, BearBirdPad, BananaPad, SquirrelPad and DinoPad do.

## Recently completed

- **0.5.29:** clearer route wording on every host, in three languages: the build
  step names the computer, a note beside it gives the six Windows routes' open
  checks, Linux says installing from Linux isn't tested, and the BlueWake,
  HaloPad and DarkPad cards were corrected.
- **0.5.28:** GoldenPad, BearBirdPad, BananaPad, SquirrelPad, DinoPad and
  MeleePad build for iPhone/iPad on Windows (experimental), from their new
  releases' game-free apps and Windows recipes.
- **0.5.27:** DarkPad joins GitHub Cloud Build (private copy of PadMint) and
  HaloPad's own workflow is listed there, so 17 games build for iPhone/iPad from
  Windows. Every game page uses the same numbered steps on every system.
- **0.5.24:** removed Melee PC, another person's project. The catalog contains
  only Chris's own ports.
- **0.5.23:** added DarkPad's Apple Silicon Mac → iPhone/iPad recipe.
- **0.5.18:** update controls now reflect their actual state: the sidebar update
  label fits, the PadMint updater hides its action while downloading, and a
  missing game file or device gets a direct route back to that step.
- **0.5.17:** the catch-all tab is now **Other routes**, so BlueWake's Windows
  download and paused games are not incorrectly described as Apple Silicon Macs.
- **0.5.16:** the app shows **Build here**, **GitHub Cloud Build**, and **Apple
  Silicon Mac**; GitHub Cloud Build means GitHub's temporary hosted macOS
  build machine. The stale compatibility table was refreshed from live releases.
- **0.5.15:** shared Windows toolchains, cache and retry safety, Unicode paths,
  a private UTF-8 build console and complete cancellation cleanup were released.
- The 0.5.15–0.5.18 infrastructure releases did not enable new game host flags.

## What Windows can build today

| Route | Games | Result | Current status |
|---|---|---|---|
| **Build here with PadMint** | KartPad, GoldenPad, BearBirdPad, BananaPad, SquirrelPad, DinoPad, MeleePad | iPhone/iPad `.ipa` (and a KartPad game-data pack for the published Android app) | Experimental; published recipes. The six N64/GameCube ports download a game-free app from their release and add the module PadMint builds from the player's file. Needs Visual Studio 2022 Build Tools with C++ |
| **GitHub Cloud Build** | BallPad, BarrelPad, BellPad, BrawlerPad, CTRPad, ETPad, F0X, GalaxyPad, HarkinianPad, MaskPad, OpenRCT2 Touch, OpenTTDPad, PaperPad, SpaghettiPad, StarshipPad, SunPad, TheftPad, TribesPad, UTP | iPhone/iPad `.ipa` | Published workflow; not a local Windows build |
| **Separate GitHub workflow** | HaloPad, Xbox edition | iPhone/iPad `.ipa` or Mac app | [Use HaloPad's own repository and workflow](https://github.com/chrissotraidis/projectreach#on-windows-linux-or-any-computer); Custom Edition still needs an Apple Silicon Mac |
| **Private GitHub Cloud Build** | DarkPad | iPhone/iPad `.ipa` | Experimental; [clean hosted build passed](https://github.com/chrissotraidis/padmint/actions/runs/40830430386/job/123303170832), with no IPA uploaded. Installation and gameplay are unvalidated. [Private setup and Actions allowance](GUIDE.md#darkpad-private-github-build) |
| **Apple Silicon Mac** | The other buildable titles, including the Windows proofs below | iPhone/iPad `.ipa`, and for some games a personal Mac app | The app must show **Apple Silicon Mac**; a private Windows proof alone does not enable it |
| **No build needed** | CaesarPad, DaggerPad, DevilTouch, Emerald Tablet, KidPad, PeonPad, RAtouch, VaultPad | iPhone/iPad app from its release | Download and install; add your own game files in the app where required |

**Desktop downloads are separate.** BlueWake 0.10.0 publishes ready-to-play
Windows x64 and Linux x86-64 builds from its own releases. PadMint's Windows
work does not turn the other games into Windows desktop ports.

The 39-entry catalog passed the live recipe audit on 1 November 2026 with
zero inconsistencies. This checks published declarations and links, not fresh
game builds or device acceptance. On 1 November the audit listed Windows hosts for
GoldenPad, BearBirdPad, BananaPad, SquirrelPad, DinoPad and MeleePad.

PadMint 0.5.27 ([PR #216](https://github.com/chrissotraidis/padmint/pull/216))
added the private-repository DarkPad cloud route and made HaloPad's existing
workflow easier to find. Hosted build checks passed, but private manual
dispatch, signing/install and physical gameplay still need validation. It does
not add SquirrelPad, which needs the player's ROM during compilation.

## Windows build proofs that are not enabled yet

These games have a complete or substantial private Windows build, but the
latest **public** recipe still does not offer a local Windows build. The app must
remain labeled **Apple Silicon Mac** until the listed release and device gates
are complete. These proof records come from earlier work; the 29 October
recipe audit did not repeat them. A Windows ARM64 run, an emulated x64 run and a
native x64 run are separate evidence. None of them qualifies Linux: Linux x64
and ARM64 need their own complete builds and acceptance checks.

| Game | Proven on the build side | Missing before Windows can be selected |
|---|---|---|
| [SnapPad #12](https://github.com/chrissotraidis/snappad/pull/12) | Full Windows ARM64 ROM-to-IPA pipeline; byte-identical generated output; warm rebuild performs no compilation | Add Windows hosts to the recipe, publish it, device check; current recipe has no Windows host |

## Remaining local-Windows work

**Partial or blocked:**

| Game | Current position |
|---|---|
| [BlueWake](https://github.com/chrissotraidis/bluewake/pull/100) | Windows and Linux desktop releases work outside PadMint. Its iPhone/iPad route now completes on Windows 11 ARM64 from the original disc through packaged PadMint, and a warm repeat recompiles nothing. A release with Windows hosts and a device check remain. |
| [AnnePad](https://github.com/chrissotraidis/annepad/pull/20) | `scripts/build-windows-module.py` goes from the player's ROM to the game module on Windows in one run (1 Nov, Windows 11 ARM64, 25 min): pret's Make build rebuilds the supported ROM byte for byte, all 1,006 generated files match a Mac generation (two only reordered), and a matching shell accepts the module. It reads IDO, binutils and the Rabbitizer wheel from PadMint, which has not published them yet. |
| [AgePad](https://github.com/chrissotraidis/agepad/pull/15) | The build is a portable Python inject step. Its Steam for Mac files can now be fetched from Valve on any computer and inject succeeded with them on Mac. The Mac game files still have to reach a Windows PC (SteamCMD with the player's own login), and the v0.1.0 recipe's Steam pins are out of date. |
| [Ottsel](https://github.com/chrissotraidis/ottsel/pull/7) | The patched OpenGOAL tools build and run natively on x64 and ARM64 Windows. On Windows 11 ARM64 the supported disc went through extraction, decompilation and `goalc --isa arm64`. Two compiler fixes (a retry outside a `catch` block, and a stable sort in register allocation) make `KERNEL.CGO`, `GAME.CGO` and 320 of 321 outputs byte-identical with the Mac. The iOS app still links the compiled game code, so a game-free shell and module boundary are needed. |

**No local Windows game build recorded here:** BallPad, BarrelPad, BellPad,
BrawlerPad, CTRPad, DarkPad, F0X, GalaxyPad, HarkinianPad, MaskPad, OpenRCT2 Touch,
PaperPad, HaloPad, SpaghettiPad, StarshipPad, TribesPad and UTP. Most already use GitHub
Cloud Build for iPhone/iPad. HaloPad has its own documented GitHub Cloud Build
route for the Xbox edition.

**Paused:** EctoPad, because Metaforce is not publicly available.

## Active queue

Start with [Resume work](https://github.com/chrissotraidis/padmint/blob/main/docs/ROADMAP.md#resume-work)
and recheck each affected PR and release before using this per-game queue.

1. Install and play a Windows-built copy of each new route (GoldenPad,
   BearBirdPad, BananaPad, SquirrelPad, DinoPad, MeleePad) on an iPhone or iPad,
   and repeat one on a native x64 Windows PC.
2. SnapPad: publish its decompilation tools through PadMint's managed tools
   (its backend still reads a private, locally verified bundle), then add
   Windows x64 and ARM64 to the recipe, publish it and run the physical-device
   check. SnapPad's release pause still applies.
3. SunPad: 0.3.0 built on Windows (10 November, with a device check). Its
   0.4.0 engine is Mac only until a standalone pointer-pass tool exists
   (SunPad's task E8.5).
4. BlueWake: publish an iPhone recipe with Windows hosts and the matching app,
   then a device check. The current 0.10.0 desktop downloads are already published.
   AnnePad (#20) and SnapPad (#12) wait for the published IDO, binutils and
   Rabbitizer builds. AgePad needs the Mac game through SteamCMD; Ottsel's game-free shell
   waits for its signed whole-game execution on the Mac: today only part of the
   kernel runs from signed ahead-of-time code (docs/SIGNED_AOT_RECOVERY.md), so a
   module boundary designed now could not be checked on a device.

Do not mark another game as **Build here** merely because a private proof
exists. A row moves to **Build here (experimental)** only after all of these are
true:

- its published recipe lists the exact Windows host(s);
- its matching app shell or complete package is in the release, checksummed,
  and passes `python3 -m padmint audit` and the private release gate;
- PadMint's player check passes on a Mac before tagging and after publishing;
- the released PadMint for Windows runs `padmint make <game> ios` from the
  published release and produces the personal IPA on that host;
- this page, [compatibility](COMPATIBILITY.md), `STATUS.md` and the game catalog
  are updated together.

The **experimental** label comes off only after a Windows-built copy launches on
a physical iPhone/iPad, with audio and saves checked.

## Checking this page

The catalog audit checks the routes declared by current public releases. It
does not run game builds or qualify a host or device:

```sh
PADMINT_HOME=$(mktemp -d) python3 -B scripts/audit-catalog.py --json
```

The JSON `games[].targets[].hosts` records the live host state for every game.
Update the tables above whenever a game release changes that output. A private
build proof belongs in the proof table until the recipe and matching app are
published.
