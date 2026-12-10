import io
import string
import unittest
from unittest import mock

from padmint import say


def fields(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


class LanguageTests(unittest.TestCase):
    def test_explicit_choice_wins_then_system_locale(self):
        self.assertEqual(say.language({"PADMINT_LANG": "es", "LANG": "pt_BR.UTF-8"}, windows=False), "es")
        self.assertEqual(say.language({"LANG": "pt_BR.UTF-8"}, windows=False), "pt")
        self.assertEqual(say.language({"LC_ALL": "es_MX.UTF-8", "LANG": "en_US.UTF-8"}, windows=False), "es")
        self.assertEqual(say.language({"LANG": "fr_FR.UTF-8"}, windows=False), "en")
        self.assertEqual(say.language({"LANG": "C"}, windows=False), "en")
        self.assertEqual(say.language({}, windows=False), "en")

    def test_windows_display_language(self):
        with mock.patch.object(say, "_windows_language", return_value="pt"):
            self.assertEqual(say.language({"LANG": "en_US.UTF-8"}, windows=True), "pt")
        with mock.patch.object(say, "_windows_language", return_value=None):
            self.assertEqual(say.language({"LANG": "es_ES.UTF-8"}, windows=True), "es")

    def test_every_message_has_all_languages_with_the_same_fields(self):
        for key, texts in say.MESSAGES.items():
            with self.subTest(key=key):
                self.assertEqual(set(texts), set(say.LANGUAGES))
                self.assertEqual({fields(text) == fields(texts["en"]) for text in texts.values()}, {True})

    def test_console_without_accents_gets_english_instead_of_an_error(self):
        ascii_out = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
        with mock.patch.dict("os.environ", {"PADMINT_LANG": "es"}), mock.patch.object(say.sys, "stdout", ascii_out):
            self.assertEqual(say.t("game"), "Game")
        utf8_out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.dict("os.environ", {"PADMINT_LANG": "es"}), mock.patch.object(say.sys, "stdout", utf8_out):
            self.assertEqual(say.t("game"), "Juego")

    def test_catalog_steps_use_their_translation_when_present(self):
        steps = {"steps": ["Install it."], "translations": {"pt": {"steps": ["Instale."]}}}
        utf8_out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(say.sys, "stdout", utf8_out):
            with mock.patch.dict("os.environ", {"PADMINT_LANG": "pt"}):
                self.assertEqual(say.localized(steps, "steps"), ["Instale."])
            with mock.patch.dict("os.environ", {"PADMINT_LANG": "es"}):
                self.assertEqual(say.localized(steps, "steps"), ["Install it."])


class RouteGlossaryTests(unittest.TestCase):
    EXPECTED = {
        "en": {
            "tab_build": "Build on this computer",
            "act_build": "Build on this computer",
            "tab_github": "Build on GitHub's Mac",
            "github_build_tag": "Build on GitHub's Mac",
            "route_github_t": "Build on GitHub's Mac",
            "tab_download": "Download the app",
            "act_download": "Download the app",
            "dl_tag": "Download the app",
            "get_app_t": "Download the app",
            "needs_mac_tag": "Needs an Apple Silicon Mac",
            "needs_apple_silicon": "Needs an Apple Silicon Mac",
            "route_mac_t": "Needs an Apple Silicon Mac",
            "other_routes_head": "Needs another computer",
            "build_elsewhere_tag": "Needs another computer",
            "route_other_t": "Needs another computer",
        },
        "es": {
            "tab_build": "Compilar en esta computadora",
            "act_build": "Compilar en esta computadora",
            "tab_github": "Compilar en el Mac de GitHub",
            "github_build_tag": "Compilar en el Mac de GitHub",
            "route_github_t": "Compilar en el Mac de GitHub",
            "tab_download": "Descargar la app",
            "act_download": "Descargar la app",
            "dl_tag": "Descargar la app",
            "get_app_t": "Descargar la app",
            "needs_mac_tag": "Necesita un Mac con Apple Silicon",
            "needs_apple_silicon": "Necesita un Mac con Apple Silicon",
            "route_mac_t": "Necesita un Mac con Apple Silicon",
            "other_routes_head": "Necesita otra computadora",
            "build_elsewhere_tag": "Necesita otra computadora",
            "route_other_t": "Necesita otra computadora",
        },
        "pt": {
            "tab_build": "Compilar neste computador",
            "act_build": "Compilar neste computador",
            "tab_github": "Compilar no Mac do GitHub",
            "github_build_tag": "Compilar no Mac do GitHub",
            "route_github_t": "Compilar no Mac do GitHub",
            "tab_download": "Baixar o app",
            "act_download": "Baixar o app",
            "dl_tag": "Baixar o app",
            "get_app_t": "Baixar o app",
            "needs_mac_tag": "Precisa de um Mac com Apple Silicon",
            "needs_apple_silicon": "Precisa de um Mac com Apple Silicon",
            "route_mac_t": "Precisa de um Mac com Apple Silicon",
            "other_routes_head": "Precisa de outro computador",
            "build_elsewhere_tag": "Precisa de outro computador",
            "route_other_t": "Precisa de outro computador",
        },
    }
    HOST_BUILD_TITLES = {
        "macos-arm64": {"en": "Build on this Mac", "es": "Compilar en este Mac", "pt": "Compilar neste Mac"},
        "macos-x86_64": {"en": "Build on this Mac", "es": "Compilar en este Mac", "pt": "Compilar neste Mac"},
        "windows-x86_64": {"en": "Build on this Windows PC", "es": "Compilar en este PC con Windows",
                           "pt": "Compilar neste PC com Windows"},
        "linux-x86_64": {"en": "Build on this Linux computer", "es": "Compilar en esta computadora con Linux",
                         "pt": "Compilar neste computador com Linux"},
    }
    RETIRED_LABELS = (
        "GitHub Cloud Build",
        "GitHub build available",
        "GitHub’s hosted Mac",
        "a temporary macOS machine",
        "Other build computer",
        "Other routes",
        "Build it on another computer",
        "Requires Apple Silicon",
        "Build here",
        "Get the app",
        "Get the ready-made app",
        "Local build on ",
        "Built locally on this computer",
        "este ordenador",
        "aplicación",
        "aplicaciones",
        "aplicativo",
        "aplicativos",
    )

    def test_say_messages_have_no_retired_route_or_noun_variants(self):
        for key, texts in say.MESSAGES.items():
            for lang, value in texts.items():
                with self.subTest(key=key, lang=lang):
                    for retired in self.RETIRED_LABELS:
                        self.assertNotIn(retired, value)

    def test_rendered_pages_use_canonical_glossary_across_hosts_and_languages(self):
        from padmint import cli, ui
        hosts = ("macos-arm64", "macos-x86_64", "windows-x86_64", "linux-x86_64")
        for host in hosts:
            for lang in say.LANGUAGES:
                with self.subTest(host=host, lang=lang), \
                        mock.patch.object(cli, "host_id", return_value=host), \
                        mock.patch.object(cli, "on_android", return_value=False):
                    data = ui.player_data(lang)
                    for key, expected in self.EXPECTED[lang].items():
                        self.assertEqual(data["text"][key], expected)
                    self.assertEqual(data["text"]["build_title"], self.HOST_BUILD_TITLES[host][lang])
                    # No legacy route labels leak into cards or tags on any host or language.
                    for item in data["later"]:
                        tag = item.get("tag") or ""
                        self.assertNotIn("GitHub Cloud Build", tag)
                        self.assertNotIn("Other build computer", tag)
                        if item.get("github"):
                            self.assertTrue(tag.startswith(self.EXPECTED[lang]["tab_github"]), tag)


if __name__ == "__main__":
    unittest.main()
