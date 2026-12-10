"""PadMint lists only Chris's own game ports (AGENTS.md: "Only Chris's own games")."""
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from padmint import cli, manifest

OWNER = "https://github.com/chrissotraidis/"
# Recipe-only wrappers around other people's projects were removed and must not return.
NOT_OURS = {"melee-pc", "melee-pc-padmint"}


def init_git_repo(path, recipe=None, remote_url=None, remote_name="origin", filename="padmint.json"):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    if recipe is not None:
        (path / filename).write_text(json.dumps(recipe))
        subprocess.run(["git", "-C", str(path), "add", filename], check=True)
    subprocess.run(
        ["git", "-C", str(path), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "commit", "-qm", "fixture", "--allow-empty"],
        check=True,
    )
    if remote_url is not None:
        subprocess.run(["git", "-C", str(path), "remote", "add", remote_name, remote_url], check=True)
    return subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True, check=True,
    ).stdout.strip()


class OwnershipTests(unittest.TestCase):
    def test_every_entry_is_a_chrissotraidis_game_repository(self):
        for game, entry in manifest.catalog().items():
            with self.subTest(game=game):
                self.assertTrue(entry["repo_url"].startswith(OWNER), entry["repo_url"])
                self.assertNotIn(game, NOT_OURS)
                self.assertNotIn(entry["repo_url"].rstrip("/").rsplit("/", 1)[-1], NOT_OURS)

    def test_other_ports_only_name_our_own_catalog_games(self):
        games = manifest.catalog()
        for game, entry in games.items():
            for port in entry.get("other_ports", []):
                with self.subTest(game=game, port=port):
                    self.assertIn(port, games)
                    self.assertTrue(games[port]["repo_url"].startswith(OWNER))

    def test_the_build_workflow_offers_no_removed_project(self):
        workflow = (manifest.CATALOG.parent / ".github/workflows/build-for-iphone.yml").read_text()
        for name in NOT_OURS:
            self.assertNotIn(name, workflow)


