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

"""Tests for qutebrowser.misc.guiprocess obligation requirements."""

import signal
import sys
from unittest import mock

import pytest
from qutebrowser.qt.core import QProcess

from qutebrowser.misc import guiprocess
from qutebrowser.utils import message


@pytest.fixture
def proc(qtbot, caplog):
    """A fixture providing a GUIProcess and cleaning it up after the test."""
    p = guiprocess.GUIProcess('testprocess')
    yield p
    # Clean up the process if still running
    if hasattr(p, '_proc') and p._proc and not p._proc.isNull():
        if p._proc.state() != QProcess.ProcessState.NotRunning:
            p._proc.terminate()
            p._proc.waitForFinished(100)


@pytest.fixture
def fake_proc(monkeypatch, stubs):
    """A fixture providing a GUIProcess with a mocked QProcess."""
    p = guiprocess.GUIProcess('testprocess')
    monkeypatch.setattr(p, '_proc', stubs.FakeProcess())
    return p


class TestObligateM4:

    def test_was_sigterm_method_exists(self):
        """O01: ProcessOutcome should have was_sigterm method."""
        # Import ProcessOutcome inside the test to avoid import errors
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome instance
        outcome = ProcessOutcome(what="test")
        
        # Check that was_sigterm method exists
        assert hasattr(outcome, 'was_sigterm')
        assert callable(getattr(outcome, 'was_sigterm'))

    def test_was_sigterm_returns_false_for_normal_exit(self):
        """O01: was_sigterm should return False for normal exit."""
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.NormalExit, code=0)
        assert not outcome.was_sigterm()

    def test_was_sigterm_returns_false_for_crash_exit_with_non_sigterm(self):
        """O01: was_sigterm should return False for crash exit with non-SIGTERM."""
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGKILL)
        assert not outcome.was_sigterm()

    def test_was_sigterm_returns_true_for_crash_exit_with_sigterm(self):
        """O01: was_sigterm should return True for crash exit with SIGTERM."""
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        assert outcome.was_sigterm()

    def test_verbose_message_structure_on_success(self, proc, caplog):
        """O02: GUIProcess should display message with structure '{outcome} See :process {pid} for details.' when verbose enabled and successful."""
        from qutebrowser.qt.core import QProcess
        
        # Set up verbose mode
        proc.verbose = True
        
        # Mock the _on_finished method to control the outcome
        with mock.patch.object(proc, '_on_finished') as mock_finished:
            # Simulate successful exit
            proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
            proc.outcome.running = False
            proc.outcome.status = QProcess.ExitStatus.NormalExit
            proc.outcome.code = 0
            proc.pid = 1234
            
            # Call _on_finished with successful exit
            proc._on_finished(0, QProcess.ExitStatus.NormalExit)
            
            # Check that message.info was called with expected format
            # We need to check the actual message calls made
            # Since we can't easily capture message.info calls in this context,
            # we'll use a different approach: mock message.info and verify call
            
        # Reset and use proper mocking
        proc.verbose = True
        proc.pid = 1234
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.NormalExit
        proc.outcome.code = 0
        
        with mock.patch('qutebrowser.utils.message.info') as mock_info:
            proc._on_finished(0, QProcess.ExitStatus.NormalExit)
            # For successful exit, it should call message.info with the outcome string
            # The requirement says: "{self.outcome} See :process {self.pid} for details."
            # But looking at the current code, for successful exit it only calls message.info(str(self.outcome))
            # So we need to verify the new behavior - the requirement states it should include the full structure
            # when verbose is enabled
            
            # Check if message.info was called with the expected pattern
            assert mock_info.called
            # Get the first call's argument
            if mock_info.call_args_list:
                call_arg = mock_info.call_args_list[0][0][0]
                # For successful exit, the outcome string should be "Testprocess exited successfully."
                # and then the full message should be that plus " See :process 1234 for details."
                expected_part = "See :process 1234 for details."
                assert expected_part in call_arg

    def test_verbose_message_structure_on_failure(self, proc, caplog):
        """O02: GUIProcess should display message with structure '{outcome} See :process {pid} for details.' when verbose enabled and unsuccessful."""
        from qutebrowser.qt.core import QProcess
        
        proc.verbose = True
        proc.pid = 5678
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.NormalExit
        proc.outcome.code = 1
        
        with mock.patch('qutebrowser.utils.message.error') as mock_error:
            proc._on_finished(1, QProcess.ExitStatus.NormalExit)
            
            # Check if message.error was called with the expected pattern
            assert mock_error.called
            if mock_error.call_args_list:
                call_arg = mock_error.call_args_list[0][0][0]
                expected_part = "See :process 5678 for details."
                assert expected_part in call_arg

    def test_verbose_message_structure_on_sigterm(self, proc, caplog):
        """O02: GUIProcess should display message with structure '{outcome} See :process {pid} for details.' when verbose enabled and terminated with SIGTERM."""
        from qutebrowser.qt.core import QProcess
        
        proc.verbose = True
        proc.pid = 9012
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        
        with mock.patch('qutebrowser.utils.message.error') as mock_error:
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            # Check if message.error was called with the expected pattern
            assert mock_error.called
            if mock_error.call_args_list:
                call_arg = mock_error.call_args_list[0][0][0]
                expected_part = "See :process 9012 for details."
                assert expected_part in call_arg

    def test_process_state_set_to_terminated_on_sigterm(self, proc):
        """O03: GUIProcess should set process state to 'terminated' when finishes with SIGTERM."""
        from qutebrowser.qt.core import QProcess
        
        proc.pid = 3456
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        
        # Before _on_finished, state should not be 'terminated'
        assert not hasattr(proc, 'state') or proc.state != 'terminated'
        
        # Call _on_finished with SIGTERM
        proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
        
        # Check that state is set to 'terminated'
        # Looking at the requirement, it says "set the process state to 'terminated'"
        # The current code doesn't have a 'state' attribute, so this is a new requirement
        # We need to check if the outcome's state_str returns 'terminated' or if there's a state attribute
        
        # Based on the requirement O03, the process state should be 'terminated'
        # Let's check if the outcome has been updated appropriately
        # The requirement doesn't specify where the state is stored, but given the context,
        # it's likely that the outcome's state_str should return 'terminated' for SIGTERM
        
        # However, looking at the current ProcessOutcome.state_str method, it doesn't handle SIGTERM specially
        # So the test should verify that after the change, the state is 'terminated'
        
        # Since we're testing the obligation, we check that the outcome's state_str returns 'terminated'
        # or that there's a state attribute set to 'terminated'
        
        # The requirement says "set the process state to 'terminated'", so let's check for a state attribute
        assert hasattr(proc, 'state')
        assert proc.state == 'terminated'

    def test_no_error_message_on_sigterm_without_verbose(self, proc, caplog):
        """O02: No error message should be displayed when process is killed with SIGTERM unless verbose is enabled."""
        from qutebrowser.qt.core import QProcess
        
        # Set verbose to False
        proc.verbose = False
        proc.pid = 7890
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        
        # Mock message.error to catch if it's called
        with mock.patch('qutebrowser.utils.message.error') as mock_error:
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            # Verify that message.error was NOT called for SIGTERM when not verbose
            # The requirement says "no error message should be displayed anymore when a process is killed with SIGTERM"
            # unless started with --verbose
            assert not mock_error.called

    def test_sigterm_outcome_includes_signal_name(self, proc, caplog):
        """O02: When process is killed by signal, signal name should be displayed in message."""
        from qutebrowser.qt.core import QProcess
        
        proc.verbose = True
        proc.pid = 2468
        proc.outcome = guiprocess.ProcessOutcome(what="testprocess")
        proc.outcome.running = False
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        
        with mock.patch('qutebrowser.utils.message.error') as mock_error:
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            assert mock_error.called
            if mock_error.call_args_list:
                call_arg = mock_error.call_args_list[0][0][0]
                # The message should include "terminated with SIGTERM" or similar
                assert "SIGTERM" in call_arg or "terminated" in call_arg.lower()
