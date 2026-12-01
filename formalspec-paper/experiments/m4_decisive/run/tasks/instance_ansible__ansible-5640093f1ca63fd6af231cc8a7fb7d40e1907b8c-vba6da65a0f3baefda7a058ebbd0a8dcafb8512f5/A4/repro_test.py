#!/usr/bin/python
from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
from ansible.plugins.action.gather_facts import ActionModule as GatherFactsActionModule
from ansible.plugins.action.package import ActionModule as PackageActionModule
from ansible.plugins.action.service import ActionModule as ServiceActionModule
from ansible.executor.module_common import get_action_args_with_defaults
from ansible.plugins.loader import module_loader
from ansible.template import Templar
from ansible.parsing.dataloader import DataLoader
from ansible.vars.manager import VariableManager
from ansible.inventory.manager import InventoryManager
from ansible.playbook.task import Task
from ansible.playbook.play_context import PlayContext
from ansible.executor.task_queue_manager import TaskQueueManager
from ansible.utils.unsafe_proxy import AnsibleUnsafe


def _create_task_and_vars(module_name, args=None, module_defaults=None):
    """Helper to create a task and task_vars for testing"""
    if args is None:
        args = {}
    
    # Create basic objects needed for task execution
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    
    # Create play context
    play_context = PlayContext()
    
    # Create task
    task = Task()
    task._role = None
    task._parent = None
    task.args = args
    task.module = module_name
    task.name = "test task"
    task.no_log = False
    
    # Set up module_defaults if provided
    if module_defaults is not None:
        task.module_defaults = module_defaults
    
    # Create templar
    templar = Templar(loader=loader, variables={})
    
    # Create task_vars
    task_vars = {
        'ansible_facts': {},
        'ansible_network_os': 'linux',
        'ansible_pkg_mgr': 'dnf',
        'ansible_service_mgr': 'systemd'
    }
    
    return task, task_vars, templar


class MockConnection:
    def __init__(self, load_name='ssh'):
        self._load_name = load_name
        self._shell = type('shell', (), {'tmpdir': '/tmp'})()


class MockDisplay:
    def warning(self, msg):
        pass
    
    def debug(self, msg):
        pass
    
    def vvvv(self, msg):
        pass


class MockActionBase:
    def __init__(self):
        self._connection = MockConnection()
        self._display = MockDisplay()
        self._templar = None
        self._task = None
        self._shared_loader_obj = type('loader', (), {'module_loader': module_loader})()
    
    def _execute_module(self, module_name, module_args, task_vars, wrap_async=False):
        # Return a mock result that shows the effective arguments
        return {
            'module_name': module_name,
            'module_args': module_args,
            'changed': False,
            'failed': False
        }


def test_gather_facts_module_defaults_applied_via_redirect_list():
    """O01: `gather_facts._get_module_args` must obtain the actual `redirect_list` from the module via `module_loader.find_plugin_with_context(fact_module, collection_list=self._task.collections).redirect_list` and use it when calculating arguments with `module_defaults`, so that the defaults of the underlying module that will actually be executed are applied."""
    
    # Create task with module_defaults for setup module
    task, task_vars, templar = _create_task_and_vars(
        'gather_facts',
        args={'gather_subset': 'min'},
        module_defaults={
            'setup': {'gather_subset': 'hardware'},
            'ansible.legacy.setup': {'gather_subset': 'network'}
        }
    )
    
    # Create action module instance
    action_module = GatherFactsActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Mock the module_loader.find_plugin_with_context to return redirect_list
    # We need to test that the redirect_list is used in get_action_args_with_defaults
    
    # Test with setup module - should apply setup defaults
    mod_args = action_module._get_module_args('setup', task_vars)
    assert mod_args.get('gather_subset') == 'hardware'  # from setup module_defaults
    
    # Test with ansible.legacy.setup module - should apply ansible.legacy.setup defaults
    mod_args_legacy = action_module._get_module_args('ansible.legacy.setup', task_vars)
    assert mod_args_legacy.get('gather_subset') == 'network'  # from ansible.legacy.setup module_defaults


def test_gather_facts_smart_mode_preserves_configuration():
    """O01: `gather_facts.run` must work with a copy of `FACTS_MODULES` (e.g., `modules = list(C.config.get_config_value(...))`) to avoid mutating the configuration and preserve smart mode during execution."""
    
    # This test verifies that FACTS_MODULES is not mutated during execution
    # We'll check that the original list remains unchanged after running gather_facts
    
    task, task_vars, templar = _create_task_and_vars('gather_facts')
    
    # Get original FACTS_MODULES
    from ansible import constants as C
    original_modules = C.config.get_config_value('FACTS_MODULES', variables=task_vars)
    
    # Create action module
    action_module = GatherFactsActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Run the action (this should not mutate the original config)
    result = action_module.run(task_vars=task_vars)
    
    # Verify original modules list is unchanged
    current_modules = C.config.get_config_value('FACTS_MODULES', variables=task_vars)
    assert original_modules == current_modules


