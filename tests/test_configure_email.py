"""Tests for configure_email – validation logic run via simulated stdin."""

import io
from unittest import mock

import pytest

import configure_email


class TestConfigureEmailValidation:
    """Exercise the validation paths inside configure_email()."""

    def test_invalid_email_no_at(self, capsys):
        """An email without '@' should be rejected."""
        with mock.patch("builtins.input", side_effect=["bademail", "apppassword1234"]):
            configure_email.configure_email()
        captured = capsys.readouterr().out
        assert "Invalid email" in captured

    def test_empty_email(self, capsys):
        with mock.patch("builtins.input", side_effect=["", "apppassword1234"]):
            configure_email.configure_email()
        captured = capsys.readouterr().out
        assert "Invalid email" in captured

    def test_short_password(self, capsys):
        with mock.patch("builtins.input", side_effect=["user@gmail.com", "short"]):
            configure_email.configure_email()
        captured = capsys.readouterr().out
        assert "too short" in captured

    def test_valid_input_updates_file(self, tmp_path, capsys):
        """Given valid inputs and a mock app.py file, it should write changes."""
        fake_app = tmp_path / "app.py"
        fake_app.write_text(
            "EMAIL_CONFIG = {\n"
            "    'SENDER_EMAIL': 'old@example.com',\n"
            "    'SENDER_PASSWORD': 'oldpassword12345',\n"
            "}\n"
        )

        with (
            mock.patch("builtins.input", side_effect=["new@gmail.com", "abcdefghij123456"]),
            mock.patch("builtins.open", side_effect=[
                fake_app.open("r"),
                fake_app.open("w"),
            ]),
        ):
            configure_email.configure_email()

        captured = capsys.readouterr().out
        assert "updated successfully" in captured

    def test_file_read_error(self, capsys):
        """If app.py cannot be opened, a user-friendly error is printed."""
        with (
            mock.patch("builtins.input", side_effect=["user@gmail.com", "apppassword1234"]),
            mock.patch("builtins.open", side_effect=FileNotFoundError("app.py not found")),
        ):
            configure_email.configure_email()
        captured = capsys.readouterr().out
        assert "Error updating app.py" in captured or "manually update" in captured
