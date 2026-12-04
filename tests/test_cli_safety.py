import io
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from typer.testing import CliRunner

from llm_connector import llc


class CliSafetyTest(unittest.TestCase):
    def test_system_file_decode_failure_fails_closed_in_all_modes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "system"
            path.write_bytes(b"\xff")
            for piped, continued in ((True, False), (True, True), (False, False)):
                with (
                    self.subTest(piped=piped, continued=continued),
                    patch.object(llc, "is_piped_input", return_value=piped),
                    patch.object(llc, "chat_request") as request,
                ):
                    result = CliRunner().invoke(llc.APP, ["chat", "-S", str(path)] + (["--continue"] if continued else []), input="hello")
                    self.assertNotEqual(result.exit_code, 0)
                    self.assertIn("System file error", result.output)
                    request.assert_not_called()

    def test_continue_without_terminal_does_not_send(self):
        with (
            patch.object(llc, "is_piped_input", return_value=True),
            patch.object(llc, "_open_interactive_input", return_value=None),
            patch.object(llc, "chat_request") as request,
        ):
            result = CliRunner().invoke(llc.APP, ["chat", "--continue"], input="private input")
            self.assertNotEqual(result.exit_code, 0)
            self.assertIn("No controlling terminal", result.output)
            request.assert_not_called()

    def test_continue_initial_failure_exits_and_closes_tty(self):
        tty = io.StringIO()
        with (
            patch.object(llc, "is_piped_input", return_value=True),
            patch.object(llc, "_open_interactive_input", return_value=tty),
            patch.object(llc, "setup_readline"),
            patch.object(llc, "_run_chat_exchange", side_effect=RuntimeError("failed")),
        ):
            result = CliRunner().invoke(llc.APP, ["chat", "--continue"], input="hello")
            self.assertNotEqual(result.exit_code, 0)
            self.assertIn("failed", result.output)
            self.assertTrue(tty.closed)

    def test_history_private_and_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            history = Path(directory) / "history"
            target = Path(directory) / "target"
            target.write_text("untouched")
            history.symlink_to(target)
            fake = Mock()
            fake.write_history_file.side_effect = lambda name: Path(name).write_text("secret")
            with patch.object(llc, "HISTORY_FILE", str(history)), patch.object(llc, "readline", fake), patch.object(llc.atexit, "register"):
                llc.setup_readline()
                fake.read_history_file.assert_not_called()
                llc.save_history()
                self.assertEqual(target.read_text(), "untouched")
                self.assertEqual(stat.S_IMODE(history.stat().st_mode), 0o600)
                os.chmod(history, 0o644)
                llc.setup_readline()
                self.assertEqual(stat.S_IMODE(history.stat().st_mode), 0o600)
                fake.read_history_file.assert_called_once()

    def test_cli_prompt_history_is_opt_in(self):
        for command in ("chat", "completions"):
            for flags, enabled in (([], False), (["--readline-history"], True), (["--no-readline-history"], False)):
                with self.subTest(command=command, flags=flags), tempfile.TemporaryDirectory() as directory:
                    history = Path(directory) / "history"
                    history.write_text("existing prompt")
                    os.chmod(history, 0o644)
                    fake = Mock()
                    with (
                        patch.object(llc, "is_piped_input", return_value=False),
                        patch.object(llc, "HISTORY_FILE", str(history)),
                        patch.object(llc, "readline", fake),
                        patch.object(llc.atexit, "register") as register,
                    ):
                        result = CliRunner().invoke(llc.APP, [command, *flags], input="/exit\n")

                    self.assertEqual(result.exit_code, 0, result.output)
                    fake.set_auto_history.assert_called_once_with(enabled)
                    self.assertEqual(history.read_text(), "existing prompt")
                    if not enabled:
                        fake.read_history_file.assert_not_called()
                        register.assert_not_called()
                        self.assertEqual(stat.S_IMODE(history.stat().st_mode), 0o644)
                    else:
                        fake.read_history_file.assert_called_once()
                        register.assert_called_once_with(llc.save_history)

    def test_models_invalid_top_level(self):
        for payload in (None, [], "oops", 1):
            response = Mock(status_code=200)
            response.json.return_value = payload
            with self.subTest(payload=payload), patch.object(llc.requests, "get", return_value=response):
                with self.assertRaisesRegex(ValueError, "Invalid models response"):
                    llc.fetch_models("http://example/v1", {})

    def test_interactive_completion_renders_literal_markup(self):
        console = Mock()
        console.input.side_effect = ["hello", "/exit"]
        response = Mock(status_code=200)
        response.json.return_value = {"choices": [{"text": "[red]literal[/red]"}]}
        with (
            patch.object(llc, "is_piped_input", return_value=False),
            patch.object(llc, "Console", return_value=console),
            patch.object(llc, "setup_readline"),
            patch.object(llc, "completions_request", return_value=response),
        ):
            llc.completions_cmd(url="http://example", token=None, model="m", stream=False)
        console.print.assert_called_with("[red]literal[/red]", style="green", markup=False)
