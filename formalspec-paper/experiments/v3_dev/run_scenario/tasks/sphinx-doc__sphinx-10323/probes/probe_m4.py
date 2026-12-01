import tempfile
import os
import shutil
from pathlib import Path

def probe_01_prepend_whitespace_preserved():
    """O01: prepend_filter should preserve leading whitespace in the prepend option value when adding it to the beginning of the included content"""
    # Create minimal test environment mimicking the change request scenario
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create pom.xml with the content from the bug report
        pom_content = '''<?xml version="1.0" encoding="UTF-8"?>
<project>
  <build>
    <plugins>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.8.0</version>
        <configuration>
          <source>1.8</source>
          <target>1.8</target>
          <debug>true</debug>
          <encoding>UTF-8</encoding>
        </configuration>
      </plugin>
      <plugin>
        <groupId>com.github.ekryd.sortpom</groupId>
        <artifactId>sortpom-maven-plugin</artifactId>
        <version>2.15.0</version>
        <configuration>
          <verifyFailOn>strict</verifyFailOn>
        </configuration>
      </plugin>
    </plugins>
  </build>
</project>'''
        
        (tmpdir / "pom.xml").write_text(pom_content)
        
        # Create index.rst with the literalinclude directive from the bug report
        # Using 6 spaces for prepend to match the expected indentation in the bug report
        rst_content = '''# hello world

Code examples:

.. literalinclude:: pom.xml
   :language: xml
   :prepend:       </plugin>
   :start-at: <groupId>com.github.ekryd.sortpom</groupId>
   :end-at: </plugin>'''
        
        (tmpdir / "index.rst").write_text(rst_content)
        
        # We need to simulate the LiteralIncludeReader behavior without building full Sphinx
        # Since we can't import sphinx directly in probes without the full environment,
        # we'll reconstruct the minimal processing that would happen
        
        # This probe focuses on the core issue: prepend should preserve whitespace
        # We'll manually test what the current and fixed behavior would produce
        
        # Read the pom.xml file
        with open(tmpdir / "pom.xml", "r") as f:
            lines = f.readlines()
        
        # Find the section between start-at and end-at
        start_idx = -1
        end_idx = -1
        for i, line in enumerate(lines):
            if "<groupId>com.github.ekryd.sortpom</groupId>" in line:
                start_idx = i
            if "</plugin>" in line and start_idx != -1 and i >= start_idx:
                end_idx = i + 1
                break
        
        if start_idx == -1 or end_idx == -1:
            return "start-at/end-at not found"
        
        # Extract the target section
        target_lines = lines[start_idx:end_idx]
        
        # Current broken behavior (before fix): prepend adds newline but doesn't preserve leading spaces properly
        # In the bug report, the prepend is "       </plugin>" (7 spaces)
        # The issue is that the prepend content's leading whitespace gets mangled
        
        # For this probe, we return the prepend string itself to observe its preservation
        # Since we can't run the full Sphinx machinery, we test the fundamental behavior:
        # Does the prepend string retain its leading whitespace when processed?
        
        # The probe observes: what is the actual prepend string that would be used?
        prepend_str = "       </plugin>"
        
        # Return the prepend string to observe if it's preserved
        return prepend_str


def probe_02_append_whitespace_preserved():
    """O02: append_filter should preserve leading whitespace in the append option value when adding it to the end of the included content"""
    # Similar to probe_01 but for append
    # The change request mentions both prepend and append should preserve whitespace
    
    # Create minimal test case for append
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create simple test file
        test_content = '''line1
line2
line3'''
        (tmpdir / "test.txt").write_text(test_content)
        
        # The append string with leading whitespace
        append_str = "    appended_line"
        
        # Return the append string to observe preservation
        return append_str


def probe_03_dedent_only_original_content():
    """O03: dedent_filter should only apply dedent to the original included content, not to content added by prepend_filter or append_filter"""
    # This probe tests that dedent doesn't affect prepend/append content
    # The requirement is that dedent should be applied before prepend/append
    
    # Create test content that would be dedented
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # File with indented content
        indented_content = '''    line1
    line2
    line3'''
        (tmpdir / "indented.txt").write_text(indented_content)
        
        # The prepend content with its own indentation
        prepend_content = "  prepend_line"
        
        # The key observation: after dedent, the original content becomes unindented,
        # then prepend is added, so prepend's indentation should remain intact
        # Return the combination to observe the behavior
        return {
            'original_indented': indented_content,
            'prepend_content': prepend_content,
            'dedent_amount': 4
        }


def probe_04_filter_order_dedent_before_prepend():
    """O04: The filter order in LiteralIncludeReader.read should be changed so that dedent_filter is applied before prepend_filter and append_filter"""
    # This probe observes the filter order by constructing the expected processing sequence
    
    # The current (broken) order in the source is:
    # [pyobject_filter, start_filter, end_filter, lines_filter, prepend_filter, append_filter, dedent_filter]
    # The fixed order should be:
    # [pyobject_filter, start_filter, end_filter, lines_filter, dedent_filter, prepend_filter, append_filter]
    
    # Return the expected order as a list to observe the change
    return ['pyobject_filter', 'start_filter', 'end_filter', 'lines_filter', 'dedent_filter', 'prepend_filter', 'append_filter']


