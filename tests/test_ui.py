"""The PadMint window: token and host checks, what the page offers, and how a build reads."""
import json
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock
from http.server import ThreadingHTTPServer

from padmint import cli
from padmint.say import phrase
from padmint.ui import Builds, make_handler

GAMES = [("kartpad", "KartPad", ["android"])]


class FinishedProcess:
    def __init__(self, code):
        self.code = code

    def poll(self):
        return self.code


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.builds = Builds()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler("secret-token", self.builds))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        patcher = mock.patch.object(cli, "player_games", return_value=GAMES)
        patcher.start()
        self.addCleanup(patcher.stop)
        # The plan reads the latest release recipe over the network; tests use the catalog's copy.
        offline = mock.patch("padmint.ui.release_recipe", return_value=None)
        offline.start()
        self.addCleanup(offline.stop)

    def request(self, path, body=None, headers=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers=headers or {},
                                         method="GET" if body is None else "POST")
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, response.read()

    @mock.patch("padmint.storage.STATE", {"state": "idle"})
    @mock.patch("padmint.ui.latest_tags", return_value={"kartpad": "v0.8.17"})
    def test_storage_rescans_after_cleanup_and_keeps_the_current_build(self, _tags):
        headers = {"X-PadMint-Token": "secret-token"}

        def scan():
            for _ in range(100):
                report = json.loads(self.request("/api/storage", headers=headers)[1])
                if report["state"] == "ready":
                    return report
                self.assertEqual(report["state"], "measuring")
                time.sleep(0.05)
            self.fail("Storage scan did not finish")

        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"PADMINT_HOME": home}):
            files = {}
            for name in ("games/kartpad-v0.8.17", "cache/kartpad", "apps/sunpad"):
                path = Path(home) / name / "data"
                path.parent.mkdir(parents=True)
                path.write_bytes(b"x" * 5000)
                info = path.stat()
                files[name] = getattr(info, "st_blocks", 0) * 512 or info.st_size
            report = scan()
            self.assertEqual(report["total"], sum(files.values()))
            own = {i["id"]: i["size"] for i in report["items"] if i["game"] == "kartpad"}
            self.assertEqual(own, {key: files[key] for key in ("games/kartpad-v0.8.17", "cache/kartpad")})
            _, body = self.request("/api/remove", {"ids": ["cache/kartpad"]}, headers)
            self.assertEqual(json.loads(body)["freed"], files.pop("cache/kartpad"))
            self.assertEqual({i["id"]: i["size"] for i in scan()["items"]}, files)

    def test_the_plan_lists_downloads_for_an_offered_game_only(self):
        headers = {"X-PadMint-Token": "secret-token"}
        status, body = self.request("/api/plan?game=kartpad&platform=android", headers=headers)
        plan = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(plan["repo"], "https://github.com/chrissotraidis/kartpad")
        self.assertIn("android-ndk", [tool["name"] for tool in plan["tools"]])
        self.assertTrue(all(tool["source"] for tool in plan["tools"]))
        self.assertIn("game data folder", plan["output"])
        with self.assertRaises(urllib.error.HTTPError) as context:
            self.request("/api/plan?game=kartpad&platform=ios", headers=headers)
        self.assertEqual(context.exception.code, 400)

    def test_games_show_their_own_art_and_finished_copies_are_remembered(self):
        headers = {"X-PadMint-Token": "secret-token"}
        status, body = self.request("/art/kartpad.png?token=secret-token")
        self.assertEqual((status, body[:8]), (200, b"\x89PNG\r\n\x1a\n"))
        for path in ("/art/kartpad.png", "/art/..%2Fcatalog%2Fkartpad.json?token=secret-token"):
            with self.subTest(path=path), self.assertRaises(urllib.error.HTTPError):
                self.request(path)
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(cli.tools, "tools_root", return_value=Path(folder) / "tools"):
            def record(source, run, status, target="ios", when=1_800_000_000):
                path = Path(folder) / "games" / source / "build/padmint/key/runs" / run / "record.json"
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps({"game": "kartpad", "target": target, "status": status}))
                os.utime(path, (when, when))  # finished at distinct times, as real builds are
            record("kartpad-v0.7.9", "a", "completed", when=1_800_000_000)
            record("kartpad-v0.8.3", "b", "completed", when=1_800_000_600)
            record("kartpad-v0.8.4", "c", "failed")
            record("kartpad-v0.8.5.partial", "d", "completed")
            record("kartpad-v0.8.3", "e", "completed", target="android")
            _status, body = self.request("/api/player", headers=headers)
        found = {(item["platform"], item["version"]) for item in json.loads(body)["library"]}
        self.assertIn(("ios", "v0.8.3"), found)  # the newer of two finished iPhone copies
        self.assertEqual(found, {("ios", "v0.8.3"), ("android", "v0.8.3")})

    def test_token_and_local_host_are_required(self):
        for headers in ({}, {"X-PadMint-Token": "secret-token", "Host": "attacker.example"}):
            with self.assertRaises(urllib.error.HTTPError) as context:
                self.request("/api/player", headers=headers)
            self.assertEqual(context.exception.code, 403)
        status, body = self.request("/api/player?lang=es", headers={"X-PadMint-Token": "secret-token"})
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual([game["id"] for game in data["games"]], ["kartpad"])
        self.assertEqual(data["games"][0]["platforms"][0]["label"], "Teléfono o tableta Android")
        self.assertEqual(data["text"]["make"], "Crear mi copia")
        devil = next(app for app in data["downloads"] if app["id"] == "deviltouch")
        self.assertTrue(devil["intro"].startswith("No hace falta crear DevilTouch"))
        self.assertTrue(devil["steps"][0].startswith("Descarga la IPA de DevilTouch desde https://"))
        self.assertIn("DIABDAT.MPQ", devil["steps"][-1])
        self.assertTrue(devil["steps"][-1].startswith("Abre DevilTouch"))

    def test_page_carries_its_data_safely(self):
        _status, body = self.request("/?token=secret-token&lang=pt")
        page = body.decode()
        self.assertIn('"lang": "pt"', page)
        self.assertNotIn("__DATA__", page)
        self.assertNotIn("</script>", page.split("const T=")[1].split("\n")[0])

    def test_only_offered_games_and_devices_can_be_made(self):
        with mock.patch.object(Builds, "start") as start:
            with self.assertRaises(urllib.error.HTTPError) as context:
                self.request("/api/make", {"game": "kartpad", "platform": "ios"},
                             {"X-PadMint-Token": "secret-token"})
        self.assertEqual(context.exception.code, 400)
        start.assert_not_called()

    def test_build_output_becomes_steps_and_next_steps_in_the_players_language(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            built = folder / "KartPad-v0.7.4-android-personal.so"
            built.write_bytes(b"x")
            (folder / "result.json").write_text(json.dumps({"file": str(built)}))
            self.builds.log = folder / "output.log"
            self.builds.log.write_text(phrase("step_tools", "es") + "\n" + phrase("step_build", "es", jobs=4)
                                       + "\n[12s] backend_event: translate stage_started\n"
                                       + "[27s] build_progress: running; see backend.log\n", "utf-8")
            self.builds.job = {"game": "kartpad", "platform": "android", "lang": "es", "folder": folder,
                               "started": time.time(), "result": None}
            self.builds.process = FinishedProcess(None)
            running = self.builds.status()
            self.assertEqual((running["state"], running["step"]), ("running", "build"))
            self.assertIn("translate stage_started", running["now"])
            self.builds.process = FinishedProcess(0)
            done = self.builds.status()
        self.assertEqual(done["state"], "done")
        self.assertEqual(done["result"]["file"], str(built))
        self.assertTrue(any(built.name in step for step in done["result"]["steps"]))
        self.assertIn("no lo compartas", done["result"]["private"])

    def test_cancel_and_failure_are_told_apart(self):
        self.builds.job = {"game": "kartpad", "platform": "android", "lang": "en",
                           "folder": Path(tempfile.gettempdir()), "started": time.time(), "result": None}
        self.builds.log = Path(tempfile.gettempdir()) / "padmint-window-test-missing.log"
        for code, state in ((130, "cancelled"), (1, "failed")):
            self.builds.process = FinishedProcess(code)
            self.assertEqual(self.builds.status()["state"], state)

    def test_the_app_or_a_zip_is_refused_before_any_build(self):
        # kartpad#386: a player gave PadMint the KartPad app instead of the disc image.
        from padmint import ui
        with tempfile.TemporaryDirectory() as folder:
            app = Path(folder) / "KartPad-v0.7.4-android.apk"
            app.write_bytes(b"PK\x03\x04")
            with mock.patch.object(cli, "game_from_file") as read:
                problem = ui.check_file("kartpad", str(app), "es")
            read.assert_not_called()
        self.assertIn("KartPad-v0.7.4-android.apk no es un archivo del juego", problem)
        self.assertIn("ISO", problem)
        self.assertIn("WBFS", problem)


class OpenWindowTests(unittest.TestCase):
    def test_double_clicked_padmint_opens_the_window_but_scripts_get_the_terminal(self):
        tty = mock.Mock(isatty=lambda: True)
        with mock.patch.object(cli.sys, "stdin", tty), mock.patch.object(cli, "on_android", return_value=False), \
                mock.patch.object(cli.sys, "platform", "win32"):
            self.assertTrue(cli.wants_window({}))
            self.assertFalse(cli.wants_window({"PADMINT_TERMINAL": "1"}))
        with mock.patch.object(cli.sys, "stdin", tty), mock.patch.object(cli, "on_android", return_value=False), \
                mock.patch.object(cli.sys, "platform", "linux"):
            self.assertFalse(cli.wants_window({}))
            self.assertTrue(cli.wants_window({"DISPLAY": ":0"}))
        # A phone opens the window in its browser through Termux's termux-open-url, when it has one.
        with tempfile.NamedTemporaryFile() as opener, mock.patch.object(cli.sys, "stdin", tty), \
                mock.patch.object(cli, "on_android", return_value=True):
            with mock.patch.object(cli, "TERMUX_OPEN_URL", Path(opener.name)):
                self.assertTrue(cli.wants_window({}))
            with mock.patch.object(cli, "TERMUX_OPEN_URL", Path(opener.name + ".missing")):
                self.assertFalse(cli.wants_window({}))
        with mock.patch.object(cli.sys, "stdin", mock.Mock(isatty=lambda: False)), \
                mock.patch.object(cli, "on_android", return_value=False):
            self.assertFalse(cli.wants_window({"DISPLAY": ":0"}))

    def test_make_tells_the_window_where_the_copy_is(self):
        with tempfile.TemporaryDirectory() as folder:
            result_file = Path(folder) / "result.json"
            copy = Path(folder) / "KartPad-v1-android-personal.so"

            def fake_make(*args):
                args[-1].append(copy)
                return 0
            with mock.patch.object(cli, "make", side_effect=fake_make):
                code = cli.main(["make", "kartpad", "android", "--out", folder, "--result-file", str(result_file)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(result_file.read_text()), {"file": str(copy)})


if __name__ == "__main__":
    unittest.main()


class PhaseTests(unittest.TestCase):
    """make writes what it is doing to PADMINT_EVENTS; the page shows it as a checklist."""

    def test_events_become_phases_tools_and_the_current_stage(self):
        from padmint.ui import phases
        events = [json.dumps(e) for e in (
            {"phase": "release", "state": "running"}, {"phase": "release", "state": "done", "version": "v0.7.8"},
            {"phase": "source", "state": "done", "folder": "/x"},
            {"phase": "tools", "state": "running"},
            {"phase": "tool", "name": "android-ndk", "state": "downloading", "percent": 40, "source": "dl.google.com"},
            {"phase": "tool", "name": "android-ndk", "state": "ready"},
            {"phase": "build", "state": "running"},
            {"phase": "stage", "stage": "compile", "completed": 3, "total": 9})] + ["not json"]
        found, tool_list, stage = phases(events, None)
        self.assertEqual([(p["id"], p["state"]) for p in found],
                         [("release", "done"), ("source", "done"), ("tools", "running"), ("build", "running")])
        self.assertEqual(found[0]["version"], "v0.7.8")
        self.assertEqual(tool_list, [{"name": "android-ndk", "state": "ready", "percent": 40, "source": "dl.google.com"}])
        self.assertEqual(stage["completed"], 3)
        failed, _tools, _stage = phases(events, 1)
        self.assertEqual(failed[-1]["state"], "failed")
        cancelled, _tools, _stage = phases(events, 130)
        self.assertEqual(cancelled[-1]["state"], "cancelled")

    def test_make_reports_only_when_the_window_asks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "events.jsonl"
            with mock.patch.dict("os.environ", {"PADMINT_EVENTS": str(path)}):
                cli.report("release", state="running")
            self.assertEqual(json.loads(path.read_text())["phase"], "release")
            with mock.patch.dict("os.environ", {}, clear=True):
                cli.report("release", state="done")  # no window: nothing written, no error
            self.assertEqual(len(path.read_text().splitlines()), 1)


class ReleaseRecipeTests(unittest.TestCase):
    """The plan keeps a recipe read from the release; a failed read is tried again next time."""
    def setUp(self):
        from padmint import ui
        self.ui = ui
        ui.RECIPES.clear()
        self.addCleanup(ui.RECIPES.clear)

    def test_a_failed_read_is_tried_again(self):
        recipe = {"name": "ExamplePad"}
        reads = [RuntimeError("offline"), (recipe, "examplepad v1.0.0 release")]

        def published(game):
            result = reads.pop(0)
            if isinstance(result, Exception):
                raise result
            return result
        with mock.patch.object(cli, "published_recipe", side_effect=published):
            self.assertIsNone(self.ui.release_recipe("examplepad"))
            self.assertEqual(self.ui.release_recipe("examplepad"), recipe)
            self.assertEqual(self.ui.release_recipe("examplepad"), recipe)  # kept: no third read

    def test_the_built_in_copy_is_used_but_not_kept(self):
        built_in = {"name": "ExamplePad (built in)"}
        with mock.patch.object(cli, "published_recipe",
                               return_value=(built_in, "PadMint's built-in copy; could not reach the release")) as read:
            self.assertEqual(self.ui.release_recipe("examplepad"), built_in)
            self.ui.release_recipe("examplepad")
            self.assertEqual(read.call_count, 2)
