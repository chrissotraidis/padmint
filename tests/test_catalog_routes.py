"""Hosted builds and Windows promises follow the selected release's recipe."""
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest import mock

from padmint import manifest

SPEC = importlib.util.spec_from_file_location(
    "audit_catalog", Path(__file__).resolve().parents[1] / "scripts/audit-catalog.py")
audit_catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_catalog)


def entry():
    return {"id": "testpad", "repo_url": "https://github.com/example/testpad",
            "player_targets": ["ios"], "player_game_file": "in-app", "free_space_gb": 1,
            "github_build": True}


def recipe():
    return {"id": "testpad", "inputs": [{"when": "in-app"}], "kind": "clean-engine",
            "targets": {"ios": {"hosts": {"macos-arm64": "experimental"},
                                "command": ["build"]}}}


class CatalogRouteTests(unittest.TestCase):
    def read_entry(self, data):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "testpad.json").write_text(json.dumps(data))
            with mock.patch.object(manifest, "CATALOG", Path(folder)):
                return manifest.catalog()["testpad"]

    def test_other_ports_reject_dangling_self_and_duplicate_links(self):
        for ports in ("testpad", ["missing"], ["testpad"], [None]):
            with self.subTest(ports=ports), self.assertRaisesRegex(ValueError, "other_ports"):
                self.read_entry(dict(entry(), other_ports=ports))

    def test_github_flag_is_a_boolean_and_requires_in_app_ios(self):
        self.assertTrue(self.read_entry(entry())["github_build"])
        for change in ({"github_build": "false"}, {"github_build": 1},
                       {"player_game_file": "build"}, {"player_targets": ["macos"]}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "github_build"):
                self.read_entry(dict(entry(), **change))
        self.assertFalse(self.read_entry(dict(entry(), github_build=False, player_game_file="build"))["github_build"])

    def test_private_cloud_build_requires_boolean_and_its_own_setup_guide(self):
        declared = dict(entry(), github_build_private=True,
                        off_mac={"text": "Use a private copy", "url": "https://example.com/private-build"})
        self.assertTrue(self.read_entry(declared)["github_build_private"])
        for change in ({"github_build_private": "true"}, {"github_build": False}, {"off_mac": None}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "github_build_private"):
                self.read_entry(dict(declared, **change))

    def test_external_workflow_does_not_enable_the_shared_builder(self):
        external = dict(entry(), github_build=False, player_game_file="build",
                        off_mac={"text": "Use this game's Xbox workflow", "url": "https://example.com/guide",
                                 "github_workflow": True})
        self.assertTrue(self.read_entry(external)["off_mac"]["github_workflow"])
        with self.assertRaisesRegex(ValueError, "not offered"):
            manifest.validate_github_build(external, recipe())
        for change in ({"off_mac": dict(external["off_mac"], github_workflow="true")},
                       {"github_build": True, "player_game_file": "in-app"}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "github_workflow"):
                self.read_entry(dict(external, **change))

    def test_selected_recipe_inputs_block_hosted_build_even_when_catalog_is_stale(self):
        released = recipe()
        released["inputs"][0]["when"] = "build"
        with self.assertRaisesRegex(ValueError, "keep this build local"):
            manifest.validate_github_build(entry(), released)
        findings = audit_catalog.route_problems(entry(), released)
        self.assertTrue(any("GitHub build unavailable" in finding for finding in findings))

    def test_unspecified_input_timing_is_private_build_input(self):
        released = recipe()
        released["inputs"] = [{}]
        with self.assertRaisesRegex(ValueError, "game file"):
            manifest.validate_github_build(entry(), released)

    def test_catalog_and_release_must_agree_about_installed_inputs(self):
        released = recipe()
        released["inputs"] = [{"when": "build", "selection": "installed"}]
        declared = dict(entry(), github_build=False, player_game_file="installed")
        self.assertEqual(audit_catalog.route_problems(declared, released), [])
        problems = audit_catalog.route_problems(dict(declared, player_game_file="in-app"), released)
        self.assertEqual(len(problems), 1)
        self.assertIn("recipe needs installed input", problems[0])

    def test_hosted_build_requires_the_matching_game_and_runnable_mac_target(self):
        self.assertIsNotNone(manifest.validate_github_build(entry(), recipe()))
        for change in ({"id": "otherpad"}, {"targets": {}},
                       {"targets": {"ios": {"hosts": {"macos-arm64": "planned"}}}},
                       {"targets": {"ios": {"hosts": {"windows-x86_64": "experimental"}}}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                manifest.validate_github_build(entry(), dict(recipe(), **change))

    def test_a_local_only_game_is_not_accepted_for_hosting(self):
        with self.assertRaisesRegex(ValueError, "not offered"):
            manifest.validate_github_build(dict(entry(), github_build=False), recipe())

    def test_off_mac_flag_requires_both_architectures_on_windows_and_linux(self):
        data = dict(entry(), github_build=False, ios_off_mac=True)
        released = recipe()
        hosts = released["targets"]["ios"]["hosts"]
        for host in audit_catalog.OFF_MAC_HOSTS:
            hosts[host] = "experimental"
        self.assertEqual(audit_catalog.route_problems(data, released), [])
        for host in audit_catalog.OFF_MAC_HOSTS:
            broken = copy.deepcopy(released)
            broken["targets"]["ios"]["hosts"].pop(host)
            with self.subTest(host=host):
                self.assertEqual(len(audit_catalog.route_problems(data, broken)), 1)
                self.assertIn(host, audit_catalog.route_problems(data, broken)[0])

    def test_exact_advertised_hosts_override_flags_without_requiring_linux(self):
        data = dict(entry(), github_build=False, ios_hosts=["windows-arm64"],
                    ios_off_mac=True, ios_intel_mac=True)
        released = recipe()
        released["targets"]["ios"]["hosts"] = {"windows-arm64": "experimental"}
        self.assertEqual(audit_catalog.route_problems(data, released), [])
        released["targets"]["ios"]["hosts"] = {"windows-x86_64": "experimental"}
        problems = audit_catalog.route_problems(data, released)
        self.assertEqual(len(problems), 2)
        self.assertIn("windows-arm64", problems[0])
        # The recipe builds on x64, which the catalog hides.
        self.assertIn("windows-x86_64", problems[1])
        self.assertIn("hides", problems[1])

    def test_audit_rejects_a_release_recipe_for_a_different_game(self):
        findings = audit_catalog.route_problems(dict(entry(), github_build=False), dict(recipe(), id="otherpad"))
        self.assertEqual(findings, ["the published recipe declares otherpad, not testpad"])

    def test_readme_help_anchors(self):
        text = """<a id="install"></a>
<a name='legacy'></a>
## Get BlueWake
[Missing](#missing)
```html
<a id="example"></a>
```
"""
        self.assertEqual(audit_catalog.readme_anchors(text), {"install", "legacy", "get-bluewake"})

    def test_json_report_preserves_architecture_status_and_marks_evidence_limits(self):
        data = entry()
        released = recipe()
        released["targets"]["ios"]["hosts"]["windows-x86_64"] = "planned"
        with mock.patch.object(audit_catalog, "catalog", return_value={"testpad": data}), \
                mock.patch.object(audit_catalog.cli, "latest_release", return_value=("v1.2.3", {})), \
                mock.patch.object(audit_catalog.cli, "published_recipe", return_value=(released, "testpad v1.2.3 release")), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(audit_catalog.audit(json_output=True), 0)
        report = json.loads(output.getvalue())
        self.assertIn("runtime not tested", report["evidence"])
        self.assertEqual(report["games"][0]["release"], "v1.2.3")
        self.assertEqual(report["games"][0]["targets"]["ios"]["hosts"]["windows-x86_64"], "planned")
        self.assertTrue(report["games"][0]["github_mac_ios"])

    def test_base_app_uses_tagged_source_version_instead_of_release_tag_spelling(self):
        released = recipe()
        released["targets"]["ios"]["published_app"] = "Game-v{version}-ios.ipa"
        release = ("release-build-123", {"Game-v1.2.3-ios.ipa": "app-url", "SHA256SUMS": "sums-url"})
        with mock.patch.object(audit_catalog.urllib.request, "urlopen",
                               return_value=io.BytesIO(b'{"version":"1.2.3","build":123}')) as fetch:
            self.assertEqual(audit_catalog.published_app_problems(entry(), released, release), [])
        self.assertEqual(fetch.call_args.args[0],
                         "https://raw.githubusercontent.com/example/testpad/release-build-123/version.json")

    def test_missing_version_file_uses_the_same_tag_fallback_as_make(self):
        with mock.patch.object(audit_catalog.urllib.request, "urlopen",
                               side_effect=urllib.error.HTTPError("url", 404, "Not found", {}, None)):
            self.assertEqual(audit_catalog.release_version(entry()["repo_url"], "v1.2.3"), "1.2.3")
        for data in (b"not JSON", b'{"version":"2.0.0"}', b'{"version":"2.0.0","build":0}'):
            with self.subTest(data=data), mock.patch.object(audit_catalog.urllib.request, "urlopen",
                                                           return_value=io.BytesIO(data)):
                self.assertEqual(audit_catalog.release_version(entry()["repo_url"], "v1.2.3"), "1.2.3")

    def test_base_app_cannot_come_from_a_different_release_or_lack_checksums(self):
        released = recipe()
        released["targets"]["ios"]["published_app"] = "Game-v{version}-ios.ipa"
        with mock.patch.object(audit_catalog, "release_version", return_value="1.2.3"):
            problems = audit_catalog.published_app_problems(
                entry(), released, ("v1.2.3", {"Game-v1.2.2-ios.ipa": "older-url", "SHA256SUMS": "sums-url"}))
            self.assertEqual(len(problems), 1)
            self.assertIn("Game-v1.2.3-ios.ipa", problems[0])
            problems = audit_catalog.published_app_problems(
                entry(), released, ("v1.2.3", {"Game-v1.2.3-ios.ipa": "app-url"}))
            self.assertEqual(len(problems), 1)
            self.assertIn("no SHA256SUMS", problems[0])

    def test_network_failure_cannot_silently_change_the_base_app_version(self):
        released = recipe()
        released["targets"]["ios"]["published_app"] = "Game-v{version}-ios.ipa"
        with mock.patch.object(audit_catalog.urllib.request, "urlopen", side_effect=OSError("offline")):
            problems = audit_catalog.published_app_problems(
                entry(), released, ("v1.2.3", {"Game-v1.2.3-ios.ipa": "app-url", "SHA256SUMS": "sums-url"}))
        self.assertEqual(len(problems), 1)
        self.assertIn("cannot check", problems[0])

    def test_games_without_base_apps_need_no_version_metadata_request(self):
        with mock.patch.object(audit_catalog.urllib.request, "urlopen") as fetch:
            self.assertEqual(audit_catalog.published_app_problems(entry(), recipe(), ("v1.2.3", {})), [])
        fetch.assert_not_called()

    def test_a_planned_target_does_not_need_a_published_base_app_yet(self):
        released = recipe()
        released["targets"]["ios"].update(published_app="Game-v{version}-ios.ipa",
                                          hosts={"macos-arm64": "planned"})
        with mock.patch.object(audit_catalog.urllib.request, "urlopen") as fetch:
            self.assertEqual(audit_catalog.published_app_problems(entry(), released, ("v1.2.3", {})), [])
        fetch.assert_not_called()

    def test_windows_route_guardrail_validates_scripts_tools_module_and_commands(self):
        win_entry = dict(entry(), github_build=False, ios_hosts=["macos-arm64", "windows-x86_64", "windows-arm64"])
        win_recipe = {
            "id": "testpad",
            "inputs": [{"when": "build"}],
            "kind": "disc-translation",
            "targets": {
                "ios": {
                    "hosts": {"macos-arm64": "verified", "windows-x86_64": "experimental", "windows-arm64": "experimental"},
                    "tools": ["git", "cmake", "ninja", "llvm", "libcxx"],
                    "published_app": "TestPad-v{version}-ios-shell.ipa",
                    "ios_module": {"on": ["windows"], "file": "{work}/Game.dylib", "into": "Game.dylib"},
                    "steps": [
                        {"stage": "mac", "on": ["macos"], "command": ["bash", "{repo}/scripts/build-mac.sh"]},
                        {"stage": "win", "on": ["windows"],
                         "command": ["{python}", "{repo}/scripts/build-win.py", "--toolchain", "{ios_toolchain}"]},
                    ],
                }
            },
        }
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder, "scripts/build-win.py")
            script.parent.mkdir(parents=True)
            script.write_text("print('ok')\n")
            self.assertEqual(audit_catalog.windows_route_problems(win_entry, win_recipe, checkout=folder), [])

            # Missing script in checkout is caught immediately.
            script.unlink()
            problems = audit_catalog.windows_route_problems(win_entry, win_recipe, checkout=folder)
            self.assertTrue(any("missing script scripts/build-win.py" in p for p in problems), problems)

        # Missing script in tagged release on GitHub is caught too.
        with mock.patch.object(audit_catalog, "repo_file_exists", return_value=False):
            problems = audit_catalog.windows_route_problems(win_entry, win_recipe, tag="v1.0.0")
            self.assertTrue(any("missing script scripts/build-win.py" in p for p in problems), problems)

        # Unix-only commands and .sh scripts fail on Windows routes.
        unix_recipe = copy.deepcopy(win_recipe)
        unix_recipe["targets"]["ios"]["steps"][1]["command"] = ["bash", "{repo}/scripts/build-win.sh"]
        with mock.patch.object(audit_catalog, "repo_file_exists", return_value=True):
            problems = audit_catalog.windows_route_problems(win_entry, unix_recipe, tag="v1.0.0")
            self.assertTrue(any("Unix-only command" in p for p in problems), problems)
            self.assertTrue(any("shell script" in p for p in problems), problems)

        # {ios_toolchain} without active ios_module on Windows fails.
        no_module = copy.deepcopy(win_recipe)
        no_module["targets"]["ios"]["ios_module"]["on"] = ["linux"]
        with mock.patch.object(audit_catalog, "repo_file_exists", return_value=True):
            problems = audit_catalog.windows_route_problems(win_entry, no_module, tag="v1.0.0")
            self.assertTrue(any("without an active ios_module" in p for p in problems), problems)

        # Missing published_app with ios_module fails.
        no_app = copy.deepcopy(win_recipe)
        no_app["targets"]["ios"].pop("published_app")
        with mock.patch.object(audit_catalog, "repo_file_exists", return_value=True):
            problems = audit_catalog.windows_route_problems(win_entry, no_app, tag="v1.0.0")
            self.assertTrue(any("needs published_app" in p for p in problems), problems)

        # Tool without a Windows download in tools.lock.json fails.
        missing_tool = copy.deepcopy(win_recipe)
        missing_tool["targets"]["ios"]["tools"] = ["git", "mac-only-tool"]
        fake_lock = dict(audit_catalog.tools.lock(), **{"mac-only-tool": {"version": "1", "hosts": {"macos-arm64": {"url": "x"}}}})
        with mock.patch.object(audit_catalog, "repo_file_exists", return_value=True), \
                mock.patch.object(audit_catalog.tools, "lock", return_value=fake_lock):
            problems = audit_catalog.windows_route_problems(win_entry, missing_tool, tag="v1.0.0")
            self.assertTrue(any("no windows-x86_64 download" in p for p in problems), problems)
            self.assertTrue(any("no windows-arm64 download" in p for p in problems), problems)

    def test_windows_only_audit_filters_to_games_with_windows_routes(self):
        mac_only = dict(entry(), id="macpad", github_build=False)
        win_game = dict(entry(), id="winpad", github_build=False, ios_hosts=["macos-arm64", "windows-x86_64"])
        win_recipe = dict(recipe(), id="winpad")
        win_recipe["targets"]["ios"]["hosts"] = {"macos-arm64": "verified", "windows-x86_64": "experimental"}
        win_recipe["targets"]["ios"]["command"] = ["{python}", "-m", "winpad_builder"]
        with mock.patch.object(audit_catalog, "catalog", return_value={"macpad": mac_only, "winpad": win_game}), \
                mock.patch.object(audit_catalog.cli, "latest_release", return_value=("v1.0.0", {})) as latest, \
                mock.patch.object(audit_catalog.cli, "published_recipe", return_value=(win_recipe, "winpad v1.0.0 release")), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(audit_catalog.audit(json_output=True, windows_only=True), 0)
        report = json.loads(output.getvalue())
        self.assertEqual([row["game"] for row in report["games"]], ["winpad"])
        latest.assert_called_once_with(win_game["repo_url"])


if __name__ == "__main__":
    unittest.main()
