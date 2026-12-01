def probe_01_queue_sac_property():
    """O03: Queue.is_single_active_consumer returns True when x-single-active-consumer is set in queue_arguments.
    
    Tests the basic property access on a Queue with SAC enabled.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        queue_arguments={'x-single-active-consumer': True}
    )
    return queue.is_single_active_consumer


def probe_02_queue_sac_property_false():
    """O03: Queue.is_single_active_consumer returns False when x-single-active-consumer is not set or False.
    
    Tests the basic property access on a Queue without SAC.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        queue_arguments={'x-single-active-consumer': False}
    )
    return queue.is_single_active_consumer


def probe_03_queue_sac_property_none_args():
    """O03: Queue.is_single_active_consumer returns False when queue_arguments is None.
    
    Tests edge case where queue_arguments is None (not empty dict).
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        queue_arguments=None
    )
    return queue.is_single_active_consumer


def probe_04_queue_consumer_priority():
    """O04: Queue.consumer_priority returns int from x-priority in consumer_arguments.
    
    Tests basic priority extraction.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        consumer_arguments={'x-priority': '5'}
    )
    return queue.consumer_priority


def probe_05_queue_consumer_priority_default():
    """O04: Queue.consumer_priority returns 0 when x-priority is missing.
    
    Tests default behavior.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        consumer_arguments={}
    )
    return queue.consumer_priority


def probe_06_queue_consumer_priority_invalid():
    """O04: Queue.consumer_priority returns 0 when x-priority is invalid (non-int string).
    
    Tests robustness against invalid priority values.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        consumer_arguments={'x-priority': 'invalid'}
    )
    return queue.consumer_priority


def probe_07_queue_consumer_priority_none_args():
    """O04: Queue.consumer_priority returns 0 when consumer_arguments is None.
    
    Tests edge case where consumer_arguments is None.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        consumer_arguments=None
    )
    return queue.consumer_priority


def probe_08_with_sac_classmethod():
    """O05: Queue.with_single_active_consumer creates queue with x-single-active-consumer=True.
    
    Tests the classmethod creates correct queue_arguments.
    """
    from kombu.entity import Queue
    queue = Queue.with_single_active_consumer('test', 'test_exchange')
    return queue.queue_arguments.get('x-single-active-consumer')


def probe_09_with_priority_classmethod():
    """O06: Queue.with_consumer_priority creates queue with x-priority in consumer_arguments.
    
    Tests the classmethod creates correct consumer_arguments.
    """
    from kombu.entity import Queue
    queue = Queue.with_consumer_priority('test', 'test_exchange', priority=10)
    return queue.consumer_arguments.get('x-priority')


def probe_10_with_priority_and_sac_classmethod():
    """O07: Queue.with_priority_and_sac creates queue with both x-single-active-consumer and x-priority.
    
    Tests combined classmethod behavior.
    """
    from kombu.entity import Queue
    queue = Queue.with_priority_and_sac('test', 'test_exchange', priority=7)
    return {
        'sac': queue.queue_arguments.get('x-single-active-consumer'),
        'priority': queue.consumer_arguments.get('x-priority')
    }


def probe_11_with_sac_durable_false():
    """PRESERVE: Queue.with_single_active_consumer respects durable=False parameter.
    
    Tests that the durable parameter is passed through correctly (unchanged behavior).
    """
    from kombu.entity import Queue
    queue = Queue.with_single_active_consumer('test', 'test_exchange', durable=False)
    return queue.durable


def probe_12_with_priority_kwargs_merge():
    """PRESERVE: Queue.with_consumer_priority merges existing consumer_arguments correctly.
    
    Tests that existing consumer_arguments are preserved when adding x-priority.
    """
    from kombu.entity import Queue
    queue = Queue.with_consumer_priority(
        'test', 'test_exchange', 
        priority=5, 
        consumer_arguments={'x-arg': 'value'}
    )
    return queue.consumer_arguments


def probe_13_with_sac_kwargs_merge():
    """PRESERVE: Queue.with_single_active_consumer merges existing queue_arguments correctly.
    
    Tests that existing queue_arguments are preserved when adding x-single-active-consumer.
    """
    from kombu.entity import Queue
    queue = Queue.with_single_active_consumer(
        'test', 'test_exchange',
        durable=True,
        queue_arguments={'x-arg': 'value'}
    )
    return queue.queue_arguments


def probe_14_queue_sac_property_empty_dict():
    """O03 [A vs D vs F vs N vs T vs U]: Queue.is_single_active_consumer behavior with empty queue_arguments.
    
    Some patches use `self.queue_arguments and ...` while others use `(self.queue_arguments or {}).get(...)`.
    This tests the difference when queue_arguments is {} (empty dict).
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        queue_arguments={}
    )
    return queue.is_single_active_consumer


def probe_15_queue_consumer_priority_type_coercion():
    """O04 [F vs S vs R vs V]: Queue.consumer_priority behavior with non-string numeric priority.
    
    Some patches use `int(...)` unconditionally while others have try/except. This tests float input.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        consumer_arguments={'x-priority': 3.7}
    )
    return queue.consumer_priority


def probe_16_with_priority_classmethod_none_consumer_args():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Queue.with_consumer_priority behavior when consumer_arguments is None.
    
    Some patches use `kwargs.pop('consumer_arguments', None) or {}` while others use `dict(... or {})`.
    This tests the None case to see if it's handled as empty dict.
    """
    from kombu.entity import Queue
    queue = Queue.with_consumer_priority('test', 'test_exchange', priority=42, consumer_arguments=None)
    return queue.consumer_arguments


def probe_17_with_sac_classmethod_none_queue_args():
    """O05 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Queue.with_single_active_consumer behavior when queue_arguments is None.
    
    Similar to probe_16 but for queue_arguments.
    """
    from kombu.entity import Queue
    queue = Queue.with_single_active_consumer('test', 'test_exchange', queue_arguments=None)
    return queue.queue_arguments


def probe_18_with_priority_and_sac_nested_mutation():
    """O07 [P vs others]: Queue.with_priority_and_sac behavior when modifying existing queue object.
    
    Patch P modifies the queue object after creation, while others create new objects.
    This tests whether the returned queue has the expected attributes.
    """
    from kombu.entity import Queue
    queue = Queue.with_priority_and_sac('test', 'test_exchange', priority=99)
    return {
        'queue_arguments': queue.queue_arguments,
        'consumer_arguments': queue.consumer_arguments,
        'has_sac': queue.is_single_active_consumer,
        'priority': queue.consumer_priority
    }


def probe_19_queue_sac_property_falsy_value():
    """O03 [D vs F vs N vs T vs U]: Queue.is_single_active_consumer behavior with falsy but truthy queue_arguments.
    
    Tests behavior when queue_arguments is {'x-single-active-consumer': 0} or similar.
    Some patches use `bool(...)` while others use direct truthiness.
    """
    from kombu.entity import Queue
    queue = Queue(
        name='test',
        exchange='test_exchange',
        queue_arguments={'x-single-active-consumer': 0}
    )
    return queue.is_single_active_consumer


def probe_20_with_priority_classmethod_string_priority():
    """O04 [F vs R vs S vs V]: Queue.with_consumer_priority behavior with string priority that can be converted.
    
    Tests robustness of int() conversion in different patches.
    """
    from kombu.entity import Queue
    queue = Queue.with_consumer_priority('test', 'test_exchange', priority='42')
    return queue.consumer_arguments.get('x-priority')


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