class LocalRecipeOwnershipTests(unittest.TestCase):
    def synthetic_recipe(self, game_id="synthetic-own-port"):
        return dict(manifest.catalog()["kartpad"]["manifest"], id=game_id)

    def test_removed_games_are_rejected_before_reading_a_local_recipe(self):
        for game in NOT_OURS:
            with self.subTest(game=game), \
                    mock.patch.object(manifest, "repository_manifest") as read:
                with self.assertRaisesRegex(ValueError, "was removed"):
                    manifest.manifest_for(game, Path("synthetic-checkout"))
                read.assert_not_called()

    def test_removed_games_are_rejected_without_a_checkout_too(self):
        for game in NOT_OURS:
            with self.subTest(game=game), self.assertRaisesRegex(ValueError, "was removed"):
                manifest.manifest_for(game)

    def test_removed_project_origin_and_recipe_id_are_rejected(self):
        for origin in ("https://github.com/chrissotraidis/melee-pc.git",
                       "git@github.com:chrissotraidis/melee-pc-padmint.git"):
            with self.subTest(origin=origin), tempfile.TemporaryDirectory() as folder:
                init_git_repo(folder, recipe=self.synthetic_recipe("synthetic-alias"), remote_url=origin)
                with mock.patch.object(manifest, "repository_manifest") as read, \
                        self.assertRaisesRegex(ValueError, "removed project"):
                    manifest.manifest_for("synthetic-alias", folder)
                read.assert_not_called()
        with tempfile.TemporaryDirectory() as folder:
            init_git_repo(folder, recipe=self.synthetic_recipe("melee-pc"))
            with self.assertRaisesRegex(ValueError, "was removed"):
                manifest.manifest_for("synthetic-alias", folder)

    def test_unknown_game_without_local_recipe_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            init_git_repo(folder, remote_url="https://github.com/chrissotraidis/synthetic-own-port.git")
            with self.assertRaisesRegex(ValueError, "Unknown game"):
                manifest.manifest_for("synthetic-own-port", folder)

    def test_mismatched_and_third_party_origins_are_rejected_before_reading_recipe(self):
        bad_origins = (
            ("synthetic-own-port", "https://github.com/someoneelse/synthetic-own-port.git", "not a chrissotraidis"),
            ("synthetic-own-port", "git@github.com:someoneelse/synthetic-own-port.git", "not a chrissotraidis"),
            ("synthetic-own-port", "ssh://git@github.com/999sian/melee-pc.git", "not a chrissotraidis"),
            ("synthetic-own-port", "https://gitlab.com/chrissotraidis/synthetic-own-port.git", "not a chrissotraidis"),
            ("kartpad", "https://github.com/chrissotraidis/bluewake.git", "does not match catalog repository"),
            ("kartpad", "https://github.com/someoneelse/kartpad.git", "not a chrissotraidis"),
        )
        for game, origin, pattern in bad_origins:
            with self.subTest(game=game, origin=origin), tempfile.TemporaryDirectory() as folder:
                init_git_repo(folder, recipe=self.synthetic_recipe(game), remote_url=origin)
                with mock.patch.object(manifest, "repository_manifest") as read, \
                        self.assertRaisesRegex(ValueError, pattern):
                    manifest.manifest_for(game, folder)
                read.assert_not_called()

    def test_non_origin_third_party_remote_is_rejected_when_origin_is_absent(self):
        with tempfile.TemporaryDirectory() as folder:
            init_git_repo(folder, recipe=self.synthetic_recipe("synthetic-own-port"),
                          remote_url="https://github.com/someoneelse/upstream-port.git", remote_name="upstream")
            with self.assertRaisesRegex(ValueError, "not a chrissotraidis"):
                manifest.manifest_for("synthetic-own-port", folder)

    def test_existing_port_edits_with_matching_origin_succeed_offline(self):
        for origin in ("https://github.com/chrissotraidis/kartpad",
                       "https://github.com/ChrisSotraidis/KartPad.git",
                       "git@github.com:chrissotraidis/kartpad.git",
                       "ssh://git@github.com/chrissotraidis/kartpad.git"):
            with self.subTest(origin=origin), tempfile.TemporaryDirectory() as folder:
                edited = dict(manifest.catalog()["kartpad"]["manifest"], name="KartPad Edited")
                init_git_repo(folder, recipe=edited, remote_url=origin)
                found, source = manifest.manifest_for("kartpad", folder)
                self.assertEqual(found["name"], "KartPad Edited")
                self.assertEqual(source, "repository")

    def test_new_local_recipe_development_still_works_in_both_formats(self):
        recipe = self.synthetic_recipe("synthetic-own-port")
        for filename in ("padmint.json", "padforge.json"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as folder:
                Path(folder, filename).write_text(json.dumps(recipe))
                found, source = manifest.manifest_for("synthetic-own-port", folder)
                self.assertEqual(found["id"], "synthetic-own-port")
                self.assertEqual(source, "repository")
        # Also works in an offline git checkout with no remotes or with a chrissotraidis origin.
        for origin in (None, "https://github.com/chrissotraidis/synthetic-own-port.git",
                       "git@github.com:chrissotraidis/synthetic-own-port.git"):
            with self.subTest(origin=origin), tempfile.TemporaryDirectory() as folder:
                init_git_repo(folder, recipe=recipe, remote_url=origin)
                found, source = manifest.manifest_for("synthetic-own-port", folder)
                self.assertEqual(found["id"], "synthetic-own-port")
                self.assertEqual(source, "repository")

    def test_worktrees_enforce_parent_repository_origin_offline(self):
        recipe = self.synthetic_recipe("synthetic-own-port")
        with tempfile.TemporaryDirectory() as folder:
            own_repo = Path(folder, "own-main")
            own_wt = Path(folder, "own-worktree")
            init_git_repo(own_repo, recipe=recipe,
                          remote_url="https://github.com/chrissotraidis/synthetic-own-port.git")
            subprocess.run(["git", "-C", str(own_repo), "worktree", "add", "-q", "-b", "wt", str(own_wt)], check=True)
            found, source = manifest.manifest_for("synthetic-own-port", own_wt)
            self.assertEqual(found["id"], "synthetic-own-port")
            self.assertEqual(source, "repository")

            other_repo = Path(folder, "other-main")
            other_wt = Path(folder, "other-worktree")
            init_git_repo(other_repo, recipe=recipe,
                          remote_url="https://github.com/someoneelse/synthetic-own-port.git")
            subprocess.run(["git", "-C", str(other_repo), "worktree", "add", "-q", "-b", "wt", str(other_wt)], check=True)
            with self.assertRaisesRegex(ValueError, "not a chrissotraidis"):
                manifest.manifest_for("synthetic-own-port", other_wt)

    def test_local_clone_chain_enforces_upstream_origin_like_player_check(self):
        recipe = self.synthetic_recipe("synthetic-own-port")
        with tempfile.TemporaryDirectory() as folder:
            source_other = Path(folder, "source-other")
            clone_other = Path(folder, "clone-other")
            init_git_repo(source_other, recipe=recipe,
                          remote_url="https://github.com/someoneelse/synthetic-own-port.git")
            subprocess.run(["git", "clone", "-q", str(source_other), str(clone_other)], check=True)
            with self.assertRaisesRegex(ValueError, "not a chrissotraidis"):
                manifest.manifest_for("synthetic-own-port", clone_other)

            source_own = Path(folder, "source-own")
            clone_own = Path(folder, "clone-own")
            init_git_repo(source_own, recipe=recipe,
                          remote_url="https://github.com/chrissotraidis/synthetic-own-port.git")
            subprocess.run(["git", "clone", "-q", str(source_own), str(clone_own)], check=True)
            found, source = manifest.manifest_for("synthetic-own-port", clone_own)
            self.assertEqual(found["id"], "synthetic-own-port")
            self.assertEqual(source, "repository")

    def test_cli_plan_refuses_third_party_repo_before_planning_or_downloads(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder, "third-party")
            rev = init_git_repo(repo, recipe=self.synthetic_recipe("synthetic-own-port"),
                                remote_url="https://github.com/someoneelse/synthetic-own-port.git")
            disc = Path(folder, "game.iso")
            disc.write_bytes(b"synthetic")
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                code = cli.main(["plan", "synthetic-own-port", "--repo", str(repo),
                                 "--revision", rev, "--target", "ios", "--disc", str(disc)])
            self.assertEqual(code, 1)
            self.assertIn("not a chrissotraidis", err.getvalue())


if __name__ == "__main__":
    unittest.main()
