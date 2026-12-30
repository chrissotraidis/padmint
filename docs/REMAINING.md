# What PadMint still needs

This page answers **"what do we still need to do for PadMint?"** Start here when
continuing work. **Where we are** (30 December 2026, PadMint **0.6.19**) is the
first section; then what is built but not published. The platform counts under
"Where it stands" remain the 12 November snapshot, and the dated sections after it
are history with their evidence. Any PR that finishes an item below updates this
page too.

Montezuma’s Return! builds on Apple Silicon from the player’s U.S. V1.29W ISO.
The three choices are Mac, iPhone/iPad and Nintendo 64. The N64 ZIP contains
four cartridges for emulators. Physical console testing remains open.

Evidence and history live in other files:

- [WINDOWS.md](WINDOWS.md): the Windows evidence for each game
- [TV-TESTS.md](TV-TESTS.md): the latest TV test pass, the open issues and what to retest on a TV
- [COMPATIBILITY.md](COMPATIBILITY.md): the recipe matrix
- [BUILD_ROUTE_COPY.md](BUILD_ROUTE_COPY.md): wording decisions
- [ROADMAP.md](https://github.com/chrissotraidis/padmint/blob/main/docs/ROADMAP.md): longer-term ideas and earlier handoffs

## Where we are (30 December 2026)

Ask "where are we at?" and this section is the answer; the rest of the page has
the detail and the evidence.

- **After 0.6.19, landscape carousel.** The flat carousel now allows for
  a zero-width layout pass during rotation. Its previous width calculation
  triggered an invalid frame warning on the iPhone 17e simulator. A UI test
  checks both carousel styles at XXL, including the title, Play button and
  opening the selected game’s details. All 28 tests passed on each of the
  iPhone 17e and 11-inch iPad Air simulators with no invalid frame warning.
- **PadMint 0.6.19, library layout (build 25).** Rechecked the release on
  the 11-inch iPad Air simulator as well as the iPhone 18 Pro Max. The phone
  checks covered portrait and landscape with controller hints at default
  and larger text sizes. Grid, list, both carousels, game details, the cover
  prompt and Get It were checked. The 21 library unit tests and 6 library UI
  tests passed. Retest on a physical iPad and an external TV with a controller.
  Quick start now explains disk usage and cleanup.
- **After 0.6.19** ([#330](https://github.com/chrissotraidis/padmint/issues/330)).
  Game pages show the space used by that game's downloads and caches and how
  much can be removed. The Storage button opens the existing review screen.
  Shared tools, finished copies outside PadMint and saves are excluded.
  Storage skips linked directories so a cache link cannot count a kept
  download twice or remove it. A temporary-folder test checks the totals
  across games before and after cleanup through the builder's local API.
  With the landscape changes included, Apple's Python ran 569 Builder tests
  on 30 December. All 566 applicable tests passed and three Windows tests
  were skipped. The combined iOS source and tests matched the simulator run above.
- **PadMint 0.6.18, iPhone and iPad versions** ([#328](https://github.com/chrissotraidis/padmint/issues/328)).
  When the Mac cannot reach an iPad, My games shows the local build and when
  PadMint last saw the iPad copy. Only a local build or a confirmed installation
  can trigger an update. Tests cover KartPad 0.8.11 last seen, 0.8.16 built and
  0.8.17 available. A physical iPad disconnect and reconnect still needs a check.
- **Catalog audit, December 13.** The README help check now recognizes explicit
  HTML anchors as well as headings. BlueWake 0.14.0 keeps `#install` above
  its renamed download section. The catalog link and player app are unchanged.
- [PadMint 0.6.17](https://github.com/chrissotraidis/padmint/releases/tag/v0.6.17)
  added Montezuma’s Return! and fixed downloads for
  explicit release tags ([#327](https://github.com/chrissotraidis/padmint/pull/327)).
  On 28 December the catalog audit passed for all 37 published game recipes.
  With 8 ready-made apps and paused EctoPad, the catalog has 46 entries.
  The Windows route audit passed for all 8 games.
- [PadMint 0.6.16](https://github.com/chrissotraidis/padmint/releases/tag/v0.6.16) shipped
  [#314](https://github.com/chrissotraidis/padmint/pull/314) (unified build
  route names and output glossary across EN, ES and PT),
  [#315](https://github.com/chrissotraidis/padmint/pull/315) (Windows route
  audit guardrail and offline `--repo` ownership check),
  [#272](https://github.com/chrissotraidis/padmint/pull/272) (off-main-thread
  iPad cover carousel, measured on physical iPad Pro at 106.8 ms first-6 /
  507.1 ms all 113 faces / 94.7 MB / 29.0 ms max main-loop gap),
  [#294](https://github.com/chrissotraidis/padmint/pull/294) (TV hint bar, Play
  button, square boxes and text size),
  [#172](https://github.com/chrissotraidis/padmint/pull/172) (iPhone SDK POSIX
  file and dynamic-linking headers for off-Mac game modules),
  [#168](https://github.com/chrissotraidis/padmint/pull/168) (local Android and
  Windows build plan),
  [#320](https://github.com/chrissotraidis/padmint/pull/320) (GitHub Cloud Build
  for ETPad and OpenTTDPad),
  [#321](https://github.com/chrissotraidis/padmint/pull/321) (GitHub Cloud Build
  for SunPad and TheftPad), and
  [#322](https://github.com/chrissotraidis/padmint/pull/322) /
  [#323](https://github.com/chrissotraidis/padmint/pull/323) (SquirrelPad Linux
  routes, AgePad installed-game metadata, and refreshed help links).
- **Games:** every catalog game has a published release. On 11 December, the
  non-TV fixes merged earlier in the day shipped as new GitHub Releases (all
  release-gated and catalog-audited):
  [Ottsel 0.1.7](https://github.com/chrissotraidis/ottsel/releases/tag/v0.1.7)
  (ARM64 vector swizzles + LiveContainer VM `max_protection` compatibility for
  [ottsel#17](https://github.com/chrissotraidis/ottsel/issues/17)),
  [AgePad 0.1.4](https://github.com/chrissotraidis/agepad/releases/tag/v0.1.4)
  (clean quit lifecycle),
  [SquirrelPad 0.2.3](https://github.com/chrissotraidis/squirrelpad/releases/tag/v0.2.3)
  (save export/import + Linux ARM64/x86-64 builds),
  [AnnePad 0.2.6](https://github.com/chrissotraidis/annepad/releases/tag/v0.2.6)
  (fragment eviction),
  [SnapPad 0.2.5](https://github.com/chrissotraidis/snappad/releases/tag/v0.2.5)
  (MIPS binutils retry + guide cleanup),
  [SpaghettiPad 0.2.4](https://github.com/chrissotraidis/spaghettipad/releases/tag/v0.2.4),
  [HarkinianPad 0.2.5](https://github.com/chrissotraidis/harkinianpad/releases/tag/v0.2.5),
  [SunPad 0.4.1](https://github.com/chrissotraidis/sunpad/releases/tag/v0.4.1)
  (NSO GameCube Bluetooth controller + controller disconnect crash fix from
  [sunpad#94](https://github.com/chrissotraidis/sunpad/pull/94)),
  and [Emerald Tablet 0.1.1 Preview 4](https://github.com/chrissotraidis/emeraldtablet/releases/tag/v0.1.1-preview.4)
  (mission victory fix).
  Six repos with merged TV/HDMI fixes (`etpad`, `kidpad`, `daggerpad`,
  `meleepad`, `tribespad`, `goldenpad`) stay held from publishing until Chris
  retests them on a TV with a controller; each repo now records that hold in its
  own docs. Also merged on 11 December:
  [bluewake#618](https://github.com/chrissotraidis/bluewake/pull/618) (Wind
  Waker styled settings menu),
  [bluewake#687](https://github.com/chrissotraidis/bluewake/pull/687) (Back+X/Y
  controller save/load state),
  [bluewake#695](https://github.com/chrissotraidis/bluewake/pull/695) (opt-in
  HUD corner hide/fade), and
  [kartpad#622](https://github.com/chrissotraidis/kartpad/pull/622) (Retro
  Rewind comparison `.rkg` ghost transfer, superseding #375),
  [bluewake#696](https://github.com/chrissotraidis/bluewake/pull/696) (texture
  pack load status and loaded-texture count, #336),
  [bluewake#697](https://github.com/chrissotraidis/bluewake/pull/697) (Windows
  DXGI/PDH and macOS IOKit performance monitor sampling, #535),
  [bluewake#698](https://github.com/chrissotraidis/bluewake/pull/698) (Linux
  x86-64/ARM64 extractor-only iOS module source builds),
  [bluewake#347](https://github.com/chrissotraidis/bluewake/pull/347) (Android
  input recovery and `-Xcheck:jni` safety),
  [RecompCore#39](https://github.com/chrissotraidis/RecompCore/pull/39) (Picto
  Box cold-cache Metal fix),
  [emeraldtablet#8](https://github.com/chrissotraidis/emeraldtablet/pull/8) +
  [emeraldtablet#9](https://github.com/chrissotraidis/emeraldtablet/pull/9),
  [ottsel#15](https://github.com/chrissotraidis/ottsel/pull/15) +
  [ottsel#7](https://github.com/chrissotraidis/ottsel/pull/7),
  [agepad#25](https://github.com/chrissotraidis/agepad/pull/25) +
  [agepad#23](https://github.com/chrissotraidis/agepad/pull/23),
  [sunpad#94](https://github.com/chrissotraidis/sunpad/pull/94) (superseding
  #83), [tribespad#50](https://github.com/chrissotraidis/tribespad/pull/50) +
  [tribespad#47](https://github.com/chrissotraidis/tribespad/pull/47),
  [goldenpad#63](https://github.com/chrissotraidis/goldenpad/pull/63),
  [snappad#12](https://github.com/chrissotraidis/snappad/pull/12),
  [annepad#20](https://github.com/chrissotraidis/annepad/pull/20),
  [meleepad#63](https://github.com/chrissotraidis/meleepad/pull/63),
  [etpad#6](https://github.com/chrissotraidis/etpad/pull/6),
  [kidpad#8](https://github.com/chrissotraidis/kidpad/pull/8),
  [daggerpad#12](https://github.com/chrissotraidis/daggerpad/pull/12),
  [harkinianpad#28](https://github.com/chrissotraidis/harkinianpad/pull/28),
  [SpaghettiKart#1](https://github.com/chrissotraidis/SpaghettiKart/pull/1) +
  [spaghettipad#29](https://github.com/chrissotraidis/spaghettipad/pull/29),
  [altstore#5](https://github.com/chrissotraidis/altstore/pull/5), and the
  release-unpause PRs
  [bananapad#29](https://github.com/chrissotraidis/bananapad/pull/29),
  [bearbirdpad#34](https://github.com/chrissotraidis/bearbirdpad/pull/34), and
  [dinopad#27](https://github.com/chrissotraidis/dinopad/pull/27).
- **Chris's iPad (iPad Pro 12.9-inch, 6th generation):** every catalog game is
  at or ahead of its published release, including KartPad 0.8.13 (279), SunPad
  0.4.0 (22) with #94, MeleePad 0.4.1 (47), the held TV builds, and the 11
  December candidate builds (EmeraldTablet #8, AgePad #25, SquirrelPad #18,
  AnnePad #26, Ottsel #15, TribesPad #50), and each answers its
  padmint-<game> link. The PadMint library app on it is 0.6.15 (21) with
  #272 + #294.
- **Backups on the Mac:** one latest verified backup per game in
  `~/.codex/private/ipad-backups-20261119/<game>` (its manifest.json names it),
  and the library app's in `~/.codex/private/tv-rollout/staging/padmint-abrmqbd6`.
  Older backups were deleted on 29 November. TribesPad's backup leaves out the
  Vengeance game files, which come from `tribespad/ref/downloads/TribesVengeance.zip`.
  DinoPad's ROM for local builds is `dinopad/ref/dino.z64`.
- **Waiting on Chris:** the TV retest of the held builds ([TV-TESTS.md](TV-TESTS.md)
  says what to check on each) and the [decisions](#decisions-only-chris-can-make)
  at the end of this page.
- **Next work without Chris:** the [queue](#the-queue-in-order), starting with
  Windows and Linux routes; the open bugs listed under the table below.

## To do: week of 7 December 2026

1. **TV session (Chris).** Test the held builds in the table below on a TV with a controller, as [TV-TESTS.md](TV-TESTS.md) describes. Each one that passes is merged, released and player-checked, then its row leaves the table.
2. **Windows tool builds (Chris decides).** Publishing PadMint's Windows IDO, binutils, Rabbitizer and asm-processor builds (decision 2 at the end of this page) unblocks SnapPad and AnnePad on Windows.
3. **Library carousel ([#272](https://github.com/chrissotraidis/padmint/pull/272)).** Done: verified on physical iPad Pro and merged on 11 December.
4. **Old drafts.** Done: [#168](https://github.com/chrissotraidis/padmint/pull/168) and [#172](https://github.com/chrissotraidis/padmint/pull/172) merged on 11 December.

## Not published yet: come back to these

Built and tested as far as possible without a TV, but **held** until Chris
retests them on a TV (iPad connected to a TV, with a controller). Each one is
installed on Chris's iPad and sits on a draft PR. When one passes the TV
retest: merge its PR, bump the version if that version is already published,
tag, run `scripts/player-check.sh` before and after, and move its row out
of this table. What to test on the TV for each is in [TV-TESTS.md](TV-TESTS.md).

| App | Built and on the iPad | PR | Fixes | Before release |
|---|---|---|---|---|
| MeleePad | 0.4.1 (47) (and `main` verified live on iPhone 14) | [meleepad#63](https://github.com/chrissotraidis/meleepad/pull/63) (merged; hold merged in [meleepad#86](https://github.com/chrissotraidis/meleepad/pull/86)) | TV orientations + v1.02 wait loops (#85) | 0.4.1 is published, so release after TV retest as 0.4.2 |
| TribesPad | 0.3.2 (8) + #50 | [tribespad#47](https://github.com/chrissotraidis/tribespad/pull/47), [tribespad#50](https://github.com/chrissotraidis/tribespad/pull/50) (merged; hold in [tribespad#52](https://github.com/chrissotraidis/tribespad/pull/52)) | Tribes 2 crash on Play; TV display; Starsiege controller input | Release as 0.3.2 after TV retest |
| KidPad | 2.0.1 (4) | [kidpad#8](https://github.com/chrissotraidis/kidpad/pull/8) (merged; hold in [kidpad#10](https://github.com/chrissotraidis/kidpad/pull/10)) | Screen flashing on the TV | The existing 2.0.1 tag points at the previous main: release as 2.0.2 after TV retest |
| ETPad | 0.1.1 (3) | [etpad#6](https://github.com/chrissotraidis/etpad/pull/6) (merged; hold in [etpad#8](https://github.com/chrissotraidis/etpad/pull/8)) | Crash when the TV disconnects | 0.1.1 is published, so release as 0.1.2 after TV retest |
| GoldenPad | 0.3.3 (22) | [goldenpad#63](https://github.com/chrissotraidis/goldenpad/pull/63) (merged; hold in [goldenpad#65](https://github.com/chrissotraidis/goldenpad/pull/65)) | Right-stick speed setting; TV display (#62, merged) | Release as 0.3.3 after TV retest |
| DaggerPad | 0.1.1 (7) | [daggerpad#12](https://github.com/chrissotraidis/daggerpad/pull/12) (merged; hold in [daggerpad#14](https://github.com/chrissotraidis/daggerpad/pull/14)) | iPad controller scheme; TV display (#11, merged) | Release after TV retest |
| KartPad | (TV change not built) | branch `codex/tv-extended-display-rebased` | TV orientations | 0.8.13 shipped without it; ship it with the next KartPad release |

Also open:
- **GoldenPad textures:** remains open with no fix yet.

On 28 November every catalog game on Chris's iPad was at or ahead of its
published release (KartPad 0.8.13 and SunPad 0.4.0 included), and each answers
its padmint-<game> link.


## The goal

Every game in the catalog builds on the player's own Mac and on the player's own
Windows PC. A copy built on each has been installed and played on a device.
Linux and Chromebook players get a tested answer about what they can do. Every
PadMint page uses the same name for the same thing, in English, Spanish and
Portuguese.

## Where it stands

The 12 November counts cover the 39 entries players can use: 31 games PadMint builds and 8
ready-made apps. EctoPad is paused and not counted.

| Measure | Mac (Apple Silicon) | Mac (Intel) | Windows PC | Linux |
|---|---|---|---|---|
| The player can end up with an iPhone/iPad app by any route, including GitHub's Mac | 38/39 (97%) | 26/39 (67%) | 34/39 (87%) | 27/39 (69%), but installing needs a Windows PC or Mac |
| The player's own computer builds it (ready-made apps count) | 38/39 (97%) | 9/39 (23%) | 17/39 (44%) | 10/39 (26%) |
| Built games only, on the player's own computer | 30/31 (97%) | 1/31 (3%) | 9/31 (29%) | 2/31 (6%) |
| A copy built there has been installed and opened or played on a device | Every game's latest build as of 18–21 October opened on an iPad with iPadOS 27; NightPad, added in 0.5.30, has been installed on an iPad, with broad gameplay checks still open | 0 of 1 | 1 of 9 (SunPad, 10 November) | 0 of 2 |

An Intel Mac builds only KartPad itself (its recipe is the only one declaring
`macos-x86_64`); everything else comes from GitHub's Mac or the ready-made apps,
which Sideloadly installs from an Intel Mac too. Earlier versions of this page
counted only Apple Silicon Macs under "Mac".

The Mac's one miss was **AgePad**: 6 of its 8 pinned Steam files no longer matched
an installed Steam, so v0.1.0 stopped after Steam updates (reproduced on 8
November). [AgePad 0.1.2](https://github.com/chrissotraidis/agepad/releases/tag/v0.1.2)
(4 December) downloads the pinned Steam for Mac libraries from Valve and is made
for the 29 November game update; it ran on the iPad and its player check passed. HaloPad's `actool`
failure ([#220](https://github.com/chrissotraidis/padmint/issues/220)) is fixed
in [HaloPad 0.3.14](https://github.com/chrissotraidis/projectreach/releases/tag/v0.3.14)
(5 November).

The Windows counts break down as follows:

- 8 games build locally, all experimental and all built by a maintainer only on
  Windows 11 ARM64. Their recipes also declare Windows x64, but no maintainer's
  build has run on a native x64 PC (a BlueWake contributor built and played an
  x64 copy). SunPad 0.3.0 (10 November) was the first whose Windows-built copy
  a maintainer played on an iPad. SunPad 0.4.0's new engine builds only on a
  Mac for now.
- 17 build on GitHub's Mac.
- All 8 ready-made apps install with Sideloadly.
- 6 games still need an Apple Silicon Mac: SnapPad, AnnePad, Ottsel, AgePad,
  NightPad and SunPad. HaloPad's Custom Edition also needs a Mac.

Linux can build KartPad locally (x64 and ARM64 in its published recipe,
experimental) and can start the same cloud builds.

**Linux test builds, 8 November.** The six N64 and GameCube Windows routes also
build on Linux with a two-line recipe change: the Windows module steps run on
Linux too. In clean Debian 12 containers on a Mac (ARM64, and x86-64 under
Rosetta), PadMint 0.5.34 built each one from its latest release, the owner's
game file and the published base app. Each IPA was the published app plus the
game module, with only `Info.plist` changed (the launch link). Linux players
need a C++ compiler (`build-essential`), because the route builds small
generator tools natively, the same reason Windows asks for Visual Studio.

| Game | Linux ARM64 | Linux x86-64 | Recipe PR |
|---|---|---|---|
| BearBirdPad | 34 s | 841 s | [bearbirdpad#29](https://github.com/chrissotraidis/bearbirdpad/pull/29) |
| GoldenPad | 24 s | 56 s | [goldenpad#54](https://github.com/chrissotraidis/goldenpad/pull/54) |
| BananaPad | 282 s | 95 s | [bananapad#24](https://github.com/chrissotraidis/bananapad/pull/24) |
| SquirrelPad | 316 s | 89 s | [squirrelpad#11](https://github.com/chrissotraidis/squirrelpad/pull/11) |
| DinoPad | 317 s | 117 s | [dinopad#22](https://github.com/chrissotraidis/dinopad/pull/22) |
| MeleePad | 885 s | 1,116 s | [meleepad#60](https://github.com/chrissotraidis/meleepad/pull/60) |

Times include fresh tool downloads on ARM64 but not on x86-64, so they don't
compare. Players get Linux for each game with its next release, whose recipe
PadMint reads; all six PRs merged to their respective `main` branches on
10 December 2026 (not yet published in new game releases). The published local Linux
route counted above is KartPad's (SunPad's ended with 0.4.0). No Linux-built
copy has been played on a device, and no run used a native Linux PC.

## Display and touch releases — 16 November 2026

On 15 November, 28 releases were published with the window/scene and controller
changes: AnnePad, BallPad, BananaPad, BarrelPad, BearBirdPad, BellPad, BrawlerPad,
CaesarPad, CTRPad, DaggerPad, DarkPad, DevilTouch, DinoPad, Emerald Tablet, F0x,
GalaxyPad, HarkinianPad, MaskPad, NightPad, OpenRCT2 Touch, PaperPad, RATouch,
SnapPad, SpaghettiPad, StarshipPad, TribesPad, UTP and VaultPad. Every attached
file passed PadMint's audit and the private reference gate before publication.
HaloPad 0.3.16 and PeonPad preview.2 were already live. These are release/build
results; physical TV and controller acceptance is still pending.

## TV test pass — 26 November 2026

Every port was played on an iPad connected to a TV with a controller. Twelve
passed and shipped on 27 November (DevilTouch, VaultPad, CaesarPad, PeonPad,
RAtouch, SquirrelPad, ETPad, BearBirdPad, OpenTTDPad, BananaPad, DinoPad,
Emerald Tablet), and the TV changes for DaggerPad, AgePad and GoldenPad are
merged. On 28 November each open issue got a fix on a draft PR: MeleePad's load
speed, the Tribes 2 crash, KidPad's flashing (plus an ETPad crash on TV
disconnect found in the logs), AgePad's first-launch exit, GoldenPad's
right-stick speed, DaggerPad's controller scheme and the PadMint logo. Tribes,
KidPad, AgePad, GoldenPad, PadMint, MeleePad, ETPad and DaggerPad are on the
iPad. AgePad's black screen on quit is still open, and RAtouch's sidebar needs
only a TV check.
[TV-TESTS.md](TV-TESTS.md) has what Chris retests on the TV for each.

Post-publish checks use `scripts/player-check.sh` from PadMint main, Apple's
Python 3.9, no source checkout and an empty PadMint folder. All 22 original
post-publish checks pass: AnnePad, BallPad, BananaPad, BarrelPad, BearBirdPad,
BellPad, BrawlerPad, CTRPad, DarkPad, DinoPad, F0x, GalaxyPad, HarkinianPad, MaskPad,
NightPad, OpenRCT2 Touch, PaperPad, SnapPad, SpaghettiPad, StarshipPad, TribesPad
and UTP. DarkPad initially stopped at the catalog mismatch.
[#274](https://github.com/chrissotraidis/padmint/pull/274) is merged and
[PadMint 0.6.6](https://github.com/chrissotraidis/padmint/releases/tag/v0.6.6)
is published: its experimental Mac source-build route is intentionally unoffered.
All 32 CI checks passed, including the clean Mac builds and the Linux x64
compiler probe; all five release assets passed both gates. After space was
freed, DarkPad 0.1.1 passed its clean local player check on 16 November in
about seven minutes, using PadMint main `3bbf6c0`.
The other earlier failures were network failures and passed on retry.
SnapPad's binutils download retry robustness fix merged on 10 December in
[snappad#22](https://github.com/chrissotraidis/snappad/pull/22).

The live catalog audit checked all 41 entries with zero problems.

Release state rechecked on GitHub:

- **BlueWake 0.12.0 is published** (15 November at 23:20 UTC), with all six
  assets and verified checksums. Its README update #611 is merged and the
  superseded 0.11.1 draft was deleted. **Correction to the earlier status:**
  the Windows ZIP's translated-code finding is explicitly accepted by
  [BlueWake's release rules](https://github.com/chrissotraidis/bluewake/blob/main/AGENTS.md#releases).
  Its [release record](https://github.com/chrissotraidis/bluewake/blob/main/docs/status/RELEASE_0.12.0.md)
  also records inspection of the unpacked AppImage. The prior report treated
  the desktop exception as a blocker incorrectly; PadMint's generic gate has
  not been weakened. Its fresh post-publish iOS player check passed on
  16 November in 84.7 minutes with Apple Python 3.9.6, local training and an
  empty PadMint folder; the earlier disk-space stop is resolved.
- **KartPad 0.8.11 is now stable/latest**, promoted after its initial
  15 November prerelease; PadMint's live audit selects it.
  [kartpad#573](https://github.com/chrissotraidis/kartpad/pull/573) is merged.
  Its separate release task completed the post-publish Android, iPhone/iPad
  and Mac player checks against the stable version;
  [kartpad#574](https://github.com/chrissotraidis/kartpad/pull/574) is merged.
  Physical-device acceptance remains separate.
- **AgePad 0.1.1:** [agepad#15](https://github.com/chrissotraidis/agepad/pull/15)
  is merged (29 November recheck), but AgePad's latest release is still v0.1.0.
  Releasing 0.1.1 waits with the held TV fix
  ([agepad#20](https://github.com/chrissotraidis/agepad/pull/20)).
- **EctoPad:** [#10](https://github.com/chrissotraidis/ectopad/pull/10) is merged
  and stacked [#11](https://github.com/chrissotraidis/ectopad/pull/11) is closed
  (29 November recheck). EctoPad stays paused in the catalog.
- **Touch-only drafts:** GoldenPad 0.3.2, MeleePad 0.3.1, SunPad 0.3.2,
  SquirrelPad 0.2.1 and Ottsel 0.1.1 were authorized and published on 16 November
  JST. All 14 assets passed both gates, their recipes match the release commits
  and catalog, and all tags point at those commits. Their release records
  document passing pre-tag player checks. Fresh post-publish checks pass for
  GoldenPad (11.8 minutes), SquirrelPad (18.5 minutes), Ottsel (8.5 minutes),
  MeleePad (47 minutes) and SunPad (26.3 minutes). All five checks used Apple
  Python 3.9.6, an empty PadMint folder and the public release, without a
  checkout. README corrections are merged. Physical TV/controller
  acceptance remains pending.

## Chromebooks

No Chromebook has been tested, and the README says so. The answer below follows
from the routes that exist.

- **Browser only** (Linux not turned on, or a school or work Chromebook that
  blocks it): the player can start GitHub Cloud Build for the 21 cloud games
  with a free GitHub account. Installing the resulting `.ipa` needs a Windows PC
  or Mac, because Sideloadly has no ChromeOS or Linux version.
  [KartPad's Android download](https://github.com/chrissotraidis/kartpad/releases/latest)
  should install on a Chromebook that runs Android apps.
- **With ChromeOS's Linux turned on:** PadMint for Linux should run (it needs
  Python 3.9+ and Git). The player then gets the Linux routes: KartPad locally,
  plus the 21 cloud builds. KartPad's first build needs about 12 GB free on a
  Mac, and Linux probably needs about as much, which is a lot for a cheap
  Chromebook. Many cheap Chromebooks have ARM chips. Full game builds have now
  passed on Linux ARM64 in containers (see the table above), but not on a
  Chromebook.
- **To do:** one KartPad build and one cloud build on an Intel/AMD Chromebook
  and on an ARM Chromebook. Then update the README row from "untested".

## The queue, in order

### 1. Prove the routes already published

Nothing new needs building for this step. It turns "experimental" into "works".

- Install and play a Windows-built copy of **KartPad, GoldenPad, BearBirdPad,
  BananaPad, SquirrelPad, DinoPad and MeleePad** on an iPhone or iPad. For each
  game that passes, remove its Windows note (`host_notes` in the catalog) and
  its experimental label. Never upgrade a label without a recorded run.
- Build at least one of them on a **native x64 Windows PC**. All Windows
  evidence so far comes from Windows 11 ARM64.
- Run **GitHub Cloud Build end to end** once: fork, run, download, sign with
  Sideloadly, play. The hosted builds pass, but nobody has installed one yet.
  Do the same for DarkPad's private route.
- **Done when** [WINDOWS.md](WINDOWS.md) records a device result for each game.

### 2. Bring the seven Mac-only games to Windows

A game counts as done when its published recipe declares Windows hosts,
`scripts/player-check.sh` passes, and a copy built on Windows plays on a device.

| Game | What blocks it | Next step |
|---|---|---|
| BlueWake | Done except the device check: 0.11.0 (8 November) publishes a recipe with Windows ARM64 and x64 for iPhone/iPad, and the catalog lists them (`ios_hosts`) from PadMint 0.6.2. Between the release and that change, Windows showed BlueWake dimmed | A maintainer installs and plays a Windows-built copy on an iPhone or iPad |
| SunPad | Done in [0.3.0](https://github.com/chrissotraidis/sunpad/releases/tag/v0.3.0) (10 November): Windows ARM64 and x64 (and Linux) in the recipe and catalog, the player check passed, and a Windows-built copy was played on an iPad ([goal](SUNPAD_WINDOWS_GOAL.md)) | A native x64 Windows PC |
| SnapPad | [snappad#12](https://github.com/chrissotraidis/snappad/pull/12) uses a private tool bundle | PadMint publishes its Windows IDO, binutils, Rabbitizer and asm-processor builds (**needs Chris's approval**). SnapPad's release pause still applies |
| AnnePad | [annepad#20](https://github.com/chrissotraidis/annepad/pull/20) built the ROM-to-module step on Windows in 25 min | The same tool publication, then the shell, recipe and device check |
| Ottsel | [ottsel#7](https://github.com/chrissotraidis/ottsel/pull/7): Windows output matches the Mac byte for byte | Device-check the changed Mac output, then a game-free app with a private game library |
| AgePad | Builds on Mac again since 0.1.2, which downloads the pinned Steam for Mac from Valve (3 December) | The Mac game files via SteamCMD on Windows |
| NightPad | Added in 0.5.30; its recipe declares only Mac | Finish its iPad gameplay check first, then assess a Windows route |
| HaloPad Custom Edition | Converts the PC game with Wine and Mac tools | No Windows design yet. The Xbox edition is covered by HaloPad's own GitHub workflow |

### 3. Build the GitHub-only games on Windows itself

Sixteen games (the 15 shared cloud games plus DarkPad) build for iPhone/iPad
from Windows only on GitHub's Mac. Their engines still compile against Apple's
SDK. This is the largest piece left for "the whole catalog on Windows".

Prove the pattern on one game, then repeat it for the rest. The pattern is
started in [spaghettipad#29](https://github.com/chrissotraidis/spaghettipad/pull/29)
(cross-host module tooling, draft since 2 October) and PadMint's
[#172](https://github.com/chrissotraidis/padmint/pull/172) (iOS SDK headers,
draft). PaperPad also waits on
[paperpad#24](https://github.com/chrissotraidis/paperpad/pull/24). Until then,
GitHub's Mac keeps these games available from Windows.

### 4. Linux and Chromebooks

- Find and test one way to install an iPhone app from Linux. Until then, the
  Linux pages send the `.ipa` to a Windows PC or Mac.
- The six newer Windows routes now have Linux ARM64 and x86-64 container runs
  and recipe PRs (table above). Next: release each game with its Linux recipe
  (`scripts/player-check.sh` before and after), then one device check of a
  Linux-built copy and one run on a native Linux PC.
- Test Chromebooks as described [above](#chromebooks).

### 5. UI text that makes sense everywhere

Words players see live in [`padmint/say.py`](https://github.com/chrissotraidis/padmint/blob/main/padmint/say.py) (English,
Spanish and Portuguese). [BUILD_ROUTE_COPY.md](BUILD_ROUTE_COPY.md#canonical-glossary)
now holds the short canonical glossary, and `padmint/say.py`, catalog route
tags, the README, `scripts/audit-catalog.py` and the UI tests all use it:

- **One name per route** in tabs, tags, buttons, cards, the README and the CLI:
  - Local build: **Build on this computer** (with game-page headings naming the
    exact host: *Build on this Mac*, *Build on this Windows PC*, *Build on this
    Linux computer*).
  - Cloud build: **Build on GitHub's Mac** (with sub-route qualifiers such as
    *(Xbox edition)* or *(experimental)*).
  - Unavailable on this computer: **Needs an Apple Silicon Mac** (Apple
    Silicon-only games) and **Needs another computer** (exact-host or mixed
    off-Mac tabs and tags).
  - Ready-made download: **Download the app** (route label) and **ready-made
    app** (prose noun).
- **One meaning per output word:** **app** (installed program or base app),
  **copy** (your personal output or the original game you own), **build** (the
  compiling process), and **.ipa** (the lowercase iPhone/iPad installer file).
  Spanish also uses *esta computadora* consistently and avoids mixing
  *aplicación*/*aplicativo* with *app*.
- **Verified:** `tests/test_say.py` (`RouteGlossaryTests`) checks rendered
  `ui.player_data(lang)` output for Apple Silicon Mac, Intel Mac, Windows x64
  and Linux x64 in English, Spanish and Portuguese.

### 6. Game updates and previews

A minor game update usually needs **no PadMint release**. On every build,
PadMint reads the recipe (`*-padmint.json`) attached to the game's latest
GitHub release, skipping releases without one. For a game release:

1. Attach its recipe. Windows routes also need the Windows recipe and the
   game-free app.
2. Run `scripts/player-check.sh` before tagging and after publishing.

Players get the update the next time they build. Cloud players press **Sync
fork** and run the workflow again. PadMint itself changes only when something
the catalog describes changes: the computers a game builds on, the programs it
needs, the game file it asks for, its install steps or its card art.

Recent completion:

- **ETPad joined the catalog** in PadMint 0.6.10 (18 November) and SunPad 0.4.0
  in 0.6.11 (28 November). The Choose-file fix
  ([#296](https://github.com/chrissotraidis/padmint/pull/296)) shipped in 0.6.11,
  so [#295](https://github.com/chrissotraidis/padmint/issues/295) can be closed.

- **DarkPad 0.1.1 catalog reconciliation (16 November).** Its published recipe
  includes an experimental Mac Catalyst target, while its player documentation
  directs Mac users to a source build. The catalog records that target as
  intentionally unoffered; iPhone/iPad remains the PadMint route. This catalog correction shipped in PadMint 0.6.6 with Chris's approval;
  the post-publish DarkPad player check passed on 16 November. The earlier `--recipe` check missed this
  because it only reports hidden iPhone build hosts, not additional targets.
  CI also exposed the Linux x64 module compiler needing `libxml2.so.2` on the
  new Ubuntu 26.04 runner. The existing ARM64 library check and local link to
  the newer system library now cover x64 too. The Ubuntu 26.04 module probe
  passes, and 529 local Python tests pass (three skipped).

Still open:

- **Download-only previews (shipped in 0.6.7).**
  The download button already opens the full releases page, including previews;
  the computer app's version lookup was still using stable-only `/releases/latest`.
  It now reads the newest public release with an attached IPA, including previews,
  skipping source-only releases and reporting no update news when offline.
  PadMint itself and normal game builds keep their existing release selection.
  Regression checks cover preview-only, stable plus preview, missing-IPA and
  offline cases. Installed app versions often omit preview/build suffixes, so
  same-version preview revisions still need manual comparison on the release page.
  The iPad library does not install updates or verify installed game versions.
- **Windows route guardrail (audit + CI + player-check).** `scripts/audit-catalog.py`
  now verifies every declared Windows route's steps, tool downloads in
  `tools.lock.json` (`windows-x86_64` and `windows-arm64`), `ios_module` /
  `published_app` contract, Windows-compatible step commands, and `{repo}/...`
  script presence at the tagged release (and in local `--recipe` pre-tag checks).
  `.github/workflows/catalog-check.yml` also runs `audit-catalog.py --windows-routes`
  on `windows-latest`, and `scripts/player-check.sh` reminds maintainers to verify
  a Windows build for games with a Windows route. Full game compilation on Windows
  still needs a player's own game file, so per-game Windows release builds remain
  a manual verification step.

### 7. Ownership check for `build --repo`

Normal library, `make`, `get` and cached-source routes reject removed games.
`padmint/manifest.py` (`check_repo_ownership`, called by `manifest_for` before
reading a local recipe, planning, downloading or executing) now enforces
ownership offline for `--repo` checkouts across `build`, `plan`, `doctor` and
`tools`:

- Refuses removed game IDs (`melee-pc`, `melee-pc-padmint`) by argument,
  manifest ID or Git remote slug.
- Inspects local Git remotes offline (including Git worktrees and local clone
  chains such as `scripts/player-check.sh`): any non-local remote must belong to
  `chrissotraidis` on GitHub, and for catalogued games it must match the
  catalog's `repo_url`.
- Preserves existing-port local edits and uncatalogued new own-port recipe
  development (both `chrissotraidis/*` remotes and offline local-only checkouts
  with no remotes yet), in both `padmint.json` and legacy `padforge.json`.
- Covered by synthetic tests in `tests/test_catalog_ownership.py` (unknown and
  retired IDs, mismatched/third-party origins, existing-port edits, uncatalogued
  own-port fixtures, worktrees, local clones and offline CLI planning).

### 8. Small items and drafts to reconcile

- **Launch links and the PadMint library app.** Since 0.5.34 ([#242](https://github.com/chrissotraidis/padmint/pull/242)),
  every iPhone/iPad app PadMint builds answers to `padmint-<game>://`. On 7 November a
  SunPad 0.2.3 build with the link was re-signed and installed on an iPad Pro; iOS opened
  SunPad from the link. PadMint 0.6.0 ships the library app that uses it, built from
  [ios/](../ios/README.md), as `PadMint-ios-unsigned.ipa` in each release (experimental;
  the player sideloads it, using one of a free Apple ID's three slots).
  The 0.6.0 app was installed on an iPad Pro and opened; launching a game from it on a
  device is still unchecked.
  Still open: the eight ready-made apps need the link in their own repositories, games
  installed earlier show up only after a rebuild, and iOS 27 lets an app check at most
  25 links, so six games say *Tap Play to check*.
  A ready-made app whose catalog entry has `"answers_link": true` now gets its link in
  the library, after the 25 checked links of PadMint-built games (19 November: all
  eight ready-made apps, whose current iPad builds answer `padmint-<game>://`). They
  say *Tap Play to check* until opened once from PadMint.
- **A SunPad 0.2.3 player's rebuild stopped with "Backend has local changes"**
  (7 November) without saying what changed. PadMint 0.5.31 did not reproduce it
  on an M3 Max: a first build (35 min), an interrupted dependency download and a
  rebuild all passed, with Homebrew Git and with Apple's `/usr/bin/git`.
  Since 0.5.33 ([#239](https://github.com/chrissotraidis/padmint/pull/239)),
  `make` and the app's Build button keep a changed download aside and download
  a fresh copy, naming the changed files, instead of refusing every build.
  `build --repo` still refuses, now with the changed files listed. If the same
  files reappear after a fresh copy, the game's build writes them and needs its
  own fix.
- **A first BlueWake build on a fast Windows x64 PC stopped with "Access is
  denied"** ([#255](https://github.com/chrissotraidis/padmint/issues/255), 9
  November): Windows refuses to rename a folder while antivirus still has a new
  file in it open. [bluewake#596](https://github.com/chrissotraidis/bluewake/pull/596)
  makes BlueWake's builder wait and try again and is included in published
  BlueWake 0.12.0 (release ancestry rechecked on 16 November). Since 0.6.5,
  PadMint does the same for its own renames after unpacking a tool and after downloading a game's source, where a
  failure meant downloading again. Checked on Windows 11 ARM64 with a file held
  open; the x64 PC that reported it hasn't built with either change.
- The iPhone/iPad app changes in 0.6.5 (an older copy keeps Play when a game
  joins the checked links, [#261](https://github.com/chrissotraidis/padmint/pull/261);
  double-tap spins a swaying box, [#262](https://github.com/chrissotraidis/padmint/pull/262))
  were checked in the iOS 27 simulator only: check both on a device.
- The iPhone/iPad library's controller navigation, trackpad scrolling in the 3D
  carousel, readable header, console badge, merged Grid layout, names-off default
  and compact list (the iPad library feedback) were checked in the iOS 27
  simulator only, the controller through Apple's on-screen controller: check them
  on an iPad with an Xbox controller, a trackpad and an external display.
  On the iPad with a physical Xbox controller (14 November), the keyboard kept
  opening and the stick felt slow; the library now takes controller input away
  from UIKit focus (iOS 18+) and redraws only the outlined items. The keyboard still
  opened on every press, so with a controller connected the library now has no
  search field until Search is pressed. Check both again on the iPad with the
  controller.
  After the user's second test (15 November: no keyboard, but navigation felt
  unpredictable), the controller works like a console home screen: the D-pad
  stays on the games, LB/RB switch console, LT/RT page, X searches, Y switches
  layout, the right stick scrolls and one selected game lifts with a glow.
  Simulator only so far: check it on the iPad with the controller.
  Third round (15 November): A plays and View opens a game's page, the right
  stick turns boxes, a touch hides the selection without pulling the page back,
  and the game page is tidier. Simulator only: check it on the iPad.
- HarkinianPad's card art (`art/harkinianpad.png`) is now the blue ocarina from
  [HarkinianPad v0.2.3](https://github.com/chrissotraidis/harkinianpad/releases/tag/v0.2.3)
  ([harkinianpad#41](https://github.com/chrissotraidis/harkinianpad/pull/41)), a
  144×144 PNG made from HarkinianPad's `assets/AppIcon.appiconset/AppIcon.png`.
  Shipped in 0.6.8.
- A finished step's summary (such as *You add it inside the app after
  installing*) now wraps instead of being cut off with "…" (shipped in 0.6.8).
- MaskPad's card art (`art/maskpad.png`) is now the crescent moon with a
  controller from [MaskPad v0.2.3](https://github.com/chrissotraidis/maskpad/releases/tag/v0.2.3)
  ([maskpad#26](https://github.com/chrissotraidis/maskpad/pull/26)), a 144×144
  PNG made from MaskPad's `ios/IconSource.png`. Shipped in 0.6.6.
- [#172](https://github.com/chrissotraidis/padmint/pull/172): iPhone SDK headers
  for game modules. Merged on 11 December and shipped in PadMint 0.6.16.
- [#168](https://github.com/chrissotraidis/padmint/pull/168): plan for KartPad
  Android and BlueWake Windows built locally. Merged on 11 December and shipped
  in PadMint 0.6.16 (`docs/plan-local-android-and-windows-builds.md`).
- [#272](https://github.com/chrissotraidis/padmint/pull/272): iPad library covers
  off the main thread and a faster 3D carousel. Verified on physical iPad Pro,
  merged on 11 December alongside `#294`, and shipped in PadMint 0.6.16 (build 22).
- The six Linux recipe PRs in "Where it stands" (`bearbirdpad#29`, `goldenpad#54`,
  `bananapad#24`, `squirrelpad#11`, `dinopad#22`, `meleepad#60`) merged to their
  respective `main` branches on 10 December 2026. `SquirrelPad 0.2.3` shipped
  Linux ARM64/x86-64 on 11 December (`padmint#323`); `bananapad`, `bearbirdpad`,
  and `dinopad` are clean to release next, while `goldenpad` and `meleepad` wait
  on TV retests (device check and native Linux PC run still open). `AgePad 0.1.4`
  shipped `agepad#13` and `catalog/agepad.json` now sets
  `"player_game_file": "installed"` (`padmint#323`).

### 9. Later: games for desktops and Android

PadMint makes iPhone/iPad apps, Mac apps and KartPad's Android game data. It
doesn't make Windows or Linux desktop games. BlueWake publishes its own desktop
downloads, and CTRPad for PC is only an idea. Building BlueWake for Windows,
Linux and Android, or KartPad's Android app, through PadMint needs Chris's
decision on distribution first.

## Decisions only Chris can make

1. **Cloud output visibility.** DarkPad requires a private copy of PadMint,
   while the other personal builds use public forks. Nothing technical forces
   the difference; it's one catalog setting (`github_build_private`). Choose one
   rule for every personal build
   ([comparison](BUILD_ROUTE_COPY.md#darkpad-is-not-technically-a-different-kind-of-personal-build)).
2. **Publishing PadMint's Windows builds of IDO, binutils, Rabbitizer and
   asm-processor.** This unblocks SnapPad and AnnePad.
3. **Any future automatic preview installation.** Download-only previews are
   discoverable; installation stays a deliberate player action.
4. **Whether PadMint should build desktop games or Android apps** in addition to
   iPhone/iPad.
5. **Any new game in the catalog.**

## Keeping this page true

Before editing this page, run
`PADMINT_HOME=$(mktemp -d) python3 scripts/audit-catalog.py` and recheck the
linked PRs and releases. Update the date, the counts and the item that changed.
Raise a platform from experimental only with a recorded run on that platform.