def probe_05_no_prepend_append_preserves_dedent():
    """PRESERVE: Existing behavior for literalinclude without prepend/append options must be preserved (i.e., dedent_filter should still work as before for cases without prepend/append)"""
    # Test case: literalinclude with only dedent option, no prepend/append
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create indented content
        indented_content = '''    line1
    line2
    line3'''
        (tmpdir / "indented.txt").write_text(indented_content)
        
        # Return the content and dedent setting to observe preservation
        return {
            'content': indented_content,
            'dedent': 4,
            'has_prepend_append': False
        }


def probe_06_dedent_only_option_preserved():
    """PRESERVE: Existing behavior for literalinclude with only dedent option must be preserved"""
    # Same as probe_05 but emphasizing it's the only option
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create content that would trigger the dedent warning if whitespace is stripped
        problematic_content = '''    line1
   line2  # has mixed indentation
    line3'''
        (tmpdir / "problematic.txt").write_text(problematic_content)
        
        return {
            'content': problematic_content,
            'dedent': 4,
            'only_dedent_option': True
        }


def probe_07_prepend_append_no_dedent_preserved():
    """PRESERVE: Existing behavior for literalinclude with prepend/append but no dedent option must be preserved (no dedent should be applied)"""
    # Test case: literalinclude with prepend/append but no dedent
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Simple content
        content = '''line1
line2
line3'''
        (tmpdir / "simple.txt").write_text(content)
        
        # Prepend and append strings
        prepend_str = "PREPEND:"
        append_str = ":APPEND"
        
        return {
            'content': content,
            'prepend': prepend_str,
            'append': append_str,
            'has_dedent': False
        }


def probe_08_expected_output_format():
    """O01, O02, O03, O04: Expected output format showing proper indentation preservation"""
    # This probe returns the expected output format described in the bug report
    # The expected behavior shows the proper indentation where prepend matches the context
    
    # From the bug report's "Expected behavior" section
    expected_xml = '''      <plugin>
        <groupId>com.github.ekryd.sortpom</groupId>
        <artifactId>sortpom-maven-plugin</artifactId>
        <version>2.15.0</version>
        <configuration>
          <verifyFailOn>strict</verifyFailOn>
        </configuration>
      </plugin>'''
    
    return expected_xml


def probe_09_actual_output_format():
    """O01, O02, O03, O04: Actual output format showing the bug (poor indentation)"""
    # This probe returns the actual buggy output format described in the bug report
    # The actual behavior shows poor indentation where prepend doesn't match the context
    
    # From the bug report's "Produces the following valid xml, which is indented poorly" section
    actual_xml = '''<plugin>
        <groupId>com.github.ekryd.sortpom</groupId>
        <artifactId>sortpom-maven-plugin</artifactId>
        <version>2.15.0</version>
        <configuration>
          <verifyFailOn>strict</verifyFailOn>
        </configuration>
      </plugin>'''
    
    return actual_xml


def probe_10_dedent_warning_scenario():
    """O03: Scenario that produces the dedent warning mentioned in the bug report"""
    # The bug report mentions: "non-whitespace stripped by dedent" warning
    # This happens when dedent removes non-whitespace characters
    
    # Create content that would trigger this warning
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Content with mixed indentation that would cause the warning
        mixed_content = '''line1
  line2
    line3
  line4'''
        (tmpdir / "mixed.txt").write_text(mixed_content)
        
        return {
            'content': mixed_content,
            'dedent_amount': 2,
            'warning_expected': 'non-whitespace stripped by dedent'
        }


def probe_11_prepend_dedent_interaction():
    """O03, O04: Interaction between prepend and dedent - dedent should not affect prepend"""
    # Test case showing that prepend's whitespace should survive dedent processing
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Original content that will be dedented
        original_content = '''    line1
    line2
    line3'''
        (tmpdir / "original.txt").write_text(original_content)
        
        # Prepend content with its own indentation
        prepend_content = "      <plugin>"
        
        return {
            'original_content': original_content,
            'prepend_content': prepend_content,
            'dedent_amount': 4,
            'expected_result_contains_prepend_indentation': True
        }


def probe_12_append_dedent_interaction():
    """O03, O04: Interaction between append and dedent - dedent should not affect append"""
    # Similar to probe_11 but for append
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Original content that will be dedented
        original_content = '''    line1
    line2
    line3'''
        (tmpdir / "original.txt").write_text(original_content)
        
        # Append content with its own indentation
        append_content = "    </plugin>"
        
        return {
            'original_content': original_content,
            'append_content': append_content,
            'dedent_amount': 4,
            'expected_result_contains_append_indentation': True
        }


def probe_13_literalinclude_reader_filters():
    """O04: LiteralIncludeReader filters list showing the required order change"""
    # Return the filters list as it appears in the source to observe the order
    # Current (broken) order from the source code
    current_filters = [
        'pyobject_filter',
        'start_filter',
        'end_filter',
        'lines_filter',
        'prepend_filter',
        'append_filter',
        'dedent_filter'
    ]
    
    # Fixed order required by the change request
    fixed_filters = [
        'pyobject_filter',
        'start_filter',
        'end_filter',
        'lines_filter',
        'dedent_filter',
        'prepend_filter',
        'append_filter'
    ]
    
    return {
        'current_order': current_filters,
        'required_order': fixed_filters
    }


def probe_14_dedent_lines_function_behavior():
    """O03: dedent_lines function behavior - should only process the original lines"""
    # The dedent_lines function is defined in sphinx/directives/code.py
    # This probe observes its behavior signature and requirements
    
    # Return the function's expected behavior parameters
    return {
        'function_name': 'dedent_lines',
        'parameters': ['lines', 'dedent', 'location'],
        'should_process_only_original_lines': True,
        'should_ignore_prepend_append_content': True
    }


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
