<p align="center">
  <img src="docs/images/padmint-logo.svg" width="96" height="96" alt="PadMint logo: a game controller with a mint leaf">
</p>

<h1 align="center">PadMint</h1>

<p align="center">
  <strong>Build the Pad game ports from your own game files, then play them from one library on your iPhone or iPad.</strong>
</p>

<p align="center">
  <a href="https://github.com/chrissotraidis/padmint/releases/latest"><img alt="Latest PadMint" src="https://img.shields.io/github/v/release/chrissotraidis/padmint?label=PadMint&color=34C759"></a>
  <img alt="Builder: Windows, Mac and Linux" src="https://img.shields.io/badge/builder-Windows%20%7C%20Mac%20%7C%20Linux-0A84FF">
  <img alt="Library: iPhone and iPad" src="https://img.shields.io/badge/library-iPhone%20%7C%20iPad-5E5CE6">
  <img alt="Game files not included" src="https://img.shields.io/badge/game%20files-not%20included-FF453A">
  <a href="https://discord.gg/xwHfUD2bxW"><img alt="Discord" src="https://img.shields.io/badge/Discord-ask%20for%20help-5865F2?logo=discord&amp;logoColor=white"></a>
</p>

PadMint is two free apps that work together:

- **The builder** runs on your Windows PC, Mac or Linux computer. You pick one of
  the Pad game ports (KartPad, BlueWake, HaloPad and three dozen more), give it
  your own disc image or ROM when the game needs one, and PadMint downloads the
  port's source and free tools, builds your copy for iPhone, iPad, Mac or Android
  and tells you how to install it.
- **The library** runs on your iPhone or iPad. It gathers every game you've
  installed into one home screen of box art, as a grid, a carousel of 3D boxes or
  a list, and opens each one with a Play button or a game controller.

<p align="center">
  <img src="docs/images/padmint-library.jpg" width="520" alt="The PadMint builder on a Mac: the sidebar with My games, Updates, All games, devices and Storage, and the game library with search, a systems menu and groups">
  &nbsp;
  <img src="docs/images/padmint-ios-library.jpg" width="219" alt="The PadMint library on an iPad: a Continue Playing banner with a Play button, a Your games row and the All games grid, with a green check mark on each installed game">
</p>
<p align="center"><sub>Left: the builder on a Mac. Right: the library on an iPad.</sub></p>

PadMint contains no games, and your game file never leaves your computer.

## Quick start

**1. Download PadMint** for the computer you're using.

