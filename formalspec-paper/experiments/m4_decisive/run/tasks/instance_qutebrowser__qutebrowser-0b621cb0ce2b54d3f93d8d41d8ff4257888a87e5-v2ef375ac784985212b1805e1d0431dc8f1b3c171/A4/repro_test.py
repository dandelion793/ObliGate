# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2015-2021 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# This file is part of qutebrowser.
#
# qutebrowser is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# qutebrowser is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with qutebrowser.  If not, see <https://www.gnu.org/licenses/>.

"""Tests for qutebrowser.misc.guiprocess error message formatting."""

import logging
import sys

import pytest
from PyQt5.QtCore import QProcess

from qutebrowser.misc import guiprocess
from qutebrowser.utils import message, utils
from qutebrowser.browser import qutescheme


@pytest.fixture()
def proc(qtbot, caplog):
    """A fixture providing a GUIProcess and cleaning it up after the test."""
    p = guiprocess.GUIProcess('testprocess')
    yield p
    if p._proc.state() == QProcess.Running:
        with caplog.at_level(logging.ERROR):
            with qtbot.wait_signal(p.finished, timeout=10000,
                                  raising=False) as blocker:
                p._proc.terminate()
            if not blocker.signal_triggered:
                p._proc.kill()
            p._proc.waitForFinished()


@pytest.fixture()
def fake_proc(monkeypatch, stubs):
    """A fixture providing a GUIProcess with a mocked QProcess."""
    p = guiprocess.GUIProcess('testprocess')
    monkeypatch.setattr(p, '_proc', stubs.fake_qprocess())
    return p


def test_on_error_failed_to_start_linux_no_such_file(proc, monkeypatch, message_mock):
    """O02: FailedToStart error on Linux shows command and hint for 'No such file or directory'."""
    # Mock platform to be non-Windows
    monkeypatch.setattr(utils, 'is_windows', False)
    
    # Mock the process to have FailedToStart error with specific error string
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "No such file or directory")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.FailedToStart)
    
    # Set the command that would have been used
    proc.cmd = "/nonexistent/command"
    
    # Trigger the error
    proc._on_error(QProcess.FailedToStart)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess '/nonexistent/command' failed to start: No such file or directory" in msg.text
    assert "(Hint: Make sure '/nonexistent/command' exists and is executable)" in msg.text


def test_on_error_failed_to_start_linux_permission_denied(proc, monkeypatch, message_mock):
    """O02, O03: FailedToStart error on Linux shows command and hint for 'Permission denied'."""
    # Mock platform to be non-Windows
    monkeypatch.setattr(utils, 'is_windows', False)
    
    # Mock the process to have FailedToStart error with specific error string
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Permission denied")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.FailedToStart)
    
    # Set the command that would have been used
    proc.cmd = "/usr/bin/protected"
    
    # Trigger the error
    proc._on_error(QProcess.FailedToStart)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess '/usr/bin/protected' failed to start: Permission denied" in msg.text
    assert "(Hint: Make sure '/usr/bin/protected' exists and is executable)" in msg.text


def test_on_error_failed_to_start_windows_no_hint(proc, monkeypatch, message_mock):
    """O02: FailedToStart error on Windows does NOT show the hint."""
    # Mock platform to be Windows
    monkeypatch.setattr(utils, 'is_windows', True)
    
    # Mock the process to have FailedToStart error with specific error string
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "The system cannot find the file specified")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.FailedToStart)
    
    # Set the command that would have been used
    proc.cmd = "nonexistent.exe"
    
    # Trigger the error
    proc._on_error(QProcess.FailedToStart)
    
    # Check the message content - should NOT contain the hint
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'nonexistent.exe' failed to start: The system cannot find the file specified" in msg.text
    assert "(Hint:" not in msg.text


def test_on_error_crashed(proc, monkeypatch, message_mock):
    """O01: Crashed error code is handled with appropriate message."""
    # Mock the process to have Crashed error
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Process crashed")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.Crashed)
    
    # Set the command that would have been used
    proc.cmd = "crashing_command"
    
    # Trigger the error
    proc._on_error(QProcess.Crashed)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'crashing_command' crashed:" in msg.text


def test_on_error_timedout(proc, monkeypatch, message_mock):
    """O01: Timedout error code is handled with appropriate message."""
    # Mock the process to have Timedout error
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Operation timed out")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.Timedout)
    
    # Set the command that would have been used
    proc.cmd = "slow_command"
    
    # Trigger the error
    proc._on_error(QProcess.Timedout)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'slow_command' timed out:" in msg.text


def test_on_error_write_error(proc, monkeypatch, message_mock):
    """O01: WriteError error code is handled with appropriate message."""
    # Mock the process to have WriteError error
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Write failed")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.WriteError)
    
    # Set the command that would have been used
    proc.cmd = "write_command"
    
    # Trigger the error
    proc._on_error(QProcess.WriteError)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'write_command' write error:" in msg.text


def test_on_error_read_error(proc, monkeypatch, message_mock):
    """O01: ReadError error code is handled with appropriate message."""
    # Mock the process to have ReadError error
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Read failed")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.ReadError)
    
    # Set the command that would have been used
    proc.cmd = "read_command"
    
    # Trigger the error
    proc._on_error(QProcess.ReadError)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'read_command' read error:" in msg.text


def test_on_error_other_error_codes_not_handled(proc, monkeypatch, message_mock):
    """O01: Other error codes are handled with appropriate message."""
    # Mock the process to have UnknownError error (not in the list but should still be handled)
    mock_proc = proc._proc
    monkeypatch.setattr(mock_proc, 'errorString', lambda: "Unknown error occurred")
    monkeypatch.setattr(mock_proc, 'error', lambda: QProcess.UnknownError)
    
    # Set the command that would have been used
    proc.cmd = "unknown_command"
    
    # Trigger the error
    proc._on_error(QProcess.UnknownError)
    
    # Check the message content
    assert len(message_mock.messages) == 1
    msg = message_mock.messages[0]
    assert msg.level == 'error'
    assert "Testprocess 'unknown_command' unknown error:" in msg.text
