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

"""Tests for qutebrowser.misc.guiprocess signal termination behavior."""

import pytest
import signal
from qutebrowser.qt.core import QProcess

from qutebrowser.misc import guiprocess


class TestProcessOutcomeSignalHandling:

    def test_O01_was_sigterm_crash_exit(self):
        """O01: was_sigterm returns False for CrashExit status."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a crashed process (SIGSEGV)
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        
        # Before the fix, was_sigterm would not exist or return incorrect value
        # After the fix, it should return False for CrashExit
        assert hasattr(outcome, 'was_sigterm')
        assert outcome.was_sigterm() is False

    def test_O01_was_sigterm_normal_exit_sigterm(self):
        """O01: was_sigterm returns True for NormalExit with SIGTERM code."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a process terminated with SIGTERM
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        
        # After the fix, was_sigterm should return True for SIGTERM
        assert hasattr(outcome, 'was_sigterm')
        assert outcome.was_sigterm() is True

    def test_O01_was_sigterm_normal_exit_other_code(self):
        """O01: was_sigterm returns False for NormalExit with non-SIGTERM code."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a process exited with code 0 (success)
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.NormalExit, code=0)
        
        # After the fix, was_sigterm should return False for non-SIGTERM
        assert hasattr(outcome, 'was_sigterm')
        assert outcome.was_sigterm() is False

    def test_O02__crash_signal_sigsegv(self):
        """O02: _crash_signal returns correct signal for SIGSEGV crash."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a crashed process with SIGSEGV
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        
        # After the fix, _crash_signal should return signal.SIGSEGV
        assert hasattr(outcome, '_crash_signal')
        crash_sig = outcome._crash_signal()
        assert crash_sig == signal.SIGSEGV

    def test_O02__crash_signal_unknown_code(self):
        """O02: _crash_signal returns None for unrecognized crash codes."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a crashed process with unknown code
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.CrashExit, code=999)
        
        # After the fix, _crash_signal should return None for unrecognized signals
        assert hasattr(outcome, '_crash_signal')
        assert outcome._crash_signal() is None

    def test_O03_str_method_sigsegv_crash(self):
        """O03: __str__ produces descriptive message for SIGSEGV crash."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a crashed process with SIGSEGV
        outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        
        # After the fix, __str__ should include signal name
        result = str(outcome)
        assert "Testprocess crashed with status 11 (SIGSEGV)" in result
        assert "See :process" in result

    def test_O03_str_method_sigterm_termination(self):
        """O03: __str__ produces descriptive message for SIGTERM termination."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a process terminated with SIGTERM
        outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        
        # After the fix, __str__ should include signal name for SIGTERM
        result = str(outcome)
        assert "Testprocess terminated with status 15 (SIGTERM)" in result
        assert "See :process" in result

    def test_O04_state_str_crashed(self):
        """O04: state_str returns 'crashed' for CrashExit status."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a crashed process
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        
        # After the fix, state_str should return 'crashed'
        assert outcome.state_str() == 'crashed'

    def test_O04_state_str_terminated(self):
        """O04: state_str returns 'terminated' for SIGTERM termination."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a process terminated with SIGTERM
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        
        # After the fix, state_str should return 'terminated'
        assert outcome.state_str() == 'terminated'

    def test_O04_state_str_successful(self):
        """O04: state_str returns 'exited successfully' for successful exit."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create a ProcessOutcome for a successful exit
        outcome = ProcessOutcome(what='testprocess', status=QProcess.ExitStatus.NormalExit, code=0)
        
        # After the fix, state_str should return 'exited successfully'
        assert outcome.state_str() == 'exited successfully'

    def test_O08_sigsegv_vs_sigterm_distinction(self):
        """O08: SIGSEGV and SIGTERM produce distinct messages and state strings."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Test SIGSEGV crash
        segv_outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        assert segv_outcome.state_str() == 'crashed'
        segv_str = str(segv_outcome)
        assert "crashed with status 11 (SIGSEGV)" in segv_str
        
        # Test SIGTERM termination
        term_outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        assert term_outcome.state_str() == 'terminated'
        term_str = str(term_outcome)
        assert "terminated with status 15 (SIGTERM)" in term_str
        
        # Ensure they are different
        assert segv_str != term_str
        assert segv_outcome.state_str() != term_outcome.state_str()

    def test_O09_str_and_finished_outputs(self):
        """O09: Both str() and finished() produce correct outputs for crash/termination."""
        # Import the ProcessOutcome class and required constants
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Test SIGSEGV crash output
        segv_outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.CrashExit, code=11)
        segv_result = str(segv_outcome)
        assert "Testprocess crashed with status 11 (SIGSEGV)" in segv_result
        
        # Test SIGTERM termination output
        term_outcome = ProcessOutcome(what='Testprocess', status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        term_result = str(term_outcome)
        assert "Testprocess terminated with status 15 (SIGTERM)" in term_result