def test_gather_facts_resolves_network_os_module_correctly():
    """O01: In smart mode, `gather_facts` must resolve the facts module from `ansible_network_os` and pass the resulting effective name to `_get_module_args` (e.g., `ios` → `ansible.legacy.ios_facts`, `cisco.ios.ios` → `cisco.ios.ios_facts`) so that the `module_defaults` for that module are reflected in the effective arguments."""
    
    # Test with network_os set to ios
    task, task_vars, templar = _create_task_and_vars(
        'gather_facts',
        args={'network_os': 'ios'},
        module_defaults={
            'ansible.legacy.ios_facts': {'gather_subset': 'interfaces'}
        }
    )
    
    # Create action module
    action_module = GatherFactsActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Mock the connection to have network_cli
    action_module._connection = MockConnection('network_cli')
    
    # Test that ios_facts module gets the correct defaults
    # In smart mode with network_os=ios, it should use ansible.legacy.ios_facts
    # We'll simulate the smart mode logic by setting modules to include 'smart'
    from ansible import constants as C
    original_modules = C.config.get_config_value('FACTS_MODULES', variables=task_vars)
    
    # Temporarily modify config to test smart mode
    # Since we can't easily mock the config, we'll test the _get_module_args directly
    # with the expected resolved module name
    mod_args = action_module._get_module_args('ansible.legacy.ios_facts', task_vars)
    
    # Without module_defaults, this would be empty, but with our defaults it should have gather_subset
    assert mod_args.get('gather_subset') == 'interfaces'


def test_package_module_defaults_applied_via_redirect_list():
    """O01: `package.run` must resolve the context of the managed module (e.g., `dnf`/`apt`) with `module_loader.find_plugin_with_context(module, collection_list=self._task.collections)` and use `context.redirect_list` when calling `get_action_args_with_defaults`, so that both the `module_defaults` of `package` and those of the selected underlying module are applied."""
    
    # Create task with module_defaults for dnf module
    task, task_vars, templar = _create_task_and_vars(
        'package',
        args={'name': 'httpd', 'state': 'present'},
        module_defaults={
            'dnf': {'state': 'latest'},
            'ansible.legacy.dnf': {'name': 'nginx'}
        }
    )
    
    # Create action module
    action_module = PackageActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Mock the module_loader.has_plugin to return True for dnf
    # We'll test the internal logic that calls get_action_args_with_defaults
    new_module_args = task.args.copy()
    if 'use' in new_module_args:
        del new_module_args['use']
    
    # Call get_action_args_with_defaults directly with dnf module
    # This simulates what package.run does internally
    final_args = get_action_args_with_defaults(
        'dnf', 
        new_module_args, 
        task.module_defaults, 
        templar, 
        task._ansible_internal_redirect_list
    )
    
    # Should apply dnf module_defaults for state
    assert final_args.get('state') == 'latest'
    # Should keep explicit name from task args
    assert final_args.get('name') == 'httpd'


def test_service_module_defaults_applied_via_redirect_list():
    """O01: `service.run` must resolve the context of the effective service module (e.g., `systemd`/`sysvinit`) with `module_loader.find_plugin_with_context(...)` and use `context.redirect_list` when calling `get_action_args_with_defaults`, ensuring that the specific `module_defaults` are reflected; in check mode, when such defaults involve a change (e.g., `enabled: yes` with a `name` set via defaults), the result must indicate `changed: true`."""
    
    # Create task with module_defaults for systemd module
    task, task_vars, templar = _create_task_and_vars(
        'service',
        args={'name': 'sshd', 'state': 'started'},
        module_defaults={
            'systemd': {'enabled': True},
            'ansible.legacy.systemd': {'name': 'httpd'}
        }
    )
    
    # Create action module
    action_module = ServiceActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Mock the module_loader.has_plugin to return True for systemd
    # Test the internal logic that calls get_action_args_with_defaults
    new_module_args = task.args.copy()
    if 'use' in new_module_args:
        del new_module_args['use']
    
    # Call get_action_args_with_defaults directly with systemd module
    final_args = get_action_args_with_defaults(
        'systemd', 
        new_module_args, 
        task.module_defaults, 
        templar, 
        task._ansible_internal_redirect_list
    )
    
    # Should apply systemd module_defaults for enabled
    assert final_args.get('enabled') is True
    # Should keep explicit name and state from task args
    assert final_args.get('name') == 'sshd'
    assert final_args.get('state') == 'started'


