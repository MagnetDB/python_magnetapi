"""Tests for list command."""

import argparse
from unittest.mock import Mock, patch

import pytest

from python_magnetapi.cli.commands.list import ListCommand
from python_magnetapi.cli.context import CLIContext


def make_context():
    ctx = Mock(spec=CLIContext)
    ctx.session = Mock()
    ctx.web = "http://test:8000"
    ctx.headers = {"Authorization": "test-key"}
    ctx.debug = False
    return ctx


def test_list_command_execution():
    """Test list command executes correctly."""
    context = make_context()

    with patch("python_magnetapi.utils.get_objects") as mock_get_objects:
        mock_get_objects.return_value = {
            "M10": {"name": "M10", "id": 1},
            "M11": {"name": "M11", "id": 2},
        }

        cmd = ListCommand()
        args = Mock()
        args.mtype = "magnet"
        args.filters = None
        args.properties = []

        exit_code = cmd.execute(args, context)

        assert exit_code == 0
        mock_get_objects.assert_called_once()


def test_list_command_properties(capsys):
    """Test list command displays selected properties and rejects unknown ones."""
    context = make_context()
    objects = {
        "M10": {"name": "M10", "id": 1, "status": "in_study", "type": "helix"},
        "M11": {"name": "M11", "id": 2, "status": "in_operation", "type": "helix"},
    }

    with patch("python_magnetapi.utils.get_objects", return_value=objects):
        cmd = ListCommand()
        args = Mock()
        args.mtype = "magnet"
        args.filters = None

        args.properties = ["status"]
        assert cmd.execute(args, context) == 0
        out = capsys.readouterr().out
        assert "status" in out and "in_operation" in out and "helix" not in out

        args.properties = ["ALL"]
        assert cmd.execute(args, context) == 0
        assert "helix" in capsys.readouterr().out

        args.properties = ["unknown"]
        with pytest.raises(RuntimeError, match="unknown properties"):
            cmd.execute(args, context)


def test_list_command_properties_parser():
    """Test list command parses --properties."""
    parser = argparse.ArgumentParser()
    cmd = ListCommand()
    cmd.configure_parser(parser)

    assert parser.parse_args([]).properties == []
    assert parser.parse_args(["--properties", "status", "type"]).properties == ["status", "type"]


def test_list_command_parser_configuration():
    """Test list command parser configuration."""
    parser = argparse.ArgumentParser()
    cmd = ListCommand()
    cmd.configure_parser(parser)

    args = parser.parse_args(["--mtype", "part"])
    assert args.mtype == "part"


def test_list_command_default_mtype():
    """Test list command defaults to magnet."""
    parser = argparse.ArgumentParser()
    cmd = ListCommand()
    cmd.configure_parser(parser)

    args = parser.parse_args([])
    assert args.mtype == "magnet"


def test_list_command_with_filter():
    """Test list command parses filter arguments."""
    parser = argparse.ArgumentParser()
    cmd = ListCommand()
    cmd.configure_parser(parser)

    args = parser.parse_args(["--filter", "status=active"])
    assert args.filters == ["status=active"]


def test_list_command_name_and_help():
    """Test list command metadata."""
    cmd = ListCommand()
    assert cmd.name == "list"
    assert cmd.help
