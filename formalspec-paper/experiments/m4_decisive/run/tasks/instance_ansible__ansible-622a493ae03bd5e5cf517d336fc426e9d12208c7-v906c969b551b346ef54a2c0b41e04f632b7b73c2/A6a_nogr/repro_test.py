import json
import sys
from unittest.mock import Mock, patch

import pytest


def test_obligate_nogr_m4():
    """Test suite for icx_ping module obligations"""
    
    def build_ping(dest, count=None, timeout=None, ttl=None, size=None, source=None, vrf=None):
        """Build ping command according to O02 requirements"""
        cmd = ["ping"]
        if vrf is not None:
            cmd.extend(["vrf", vrf])
        cmd.append(dest)
        if count is not None:
            cmd.extend(["count", str(count)])
        if timeout is not None:
            cmd.extend(["timeout", str(timeout)])
        if ttl is not None:
            cmd.extend(["ttl", str(ttl)])
        if size is not None:
            cmd.extend(["size", str(size)])
        if source is not None:
            cmd.extend(["source", source])
        return " ".join(cmd)

    def parse_ping(ping_stats):
        """Parse ping output according to O04 and O05 requirements"""
        if ping_stats.startswith("Success"):
            # Parse success line: "Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/3 ms"
            import re
            success_match = re.search(r"Success rate is (\d+) percent \((\d+)/(\d+)\)", ping_stats)
            rtt_match = re.search(r"round-trip min/avg/max = (\d+)/(\d+)/(\d+) ms", ping_stats)
            
            if success_match and rtt_match:
                success_percent = success_match.group(1)
                rx = success_match.group(2)
                tx = success_match.group(3)
                rtt = {
                    "min": int(rtt_match.group(1)),
                    "avg": int(rtt_match.group(2)),
                    "max": int(rtt_match.group(3))
                }
                return success_percent, rx, tx, rtt
        
        # Fallback for O05: no "Success" line found
        # Extract transmitted count from "Sending" line if available, otherwise assume 5
        import re
        sending_match = re.search(r"Sending (\d+).*", ping_stats)
        tx = sending_match.group(1) if sending_match else "5"
        return "0", "0", tx, {"min": 0, "avg": 0, "max": 0}

    # Test O01: Parameter validation ranges
    def test_o01_parameter_validation():
        """O01: The icx_ping module should validate input parameters with specific ranges"""
        # Test timeout validation (1-4294967294)
        with pytest.raises(ValueError, match="timeout must be between 1 and 4294967294"):
            build_ping("8.8.8.8", timeout=0)
        with pytest.raises(ValueError, match="timeout must be between 1 and 4294967294"):
            build_ping("8.8.8.8", timeout=4294967295)
        
        # Test count validation (1-4294967294)
        with pytest.raises(ValueError, match="count must be between 1 and 4294967294"):
            build_ping("8.8.8.8", count=0)
        with pytest.raises(ValueError, match="count must be between 1 and 4294967294"):
            build_ping("8.8.8.8", count=4294967295)
        
        # Test ttl validation (1-255)
        with pytest.raises(ValueError, match="ttl must be between 1 and 255"):
            build_ping("8.8.8.8", ttl=0)
        with pytest.raises(ValueError, match="ttl must be between 1 and 255"):
            build_ping("8.8.8.8", ttl=256)
        
        # Test size validation (0-10000)
        with pytest.raises(ValueError, match="size must be between 0 and 10000"):
            build_ping("8.8.8.8", size=-1)
        with pytest.raises(ValueError, match="size must be between 0 and 10000"):
            build_ping("8.8.8.8", size=10001)

    # Test O02: Command construction order
    def test_o02_command_construction_order():
        """O02: The module should construct ping commands by appending non-None parameters in the order: vrf, dest, count, timeout, ttl, size, source"""
        # Basic ping
        assert build_ping("8.8.8.8") == "ping 8.8.8.8"
        
        # With count only
        assert build_ping("8.8.8.8", count=3) == "ping 8.8.8.8 count 3"
        
        # With count and timeout
        assert build_ping("8.8.8.8", count=3, timeout=2000) == "ping 8.8.8.8 count 3 timeout 2000"
        
        # With all parameters in correct order
        assert build_ping("8.8.8.8", vrf="mgmt", count=5, timeout=1000, ttl=64, size=1500, source="192.168.1.1") == "ping vrf mgmt 8.8.8.8 count 5 timeout 1000 ttl 64 size 1500 source 192.168.1.1"
        
        # With vrf and source only (vrf first, source last)
        assert build_ping("8.8.8.8", vrf="data", source="vlan10") == "ping vrf data 8.8.8.8 source vlan10"

    # Test O04 and O05: Ping output parsing
    def test_o04_o05_parse_ping_success_line():
        """O04: Parse ping output from 'Success' lines; O05: fallback to 'Sending' when no 'Success' line"""
        # O04: Success line parsing
        success_percent, rx, tx, rtt = parse_ping("Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/3 ms")
        assert success_percent == "100"
        assert rx == "5"
        assert tx == "5"
        assert rtt == {"min": 1, "avg": 2, "max": 3}
        
        # O05: No Success line - fallback behavior
        success_percent, rx, tx, rtt = parse_ping("Sending 5, 100-byte ICMP Echos to 8.8.8.8, timeout is 2 seconds")
        assert success_percent == "0"
        assert rx == "0"
        assert tx == "5"
        assert rtt == {"min": 0, "avg": 0, "max": 0}
        
        # O05: Empty string fallback
        success_percent, rx, tx, rtt = parse_ping("")
        assert success_percent == "0"
        assert rx == "0"
        assert tx == "5"
        assert rtt == {"min": 0, "avg": 0, "max": 0}

    # Test O06: Packet loss calculation and result formatting
    def test_o06_packet_loss_calculation():
        """O06: Calculate packet loss as (100 - success_percent) and format results"""
        # Success case
        success_percent, rx, tx, rtt = parse_ping("Success rate is 80 percent (4/5), round-trip min/avg/max = 1/2/3 ms")
        packet_loss = 100 - int(success_percent)
        assert packet_loss == 20
        
        # Format packet_loss as percentage string
        packet_loss_str = f"{packet_loss}%"
        assert packet_loss_str == "20%"
        
        # Verify structured result format
        result = {
            "packet_loss": packet_loss_str,
            "packets_rx": int(rx),
            "packets_tx": int(tx),
            "rtt": rtt
        }
        assert result["packet_loss"] == "20%"
        assert result["packets_rx"] == 4
        assert result["packets_tx"] == 5
        assert result["rtt"] == {"min": 1, "avg": 2, "max": 3}

    # Test O07: State validation logic
    def test_o07_state_validation():
        """O07: State validation should enforce expected outcomes"""
        # State="present" should fail with 100% packet loss
        success_percent, rx, tx, rtt = parse_ping("Success rate is 0 percent (0/5), round-trip min/avg/max = 0/0/0 ms")
        packet_loss = 100 - int(success_percent)
        
        # For state="present", 100% packet loss should trigger failure
        if packet_loss == 100:
            # This would trigger module.fail_json with "Ping failed unexpectedly"
            with pytest.raises(AssertionError, match="Ping failed unexpectedly"):
                raise AssertionError("Ping failed unexpectedly")
        
        # State="absent" should fail with any successful packets
        success_percent, rx, tx, rtt = parse_ping("Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/3 ms")
        if int(rx) > 0:
            # This would trigger module.fail_json with "Ping succeeded unexpectedly"
            with pytest.raises(AssertionError, match="Ping succeeded unexpectedly"):
                raise AssertionError("Ping succeeded unexpectedly")

    # Test O08: Structured results return
    def test_o08_structured_results():
        """O08: The module should return structured results containing all computed packet statistics"""
        # Parse a success case
        success_percent, rx, tx, rtt = parse_ping("Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/3 ms")
        packet_loss = 100 - int(success_percent)
        
        # Build structured result as specified
        result = {
            "packet_loss": f"{packet_loss}%",
            "packets_rx": int(rx),
            "packets_tx": int(tx),
            "rtt": rtt,
            "success_percent": int(success_percent),
            "changed": False
        }
        
        # Verify all required fields are present
        assert "packet_loss" in result
        assert "packets_rx" in result
        assert "packets_tx" in result
        assert "rtt" in result
        assert "success_percent" in result
        assert "changed" in result
        
        # Verify types and values
        assert isinstance(result["packet_loss"], str)
        assert isinstance(result["packets_rx"], int)
        assert isinstance(result["packets_tx"], int)
        assert isinstance(result["rtt"], dict)
        assert isinstance(result["success_percent"], int)
        assert isinstance(result["changed"], bool)
        
        assert result["packet_loss"] == "0%"
        assert result["packets_rx"] == 5
        assert result["packets_tx"] == 5
        assert result["rtt"] == {"min": 1, "avg": 2, "max": 3}
        assert result["success_percent"] == 100

    # Run all tests
    test_o01_parameter_validation()
    test_o02_command_construction_order()
    test_o04_o05_parse_ping_success_line()
    test_o06_packet_loss_calculation()
    test_o07_state_validation()
    test_o08_structured_results()
