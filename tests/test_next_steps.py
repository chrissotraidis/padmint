"""After a build, the player sees what to do with the file, in steps."""
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from padmint import cli
from padmint import manifest
from padmint.manifest import catalog

ENTRY = {"id": "game", "repo_url": "https://github.com/example/game", "player_targets": ["android"],
         "player_next": {"android": {"steps": ["Copy {file} to the phone.", "Open Game and pick {file}."],
                                     "note": "Updates keep it working."}}}


class NextStepsTests(unittest.TestCase):
    def test_phone_steps_use_the_existing_files_and_actual_output_folder(self):
        entry = catalog()["kartpad"]
        result = Path("/sdcard/Download/My builds/KartPad-v0.7.3-android-personal.so")
        stream = io.StringIO()
        with mock.patch.object(cli, "on_android", return_value=True):
            cli.next_steps(entry, "android", result, stream)
        text = stream.getvalue()
        self.assertIn("already on this phone", text)
        self.assertIn(str(result.parent), text)
        self.assertIn(result.name, text)
        self.assertIn("Import Game on the Mario Kart Wii card", text)
        self.assertIn("Game Data & Saves", text)
        self.assertIn("Import from Extracted Game Data Folder", text)
        self.assertIn("KartPad game data", text)
        self.assertNotIn("Copy ", text)
        self.assertNotIn("USB cable", text)

    def test_desktop_kartpad_steps_still_explain_the_transfer(self):
        stream = io.StringIO()
        with mock.patch.object(cli, "on_android", return_value=False):
            cli.next_steps(catalog()["kartpad"], "android", Path("/out/pack.so"), stream)
        text = stream.getvalue()
        folder = Path("/out/pack.so").parent  # "\out" on Windows
        self.assertIn("It already has the game code, so you don't need pack.so", text)
        self.assertIn(f"Copy the KartPad game data folder from {folder} to the phone or tablet", text)
        self.assertIn("Import from Extracted Game Data Folder", text)
        self.assertIn("USB cable", text)
        self.assertNotIn("already on this phone", text)

    def test_iphone_steps_say_game_data_is_kept_on_update(self):
        stream = io.StringIO()
        with mock.patch.object(cli, "on_android", return_value=False):
            cli.next_steps(catalog()["kartpad"], "ios", Path("/out/KartPad.ipa"), stream)
        text = stream.getvalue()
        self.assertIn("your KartPad game data stays", text)
        self.assertIn("First time only", text)

    def test_bellpad_iphone_steps_keep_installation_and_explain_the_local_import(self):
        steps, note, guide = cli.next_step_text(catalog()["bellpad"], "ios", Path("/out/BellPad.ipa"), "en")
        text = "\n".join(steps)
        self.assertIn("Drag BellPad.ipa into Sideloadly", text)
        self.assertIn("0.2.3 or newer", text)
        self.assertIn("exactly one supported .iso or .gcm", text)
        self.assertIn("BellPad → Import", text)
        self.assertIn("Import from BellPad folder", text)
        self.assertIn("retained game data and saves privately", text)
        self.assertIn("same signing setup", text)
        self.assertEqual(guide, "https://github.com/chrissotraidis/bellpad#get-bellpad")
        self.assertIsNotNone(note)

    def test_bellpad_import_guidance_keeps_localized_installation_steps(self):
        for lang, expected in (("es", "Archivos → En mi iPhone/iPad"), ("pt", "Arquivos → No Meu iPhone/iPad")):
            with self.subTest(lang=lang):
                steps, _, _ = cli.next_step_text(catalog()["bellpad"], "ios", Path("/out/BellPad.ipa"), lang)
                text = "\n".join(steps)
                self.assertIn("BellPad.ipa", text)
                self.assertIn(expected, text)
                self.assertIn("Import from BellPad folder", text)

    def test_squirrelpad_steps_keep_signing_and_explain_postbuild_rom_import(self):
        entry = catalog()["squirrelpad"]
        self.assertEqual(entry["player_game_file"], "build")
        for lang, expected in (("en", "same supported US big-endian Conker ROM"),
                               ("es", "misma ROM compatible de Conker"),
                               ("pt", "mesma ROM compatível de Conker")):
            with self.subTest(lang=lang):
                steps, note, guide = cli.next_step_text(entry, "ios", Path("/out/SquirrelPad.ipa"), lang)
                text = "\n".join(steps)
                self.assertIn("SquirrelPad.ipa", text)
                self.assertIn("Sideloadly", text)
                self.assertIn(expected, text)
                self.assertIn("Choose ROM", text)
                self.assertIn("Importing", text)
                self.assertIn("0.1.3", text)
                self.assertIn("Play Conker", text)
                self.assertIsNotNone(note)
                self.assertEqual(guide, "https://github.com/chrissotraidis/squirrelpad#get-squirrelpad")

    def test_spanish_player_gets_spanish_steps(self):
        stream = io.StringIO()
        with mock.patch.object(cli, "on_android", return_value=False), \
                mock.patch.dict("os.environ", {"PADMINT_LANG": "es"}), \
                mock.patch("padmint.say.stream_supports", return_value=True):
            cli.next_steps(catalog()["kartpad"], "android", Path("/out/pack.so"), stream)
        text = stream.getvalue()
        self.assertIn("Paso 3 de 3", text)
        self.assertIn("Copia la carpeta KartPad game data", text)

    def test_phone_without_special_steps_keeps_the_existing_instructions(self):
        stream = io.StringIO()
        with mock.patch.object(cli, "on_android", return_value=True):
            cli.next_steps(ENTRY, "android", Path("/out/pack.so"), stream)
        self.assertIn("  1. Copy pack.so to the phone.", stream.getvalue())

    def test_catalog_rejects_malformed_phone_steps(self):
        entry = copy.deepcopy(ENTRY)
        entry["free_space_gb"] = 1
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(manifest, "CATALOG", Path(folder)):
            for instructions in ("not a list", [1], None):
                entry["player_next"]["android"]["phone_steps"] = instructions
                (Path(folder) / "game.json").write_text(json.dumps(entry))
                with self.subTest(instructions=instructions), self.assertRaisesRegex(ValueError, "phone_steps"):
                    catalog()

    def test_steps_name_the_finished_file_and_end_with_the_guide(self):
        stream = io.StringIO()
        cli.next_steps(ENTRY, "android", Path("/out/Game-v1-android-personal.so"), stream)
        text = stream.getvalue()
        self.assertIn("  1. Copy Game-v1-android-personal.so to the phone.", text)
        self.assertIn("  2. Open Game and pick Game-v1-android-personal.so.", text)
        self.assertIn("Updates keep it working.", text)
        self.assertIn("Full guide: https://github.com/example/game#get-game", text)

    def test_without_steps_or_a_file_the_guide_link_is_shown(self):
        stream = io.StringIO()
        cli.next_steps(ENTRY, "android", None, stream)
        self.assertEqual(stream.getvalue(), "Next: https://github.com/example/game#get-game\n")

    def test_an_iphone_copy_without_its_own_steps_gets_the_common_ones(self):
        stream = io.StringIO()
        cli.next_steps(ENTRY, "ios", Path("/out/x.ipa"), stream)
        text = stream.getvalue()
        self.assertIn("Drag x.ipa into Sideloadly", text)
        self.assertIn("VPN & Device Management", text)
        self.assertIn("your saves stay", text)
        self.assertIn("https://github.com/example/game#get-game", text)

    def test_start_shows_steps_and_the_file_after_a_build(self):
        stream = io.StringIO()
        result = Path("/out/Game-v1-android-personal.so")

        def make(*_args, results=None, **_kwargs):
            results.append(result)
            return 0

        disc = Path(__file__)
        replies = iter([str(disc), ""])
        with mock.patch.object(cli, "catalog", return_value={"game": ENTRY}), \
                mock.patch.object(cli, "host_id", return_value="linux-x86_64"), \
                mock.patch.object(cli, "make", side_effect=make), \
                mock.patch.object(cli, "reveal") as reveal:
            self.assertEqual(cli.start(lambda _prompt: next(replies), stream), 0)
        reveal.assert_called_once_with(result)
        self.assertIn("What to do next:", stream.getvalue())

    def test_only_kartpad_promises_its_pack_survives_updates(self):
        entries = catalog()
        with_note = sorted(game for game, entry in entries.items()
                           if any(steps.get("note") for steps in (entry.get("player_next") or {}).values()))
        self.assertEqual(with_note, ["kartpad"])
        self.assertIn("{file}", " ".join(entries["kartpad"]["player_next"]["android"]["steps"]))


if __name__ == "__main__":
    unittest.main()