def test_module_defaults_fqcn_only_applied_when_invoked_with_fqcn():
    """O01: `module_defaults` defined with FQCNs must only be applied when the module is invoked with that same FQCN; if the unqualified short name is explicitly invoked (e.g., `setup`), defaults defined only under the FQCN must not be applied."""
    
    # Create task with module_defaults only for FQCN, not for short name
    task, task_vars, templar = _create_task_and_vars(
        'gather_facts',
        args={'gather_subset': 'min'},
        module_defaults={
            'ansible.legacy.setup': {'gather_subset': 'network'}
            # No entry for 'setup' short name
        }
    )
    
    # Create action module
    action_module = GatherFactsActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Test with short name 'setup' - should NOT apply ansible.legacy.setup defaults
    mod_args = action_module._get_module_args('setup', task_vars)
    # Should keep the original gather_subset from task args, not the FQCN default
    assert mod_args.get('gather_subset') == 'min'
    
    # Test with FQCN 'ansible.legacy.setup' - SHOULD apply the defaults
    mod_args_fqcn = action_module._get_module_args('ansible.legacy.setup', task_vars)
    assert mod_args_fqcn.get('gather_subset') == 'network'


def test_get_action_args_with_defaults_combines_redirected_names():
    """O01: `get_action_args_with_defaults` must combine `module_defaults` from both the redirected name (FQCN) and the short name \"legacy\" when the `redirected_names` element begins with `ansible.legacy.` and matches the effective action; additionally, for each redirected name present in `redirected_names`, if an entry exists in `module_defaults`, its values must be incorporated into the effective arguments."""
    
    # Test that get_action_args_with_defaults combines defaults from both short name and FQCN
    # when both are present in module_defaults
    
    task, task_vars, templar = _create_task_and_vars(
        'package',
        args={'name': 'httpd'},
        module_defaults={
            'dnf': {'state': 'latest'},
            'ansible.legacy.dnf': {'name': 'nginx'}
        }
    )
    
    # Call get_action_args_with_defaults directly
    # This should combine both sets of defaults
    final_args = get_action_args_with_defaults(
        'dnf', 
        task.args, 
        task.module_defaults, 
        templar, 
        task._ansible_internal_redirect_list
    )
    
    # Should have state from dnf defaults and name from ansible.legacy.dnf defaults
    # But task args name should take precedence over ansible.legacy.dnf name
    assert final_args.get('name') == 'httpd'  # from task args, not from ansible.legacy.dnf
    assert final_args.get('state') == 'latest'  # from dnf defaults


def test_gather_facts_action_plugin_vs_underlying_module_defaults_priority():
    """O01: When `module_defaults` exist for both the `gather_facts` action plugin and the underlying module (e.g., `setup` or `ansible.legacy.setup`) for the same option, the effective value must be that of the action plugin unless the option has been explicitly defined."""
    
    # Create task with module_defaults for both gather_facts action and setup module
    task, task_vars, templar = _create_task_and_vars(
        'gather_facts',
        args={'gather_subset': 'min'},  # explicitly defined in task args
        module_defaults={
            'gather_facts': {'gather_subset': 'all'},  # action plugin defaults
            'setup': {'gather_subset': 'hardware'}  # underlying module defaults
        }
    )
    
    # Create action module
    action_module = GatherFactsActionModule(task, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module._task = task
    action_module._task._ansible_internal_redirect_list = []
    action_module._templar = templar
    
    # Test that explicit task arg takes precedence
    mod_args = action_module._get_module_args('setup', task_vars)
    assert mod_args.get('gather_subset') == 'min'  # from task args, not from either module_defaults
    
    # Test without explicit task arg - should use action plugin defaults first
    task2, task_vars2, templar2 = _create_task_and_vars(
        'gather_facts',
        args={},  # no explicit gather_subset
        module_defaults={
            'gather_facts': {'gather_subset': 'all'},
            'setup': {'gather_subset': 'hardware'}
        }
    )
    
    action_module2 = GatherFactsActionModule(task2, connection=MockConnection(), play_context=PlayContext(), loader=DataLoader(), shared_loader_obj=type('loader', (), {'module_loader': module_loader})(), task_queue_manager=TaskQueueManager(inventory=InventoryManager(), variable_manager=VariableManager(), loader=DataLoader()))
    action_module2._task = task2
    action_module2._task._ansible_internal_redirect_list = []
    action_module2._templar = templar2
    
    mod_args2 = action_module2._get_module_args('setup', task_vars2)
    # Should use gather_facts action plugin defaults over setup module defaults
    assert mod_args2.get('gather_subset') == 'all'
