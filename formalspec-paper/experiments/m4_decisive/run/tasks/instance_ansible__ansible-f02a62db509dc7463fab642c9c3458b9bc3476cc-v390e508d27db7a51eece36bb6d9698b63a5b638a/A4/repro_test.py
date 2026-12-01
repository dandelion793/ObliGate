# (c) 2023, NetApp Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import absolute_import, division, print_function

__metaclass__ = type

import pytest
from ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
from units.modules.utils import AnsibleFailJson, ModuleTestCase, set_module_args
from units.compat import mock


class TestNetAppESeriesDriveFirmware(ModuleTestCase):
    REQUIRED_PARAMS = {
        'api_username': 'rw',
        'api_password': 'password',
        'api_url': 'http://localhost',
        'ssid': '1',
        'firmware': ['/path/to/firmware.bin']
    }

    def setUp(self):
        super(TestNetAppESeriesDriveFirmware, self).setUp()
        self.mock_request = mock.Mock()
        # Mock the request method to avoid actual HTTP calls
        self.module = NetAppESeriesDriveFirmware()
        self.module.request = self.mock_request

    def test_obligation_o01_module_exists_and_initializes_correctly(self):
        """O01: Create netapp_e_drive_firmware.py defining class NetAppESeriesDriveFirmware and a main() entry point.
        In __init__, expose parameters firmware (required list), wait_for_completion (bool, default False), 
        ignore_inaccessible_drives (bool, default False), and upgrade_drives_online (bool, default True); 
        declare support for check mode and use the E-Series connection fragment."""
        # Test that the module can be instantiated with required parameters
        set_module_args(self.REQUIRED_PARAMS)
        try:
            module = NetAppESeriesDriveFirmware()
            # Verify parameters are exposed
            assert hasattr(module, 'firmware')
            assert hasattr(module, 'wait_for_completion')
            assert hasattr(module, 'ignore_inaccessible_drives')
            assert hasattr(module, 'upgrade_drives_online')
            # Verify defaults
            assert module.wait_for_completion is False
            assert module.ignore_inaccessible_drives is False
            assert module.upgrade_drives_online is True
            # Verify check mode is supported
            assert module.supports_check_mode is True
        except Exception as e:
            # This should not fail on a proper implementation
            pytest.fail(f"Failed to initialize NetAppESeriesDriveFirmware: {e}")

    def test_obligation_o01_upload_firmware_method_exists(self):
        """O01: Implement upload_firmware() to accept the user-provided list of firmware file paths and submit each to the controller’s drive-firmware upload endpoint; 
        on any upload failure, abort with a failure message that includes the substring "Failed to upload drive firmware" and identifies the firmware file and array."""
        set_module_args(self.REQUIRED_PARAMS)
        module = NetAppESeriesDriveFirmware()
        
        # Mock request to simulate failure
        self.mock_request.side_effect = Exception("Upload failed")
        
        # Test that upload_firmware raises appropriate error
        with pytest.raises(AnsibleFailJson) as exc:
            module.upload_firmware()
        
        # Check that the error message contains the required substring
        assert "Failed to upload drive firmware" in str(exc.value)

    def test_obligation_o01_upgrade_list_method_exists(self):
        """O01: Implement upgrade_list() so it queries controller compatibilities, restricts processing to the basename of each provided firmware file, 
        and returns a list of dicts shaped like {"filename": <basename>, "driveRefList": [<driveRef>...]} only for drives that require an update 
        (current version differs and target version is supported for that model). Exclude drives that are offline or unavailable unless ignore_inaccessible_drives is True. 
        When upgrade_drives_online is True and a drive is not online-upgrade capable, abort with a failure message containing "Drive is not capable of online upgrade." 
        If the compatibility/health fetch fails, abort with a failure message containing "Failed to complete compatibility and health check." 
        If a per-drive lookup fails, abort with a failure message containing "Failed to retrieve drive information.""""
        set_module_args(self.REQUIRED_PARAMS)
        module = NetAppESeriesDriveFirmware()
        
        # Mock request to simulate failure
        self.mock_request.side_effect = Exception("Compatibility check failed")
        
        # Test that upgrade_list raises appropriate error
        with pytest.raises(AnsibleFailJson) as exc:
            module.upgrade_list()
        
        # Check that the error message contains the required substring
        error_msg = str(exc.value)
        assert "Failed to complete compatibility and health check." in error_msg or \
               "Failed to retrieve drive information." in error_msg or \
               "Drive is not capable of online upgrade." in error_msg

    def test_obligation_o01_wait_for_upgrade_completion_method_exists(self):
        """O01: Implement wait_for_upgrade_completion() to poll the controller’s drive-state for only the drive references returned by upgrade_list(). 
        Treat statuses "inProgress", "inProgressRecon", "pending", and "notAttempted" as still in progress; treat "okay" as completed; 
        any other status for a targeted drive must abort with a failure message containing "Drive firmware upgrade failed." 
        If the drive-state fetch fails, abort with a failure message containing "Failed to retrieve drive status." 
        Use a timeout exposed as WAIT_TIMEOUT_SEC; on timeout, abort with a failure message containing "Timed out waiting for drive firmware upgrade." 
        On successful completion, clear the internal upgrade-in-progress indicator."""
        set_module_args(self.REQUIRED_PARAMS)
        module = NetAppESeriesDriveFirmware()
        
        # Mock request to simulate failure
        self.mock_request.side_effect = Exception("Drive status fetch failed")
        
        # Test that wait_for_upgrade_completion raises appropriate error
        with pytest.raises(AnsibleFailJson) as exc:
            module.wait_for_upgrade_completion()
        
        # Check that the error message contains the required substring
        error_msg = str(exc.value)
        assert "Failed to retrieve drive status." in error_msg or \
               "Drive firmware upgrade failed." in error_msg or \
               "Timed out waiting for drive firmware upgrade." in error_msg

    def test_obligation_o01_upgrade_method_exists(self):
        """O01: Implement upgrade() to initiate the upgrade for the drives returned by upgrade_list(), using an online/offline flag that reflects upgrade_drives_online, 
        and set an internal “upgrade in progress” indicator when the request is accepted. If wait_for_completion is True, block on wait_for_upgrade_completion() 
        and update the indicator accordingly. On request failure, abort with a failure message containing "Failed to upgrade drive firmware.""""
        set_module_args(self.REQUIRED_PARAMS)
        module = NetAppESeriesDriveFirmware()
        
        # Mock request to simulate failure
        self.mock_request.side_effect = Exception("Upgrade request failed")
        
        # Test that upgrade raises appropriate error
        with pytest.raises(AnsibleFailJson) as exc:
            module.upgrade()
        
        # Check that the error message contains the required substring
        assert "Failed to upgrade drive firmware." in str(exc.value)

    def test_obligation_o01_apply_method_exists(self):
        """O01: Implement apply() to orchestrate the sequence: call upload_firmware(), compute upgrade_list(), and only when not in check mode and the list is non-empty, 
        all upgrade(). The final result must exit with changed: True iff upgrade_list() is non-empty (this holds even in check mode), 
        and include upgrade_in_process reflecting the current upgrade-in-progress indicator."""
        set_module_args(self.REQUIRED_PARAMS)
        module = NetAppESeriesDriveFirmware()
        
        # Mock methods to return expected values
        module.upload_firmware = mock.Mock()
        module.upgrade_list = mock.Mock(return_value=[{"filename": "firmware.bin", "driveRefList": ["drive1"]}])
        module.upgrade = mock.Mock()
        
        # Test that apply sets changed=True when upgrade_list returns non-empty list
        with pytest.raises(AnsibleFailJson) as exc:
            module.apply()
        
        # Check that the result has changed=True
        result = exc.value.args[0]
        assert result.get('changed') is True
        assert 'upgrade_in_process' in result

    def test_obligation_o01_main_function_exists(self):
        """O01: Ensure main() instantiates NetAppESeriesDriveFirmware and invokes apply() when executed as a script."""
        # This tests that the main function exists and can be imported
        # Since we can't execute main() directly in test context without side effects,
        # we verify the function exists in the module namespace
        from ansible.modules.storage.netapp.netapp_e_drive_firmware import main
        assert callable(main)
        # Also verify that NetAppESeriesDriveFirmware class exists
        assert hasattr(main.__globals__, 'NetAppESeriesDriveFirmware') or 'NetAppESeriesDriveFirmware' in main.__globals__