| Your computer | Download | Open it |
|---|---|---|
| **Mac** | **[⬇ PadMint for Mac](https://github.com/chrissotraidis/padmint/releases/latest/download/PadMint-macos.zip)** | Double-click the ZIP, then **PadMint.command** in the new folder. |
| **Windows** 10 or 11 | **[⬇ PadMint for Windows](https://github.com/chrissotraidis/padmint/releases/latest/download/PadMint-windows.zip)** | Right-click the ZIP, **Extract All**, then double-click **PadMint** in the new folder. Python is included. |
| **Linux** | **[⬇ PadMint for Linux](https://github.com/chrissotraidis/padmint/releases/latest/download/PadMint-linux.zip)** | Unzip it and run `sh padmint.sh`. Needs Python 3.9+ and Git. |

The first time, your computer warns that PadMint isn't from an identified
developer, because it has no paid certificate. On a Mac choose **Done**, then
**System Settings → Privacy & Security → Open Anyway** (and click **Install** if
macOS offers command line developer tools). On Windows choose **More info → Run
anyway**. Use the links above, not GitHub's green **Code** button, which
downloads the source code.

**2. Keep the small window open.** That is PadMint running. Your browser opens
the PadMint page, served by your own computer. If it doesn't open, use the
`http://127.0.0.1…` address shown in the window.

**3. Choose a game and follow its page.** The page names the exact game version
you need, lists anything to install first with a **Check again** button, and
shows every download and its size before anything starts. Then press **Make my
copy**. A first build takes from a few minutes to a few hours.

**Disk space.** Building several games can use tens of gigabytes. Open
**Storage** in the sidebar to see what PadMint keeps and remove old downloads
and caches. Your installed games, original game files and saves stay in place.

**4. Install it** on your iPhone or iPad with Sideloadly
([steps below](#install-on-iphone-or-ipad)). The page also explains Mac and
Android installs.

**5. Add the PadMint library** to the same iPhone or iPad
([steps below](#padmint-on-your-iphone-or-ipad)). It lines up every game you've
installed in one place, each with a Play button.

**Updating PadMint:** on a Mac or Linux, click the version button at the bottom
of the sidebar when it offers an update. On Windows, download the ZIP again,
extract it and open PadMint from the **new folder**. The game list ships inside
that folder, so refreshing the browser or opening the old folder keeps the old
list. Your game files, builds and saves stay where they are.

**Game updates:** publishing a release does not replace an app already on your
phone or tablet. Build or download the new copy, then install it over the existing
app with the same signing identity; do not delete the app and its saves first.
For **Download the app** games, the computer app looks for the newest public
release with an IPA, including previews. Read the release notes and verify its
checksum before installing. Normal game builds keep their existing latest-release
recipe selection; PadMint itself follows stable releases.

## How the builder works

No PadMint download contains a game. Each Pad port is open source code without
the game in it, and PadMint combines that code with your own copy of the game on
your computer:

1. **You bring the game.** When a game needs your disc image or ROM, PadMint
   checks its fingerprint (SHA-256) against the exact versions the port
   supports. It reads the file where it is and never uploads it.
2. **PadMint fetches the port.** It downloads the game's source code from its
   own repository, along with the free tools needed to build it.
3. **The port's recipe builds your copy.** Every port keeps a small
   `padmint.json` recipe that lists its build steps. PadMint runs them, shows
   the progress and keeps a log. For many ports, this is where the game's own
   code is translated from your disc, so that part only ever exists on your
   computer.
4. **PadMint checks the result.** It confirms that the app is complete and
   built for a real iPhone or iPad, and runs the same check PadMint uses on its
   own releases. Then it saves the `.ipa` in your Downloads folder.
5. **You install it with your own Apple ID**, using Sideloadly. The copy is
   yours, so keep it to yourself.

Games built on GitHub's Mac, and the ready-made apps, work the other way round:
the app holds only the port's code, and you add your game files inside it after
installing.

## What your computer can build

Every game is built one of three ways, and each game's page shows only the ways
that work on the computer you're using:

- **Build on this computer:** PadMint builds the app on your computer.
- **Build on GitHub's Mac:** you start a free build on GitHub from your browser,
  and GitHub compiles the app on a temporary Mac. You add your game file inside
  the app afterwards, so nothing of yours is uploaded.
- **Download the app:** eight ready-made apps for PC classics. You add your own
  game files inside the app.

| Your computer | Builds here | Builds on GitHub's Mac |
|---|---|---|
| **Mac with Apple Silicon** (M1 or newer) | All 36 games for iPhone/iPad, 12 of them also as Mac apps, plus Lemonade Remixed for Mac and one N64 build | 21 games, under **Other ways to build** |
| **Windows PC** | 8 games, experimental | 21 games |
| **Linux** | KartPad and SquirrelPad, experimental | 21 games |
| **Intel Mac** | KartPad, experimental | 21 games |
| **Android phone**, no computer | KartPad's game data, [experimental](docs/GUIDE.md#android-phone-only-experimental) | — |
| **Chromebook** (untested) | With Linux turned on, the same as Linux | 21 games |

The ready-made apps install from any Windows PC or Mac. Installing on an iPhone
or iPad needs Sideloadly on a Windows PC or Mac, so Linux and Chromebook players
copy the app to one of those first.

PadMint doesn't make Windows or Linux desktop games. For those, see
[BlueWake's downloads](https://github.com/chrissotraidis/bluewake/releases/latest).
[KartPad for Android](https://github.com/chrissotraidis/kartpad/releases/latest)
is also a ready-to-play download; PadMint makes its game data from your disc.

<details>
<summary><strong>Every game and where it builds</strong></summary>

✓ means PadMint builds it there. *Exp.* means experimental: it builds, but a
copy built there hasn't yet been installed and played on a device. The GitHub
column works from any computer with a browser.

| Port | Game | Apple Silicon Mac | Windows PC | GitHub's Mac |
|---|---|---|---|---|
| AgePad | Age of Empires II: DE (Steam) | ✓ | — | — |
| AnnePad | Pokémon Stadium (N64) | ✓ + Mac app | — | — |
| BallPad | Super Mario Strikers (GameCube) | ✓ | — | ✓ |
| BananaPad | Donkey Kong 64 (N64) | ✓ | Exp. | — |
| BarrelPad | Diddy Kong Racing (N64) | ✓ | — | ✓ |
| BearBirdPad | Banjo-Kazooie (N64) | ✓ | Exp. | — |
| BellPad | Animal Crossing (GameCube) | ✓ + Mac app | — | ✓ |
| BlueWake | The Legend of Zelda: The Wind Waker (GameCube) | ✓ | Exp. | — |
| BrawlerPad | Super Smash Bros. (N64) | ✓ + Mac app | — | ✓ |
| CTRPad | Crash Team Racing (PlayStation) | ✓ + Mac app | — | ✓ |
| DarkPad | Perfect Dark (N64) | ✓ | — | Exp. ¹ |
| DinoPad | Dinosaur Planet (N64 prototype) | ✓ | Exp. | — |
| ETPad | Wolfenstein: Enemy Territory (ET: Legacy) | ✓ | — | ✓ |
| F0X | F-Zero X (N64) | ✓ + Mac app | — | ✓ |
| GalaxyPad | Super Mario Galaxy (Wii) | ✓ | — | ✓ |
| GoldenPad | GoldenEye 007 (N64) | ✓ | Exp. | — |
| HaloPad | Halo: Combat Evolved (Xbox) or Custom Edition (PC) | ✓ + Mac app | — | Xbox edition ² |
| HarkinianPad | The Legend of Zelda: Ocarina of Time (N64) | ✓ | — | ✓ |
| KartPad | Mario Kart Wii (Wii) | ✓ + Mac app | Exp., also Android data ³ | — |
| MaskPad | The Legend of Zelda: Majora's Mask (N64) | ✓ | — | ✓ |
| MeleePad | Super Smash Bros. Melee (GameCube) | ✓ + Mac app | Exp. | — |
| [Montezuma’s Return!](https://github.com/chrissotraidis/montezumasreturn) | Montezuma’s Return! (U.S. Windows V1.29W ISO) | Exp. iPhone/iPad + Mac app + N64 (emulator-tested only) | — | — |
| NightPad | 007: Nightfire (Xbox) | ✓ | — | — |
| OpenRCT2 Touch | RollerCoaster Tycoon 2 (PC) | ✓ | — | ✓ |
| OpenTTDPad | OpenTTD (Transport Tycoon Deluxe) | ✓ | — | ✓ |
| Ottsel | Jak and Daxter: The Precursor Legacy (PS2) | ✓ + Mac app | — | — |
| PaperPad | Paper Mario (N64) | ✓ | — | ✓ |
| RingPad | Sonic Adventure (Dreamcast) | ✓ | — | — |
| SnapPad | Pokémon Snap (N64) | ✓ + Mac app | — | — |
| SpaghettiPad | Mario Kart 64 (N64) | ✓ | — | ✓ |
| SquirrelPad | Conker's Bad Fur Day (N64) | ✓ | Exp. ³ | — |
| StarshipPad | Star Fox 64 (N64) | ✓ | — | ✓ |
| SunPad | Super Mario Sunshine (GameCube) | ✓ | — | ✓ |
| TheftPad | Grand Theft Auto 2 (PC) | ✓ | — | ✓ |
| TribesPad | Tribes 2 (PC), Starsiege: Tribes and Tribes: Vengeance | ✓ + Mac app | — | ✓ |
| UTP | Unreal Tournament (PC) | ✓ | — | ✓ |

1. DarkPad builds from a private copy of PadMint: [steps](docs/GUIDE.md#darkpad-private-github-build).
2. With HaloPad's own workflow: [steps](docs/GUIDE.md#halopad-xbox-edition-on-github).
3. KartPad also builds for iPhone/iPad on Linux and Intel Macs (experimental),
   and its Android game data builds on any of them. SquirrelPad also builds for
   iPhone/iPad on Linux (experimental).

**Mac only:** Lemonade Remixed (Lemonade Tycoon Deluxe, the 2002 Windows game)
builds as a Mac app on an Apple Silicon Mac. You choose your own Setup.exe in
the app.

**Ready-made apps** (download, no build): CaesarPad (Caesar III), DaggerPad
(Daggerfall), DevilTouch (Diablo), Emerald Tablet (Pharaoh + Cleopatra), KidPad
(Kid Pix), PeonPad (Warcraft II), RAtouch (Red Alert) and VaultPad (Fallout 2).
Seven run on iPad; Emerald Tablet also runs on iPhone.

**Paused:** EctoPad (Metroid Prime).

[Build compatibility](docs/COMPATIBILITY.md) has each game's exact versions and
known problems.

</details>

<a id="no-mac-build-on-githubs-mac"></a>
<a id="github-cloud-build-no-mac-needed"></a>
## Build on GitHub's Mac (no Mac needed)

Twenty-one games build on GitHub's Mac (20 in PadMint's shared workflow plus
HaloPad's Xbox edition workflow). You start the build on GitHub in your
browser from any computer, and a free GitHub account is enough. These games take
your game file inside the app after you install it, so you never upload it.

1. Sign in to [GitHub](https://github.com), open
   [PadMint's page](https://github.com/chrissotraidis/padmint) and press **Fork**,
   then **Create fork**.
2. In your fork, open **Actions**. If GitHub asks, press **I understand my
   workflows, go ahead and enable them**.
3. Choose **Build a game for iPhone and iPad**, press **Run workflow**, pick the
   game and press the green **Run workflow**. Small games take minutes, large
   ones an hour or more.
4. When it shows a green check, open the run, scroll to **Artifacts** on its
   **Summary** page and download the game's ZIP. Unzip it to get the `.ipa`.
   GitHub keeps it for one day.
5. [Install the `.ipa`](#install-on-iphone-or-ipad), open the game and add your
   own game file as it asks.

To update later, press **Sync fork**, run the workflow again and install the new
`.ipa` over the old app with the same Apple ID, so your saves stay. The app
contains game code built for you, so keep it to yourself.

<a id="darkpad-private-github-build"></a>

Two games work differently: **HaloPad's Xbox edition** uses
[its own workflow](docs/GUIDE.md#halopad-xbox-edition-on-github), and
**DarkPad** needs [a private copy of PadMint](docs/GUIDE.md#darkpad-private-github-build).

## Install on iPhone or iPad

PadMint saves `<Game>-v…-ios-personal.ipa` in your Downloads folder. Install it
with [Sideloadly](https://sideloadly.io) (free, Windows or Mac) and your own
Apple ID:

1. Connect your iPhone or iPad with a cable, unlock it and tap **Trust**.
2. Drag the `.ipa` into Sideloadly, type your Apple ID email and click
   **Start**. Sideloadly asks for your password to sign the app with Apple.
3. On the device, open **Settings → General → VPN & Device Management**, tap
   your Apple ID and tap **Trust**.
4. If it asks for Developer Mode: **Settings → Privacy & Security → Developer
   Mode → On**, then restart.

With a free Apple ID the app runs for 7 days; install the same file again to
keep playing. Installing a newer build with the same Apple ID keeps your saves.
AltStore and SideStore work too. The [player guide](docs/GUIDE.md#installing-what-you-made)
covers Mac apps, KartPad on Android, HaloPad's signing and installing from Linux.

Everything PadMint makes comes from your copy of the game. Please don't share
it, and don't ask others for theirs.

<a id="padmint-on-your-iphone-or-ipad"></a>
## The PadMint library on iPhone and iPad

The library is PadMint's home screen for your games: every game you've built
and installed shows up with a green check mark and a Play button. It doesn't
build or download games. You make each game on your computer as above, and the
library finds it.

1. Download `PadMint-ios-unsigned.ipa` from the
   [latest release](https://github.com/chrissotraidis/padmint/releases/latest).
2. Install it with Sideloadly and your Apple ID,
   [the same way as a game](#install-on-iphone-or-ipad). It needs iOS or iPadOS
   17 or later.
3. Open it. It asks once whether to download official box art and titles. If
   you agree, each game gets its real cover and name, and most 3D boxes their
   real back and spine. Otherwise it keeps PadMint's own art and names, as in
   the picture.
4. Games you built with PadMint 0.5.34 or newer show up as installed. Rebuild
   an older game once and it joins them.

In the app:

- **Three layouts**, switched from the toolbar: a grid that opens on the game you
  played last and your installed games, a carousel of 3D boxes shaped like each
  console's case that you swipe through, and a compact list.
- **Search, sorting and console filters**, and a switch to show only installed
  games.
- **A page for each game** with Play, your play history and a link to its port.
  A game you haven't installed says how to build it with PadMint instead.
- **Controller support.** With a controller connected, the library works like a
  console's home screen: the D-pad moves between games, A plays, B goes back
  and the shoulder buttons switch consoles.
- **Your own covers.** Long-press any game to use a picture from Photos.
- TribesPad appears as the three games it holds.

Good to know:

- With a free Apple ID the app uses one of your three sideloaded app slots, and
  like a game it runs for 7 days before you install it again.
- iOS lets the app check 25 games. The others say **Tap Play to check** and
  count as installed once they have opened from the app.
- The eight ready-made apps are listed, but the app can't tell whether they're
  installed.
- The app is experimental. [PadMint for iPhone and iPad](ios/README.md) has the
  details and its source.

## Help

The [player guide](docs/GUIDE.md) explains the PadMint window, every install
route, where PadMint keeps its files, how to remove it and the common questions.

Still stuck? Ask in the [Discord](https://discord.gg/xwHfUD2bxW) or open a
[PadMint issue](https://github.com/chrissotraidis/padmint/issues) for setup,
download or build problems. Include the game, your computer, the device you're
building for and the log from **Technical log → Copy log for a bug report**.
Leave out game files, keys and builds. If the game builds but has problems while
you play, report it on that game's own issue page.

## For developers

PadMint needs Python 3.9 or newer and no packages:

```sh
python3 -m padmint                      # the PadMint page in your browser
python3 -m padmint list                 # games and platforms
python3 -m padmint make kartpad android --disc 'your disc.wbfs'
python3 -m padmint audit path/to/file   # the release gate
python3 -m unittest discover -s tests   # tests
```

Each game keeps its own build logic behind a small `padmint.json` recipe;
PadMint validates it, runs it, records the result and checks the output.
[Developing PadMint](docs/DEVELOPING.md) has every command and how builds work,
[Adding a game](docs/ADDING_A_GAME.md) shows a complete recipe, and
[the docs index](docs/README.md) lists the rest, including
[what PadMint still needs](docs/REMAINING.md).

## Legal

PadMint is an unofficial, fan-made tool. It is not affiliated with, endorsed by
or sponsored by Nintendo or any other game publisher. Game titles named here are
trademarks of their owners. This repository contains no game data, ROMs, disc
images or extracted assets. You need your own legally obtained copy of each
game, and PadMint builds it on your own machine.

## License

PadMint is released under the [MIT License](https://github.com/chrissotraidis/padmint/blob/main/LICENSE).
