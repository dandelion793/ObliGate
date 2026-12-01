"""PROBES for dead letter exchange and TTL routing change request."""

def probe_01_brokerstate_queue_properties_init():
    """PRESERVE: BrokerState initializes queue_properties as empty dict.
    O01: BrokerState gains a queue_properties dict.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    return hasattr(state, 'queue_properties') and isinstance(state.queue_properties, dict)


def probe_02_brokerstate_queue_properties_clear():
    """PRESERVE: BrokerState.clear() clears queue_properties.
    O01: clear() clears all queue properties.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    state.queue_properties['test'] = {'ttl': 100}
    state.clear()
    return state.queue_properties == {}


def probe_03_brokerstate_queue_properties_delete_on_binding_delete():
    """PRESERVE: Deleting queue bindings also deletes its properties.
    O01: Deleting a queue's bindings also deletes its properties.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    state.queue_properties_set('q1', message_ttl=100)
    state.binding_declare('q1', 'ex1', 'rk1', {})
    state.queue_bindings_delete('q1')
    return 'q1' not in state.queue_properties


def probe_04_queue_dead_letter_attributes():
    """O02: Queue gains dead_letter_exchange and dead_letter_routing_key attributes.
    O02 [A vs D vs F vs L vs N vs O]: Different patches initialize these attributes differently.
    """
    from kombu.entity import Queue
    q = Queue('test')
    return {
        'has_dlx_attr': hasattr(q, 'dead_letter_exchange'),
        'has_dlrk_attr': hasattr(q, 'dead_letter_routing_key'),
        'dlx_default': getattr(q, 'dead_letter_exchange', 'MISSING'),
        'dlrk_default': getattr(q, 'dead_letter_routing_key', 'MISSING'),
    }


def probe_05_queue_has_dead_letter_exchange():
    """O02: Queue.has_dead_letter_exchange is True if either attribute or x-dead-letter-exchange is set.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different implementations of has_dead_letter_exchange logic.
    """
    from kombu.entity import Queue
    # Test with attribute only
    q1 = Queue('q1', dead_letter_exchange='dlx1')
    # Test with queue_arguments only
    q2 = Queue('q2', queue_arguments={'x-dead-letter-exchange': 'dlx2'})
    # Test with both
    q3 = Queue('q3', dead_letter_exchange='dlx3', queue_arguments={'x-dead-letter-exchange': 'dlx4'})
    # Test with neither
    q4 = Queue('q4')
    return {
        'q1': getattr(q1, 'has_dead_letter_exchange', False),
        'q2': getattr(q2, 'has_dead_letter_exchange', False),
        'q3': getattr(q3, 'has_dead_letter_exchange', False),
        'q4': getattr(q4, 'has_dead_letter_exchange', False),
    }


def probe_06_queue_effective_dead_letter_exchange():
    """O02: Queue.effective_dead_letter_exchange returns DLX from whichever source provides it.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different precedence handling between attributes and queue_arguments.
    """
    from kombu.entity import Queue
    # Attribute takes precedence over queue_arguments
    q1 = Queue('q1', dead_letter_exchange='attr_dlx', queue_arguments={'x-dead-letter-exchange': 'arg_dlx'})
    # Only queue_arguments
    q2 = Queue('q2', queue_arguments={'x-dead-letter-exchange': 'arg_only'})
    # Neither
    q3 = Queue('q3')
    return {
        'q1': getattr(q1, 'effective_dead_letter_exchange', None),
        'q2': getattr(q2, 'effective_dead_letter_exchange', None),
        'q3': getattr(q3, 'effective_dead_letter_exchange', None),
    }


def probe_07_queue_effective_dead_letter_routing_key():
    """O02: Queue.effective_dead_letter_routing_key falls back to queue's own routing_key.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different fallback logic for routing key.
    """
    from kombu.entity import Queue
    # With dlx_routing_key attribute
    q1 = Queue('q1', routing_key='rk1', dead_letter_routing_key='dlrk1')
    # With x-dead-letter-routing-key in queue_arguments
    q2 = Queue('q2', routing_key='rk2', queue_arguments={'x-dead-letter-routing-key': 'dlrk2'})
    # With neither, should fall back to routing_key
    q3 = Queue('q3', routing_key='rk3')
    # With both, attribute should take precedence
    q4 = Queue('q4', routing_key='rk4', dead_letter_routing_key='dlrk4', 
               queue_arguments={'x-dead-letter-routing-key': 'dlrk5'})
    return {
        'q1': getattr(q1, 'effective_dead_letter_routing_key', None),
        'q2': getattr(q2, 'effective_dead_letter_routing_key', None),
        'q3': getattr(q3, 'effective_dead_letter_routing_key', None),
        'q4': getattr(q4, 'effective_dead_letter_routing_key', None),
    }


def probe_08_queue_effective_message_ttl():
    """O02: Queue.effective_message_ttl returns TTL in seconds (converted from ms when sourced from x-message-ttl).
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different conversion logic for x-message-ttl.
    """
    from kombu.entity import Queue
    # With message_ttl attribute (seconds)
    q1 = Queue('q1', message_ttl=30.0)
    # With x-message-ttl in queue_arguments (milliseconds)
    q2 = Queue('q2', queue_arguments={'x-message-ttl': 30000})
    # With both (attribute should take precedence)
    q3 = Queue('q3', message_ttl=45.0, queue_arguments={'x-message-ttl': 60000})
    # With neither
    q4 = Queue('q4')
    return {
        'q1': getattr(q1, 'effective_message_ttl', None),
        'q2': getattr(q2, 'effective_message_ttl', None),
        'q3': getattr(q3, 'effective_message_ttl', None),
        'q4': getattr(q4, 'effective_message_ttl', None),
    }


def probe_09_queue_with_dead_letter_classmethod():
    """O02: Queue.with_dead_letter(name, dead_letter_exchange, dead_letter_routing_key=None, **kwargs) is a classmethod.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different implementations of with_dead_letter.
    """
    from kombu.entity import Queue
    # Check if method exists and can be called
    try:
        q = Queue.with_dead_letter('test', 'dlx')
        return {
            'exists': True,
            'name': getattr(q, 'name', None),
            'dlx': getattr(q, 'dead_letter_exchange', None),
        }
    except (AttributeError, TypeError):
        return {'exists': False}


def probe_10_brokerstate_queue_properties_set_get_delete():
    """O01: queue_properties_set stores properties; queue_properties_get returns them; queue_properties_delete removes them.
    O01 [K]: Only Patch K adds these methods to BrokerState.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    # Test set
    state.queue_properties_set('q1', message_ttl=100, dead_letter_exchange='dlx1')
    # Test get
    props = state.queue_properties_get('q1')
    # Test delete
    state.queue_properties_delete('q1')
    after_delete = state.queue_properties_get('q1')
    return {
        'set_works': 'q1' in state.queue_properties,
        'get_returns_props': props == {'message_ttl': 100, 'dead_letter_exchange': 'dlx1'},
        'delete_works': after_delete == {},
    }


def probe_11_queue_attrs_inclusion():
    """O02: Queue.attrs includes dead_letter_exchange and dead_letter_routing_key entries.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different patches add different entries to attrs.
    """
    from kombu.entity import Queue
    attrs = Queue.attrs
    dlx_found = any(attr[0] == 'dead_letter_exchange' for attr in attrs)
    dlrk_found = any(attr[0] == 'dead_letter_routing_key' for attr in attrs)
    return {
        'dlx_in_attrs': dlx_found,
        'dlrk_in_attrs': dlrk_found,
        'attrs_length': len(attrs),
    }


def probe_12_queue_declaration_args():
    """O02: Queue declaration passes dead_letter_exchange and dead_letter_routing_key to channel.
    O02 [A vs B vs C vs D vs F vs G vs I vs J vs M vs N vs Q]: Different ways of passing DLX args to queue_declare.
    """
    from kombu.entity import Queue
    q = Queue('test', dead_letter_exchange='dlx', dead_letter_routing_key='dlrk')
    # Check if these attributes would be passed in declaration
    # We can't call declare without a channel, so check the internal state
    return {
        'dlx_attr': getattr(q, 'dead_letter_exchange', None),
        'dlrk_attr': getattr(q, 'dead_letter_routing_key', None),
        'has_dlx_in_init': 'dead_letter_exchange' in q.__dict__ or hasattr(q, 'dead_letter_exchange'),
    }


def probe_13_queue_equality_with_dl():
    """O02: Queue equality includes dead_letter_exchange and dead_letter_routing_key.
    O02 [J vs N]: Patches J and N add dead_letter attributes to __eq__ method.
    """
    from kombu.entity import Queue
    q1 = Queue('q1', dead_letter_exchange='dlx1', dead_letter_routing_key='rk1')
    q2 = Queue('q1', dead_letter_exchange='dlx1', dead_letter_routing_key='rk1')
    q3 = Queue('q1', dead_letter_exchange='dlx2', dead_letter_routing_key='rk1')
    try:
        eq1 = q1 == q2
        eq2 = q1 == q3
        return {'q1_eq_q2': eq1, 'q1_eq_q3': eq2}
    except Exception as e:
        return {'error': str(e)}


def probe_14_queue_from_dict_dead_letter():
    """O02: Queue.from_dict accepts dead_letter_exchange and dead_letter_routing_key.
    O02 [O vs P]: Different patches implement from_dict with DLX support.
    """
    from kombu.entity import Queue
    # Try to create queue from dict with DLX info
    try:
        data = {
            'name': 'test',
            'dead_letter_exchange': 'dlx',
            'dead_letter_routing_key': 'dlrk'
        }
        # Check if from_dict exists and accepts these keys
        if hasattr(Queue, 'from_dict'):
            q = Queue.from_dict(data)
            return {
                'dlx': getattr(q, 'dead_letter_exchange', None),
                'dlrk': getattr(q, 'dead_letter_routing_key', None),
            }
        else:
            return {'from_dict_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_15_brokerstate_queue_properties_redeclare():
    """O01: Redeclaring a queue replaces (not merges) its properties.
    O01 [K]: Only Patch K implements queue_properties_set which should replace.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    # Set initial properties
    state.queue_properties_set('q1', message_ttl=100, max_length=10)
    # Replace with new properties
    state.queue_properties_set('q1', dead_letter_exchange='dlx', message_ttl=200)
    props = state.queue_properties_get('q1')
    return {
        'replaced': props == {'dead_letter_exchange': 'dlx', 'message_ttl': 200},
        'no_merge': 'max_length' not in props,
    }


def probe_16_queue_docstring_dead_letter():
    """O02: Queue docstring documents dead_letter_exchange and dead_letter_routing_key.
    O02 [C vs D vs G vs I vs J vs M vs N vs Q]: Different patches add different docstring content.
    """
    from kombu.entity import Queue
    doc = Queue.__doc__ or ''
    dlx_in_doc = 'dead_letter_exchange' in doc
    dlrk_in_doc = 'dead_letter_routing_key' in doc
    return {
        'dlx_in_doc': dlx_in_doc,
        'dlrk_in_doc': dlrk_in_doc,
        'doc_length': len(doc),
    }


def probe_17_queue_prepare_queue_arguments():
    """O02: Channel.prepare_queue_arguments converts dead_letter_* to x-* equivalents.
    O02 [L]: Patch L modifies prepare_queue_arguments in Queue.declare.
    """
    from kombu.entity import Queue
    q = Queue('test', dead_letter_exchange='dlx', dead_letter_routing_key='dlrk')
    # Check if queue_arguments contains x-* equivalents
    try:
        # This is how prepare_queue_arguments would be used internally
        base_args = dict(q.queue_arguments or {})
        if q.dead_letter_exchange:
            base_args['x-dead-letter-exchange'] = q.dead_letter_exchange
        if q.dead_letter_routing_key:
            base_args['x-dead-letter-routing-key'] = q.dead_letter_routing_key
        return {
            'x_dlx_in_base': 'x-dead-letter-exchange' in base_args,
            'x_dlrk_in_base': 'x-dead-letter-routing-key' in base_args,
            'base_args': base_args,
        }
    except Exception as e:
        return {'error': str(e)}


def probe_18_queue_attrs_defaults():
    """O02: Queue class-level defaults for dead_letter_exchange and dead_letter_routing_key.
    O02 [D vs L vs N vs O]: Different patches set class-level defaults.
    """
    from kombu.entity import Queue
    return {
        'dlx_class_attr': getattr(Queue, 'dead_letter_exchange', None),
        'dlrk_class_attr': getattr(Queue, 'dead_letter_routing_key', None),
    }


def probe_19_queue_init_signature():
    """O02: Queue.__init__ accepts dead_letter_exchange and dead_letter_routing_key parameters.
    O02 [E vs F vs L vs N vs O]: Different patches modify __init__ signature.
    """
    from kombu.entity import Queue
    import inspect
    sig = inspect.signature(Queue.__init__)
    params = list(sig.parameters.keys())
    return {
        'has_dlx_param': 'dead_letter_exchange' in params,
        'has_dlrk_param': 'dead_letter_routing_key' in params,
        'params': params[-5:],  # last few params
    }


def probe_20_brokerstate_queue_properties_empty_get():
    """O01: queue_properties_get(queue) returns empty dict if unset.
    O01 [K]: Only Patch K implements this behavior.
    """
    from kombu.transport.virtual.base import BrokerState
    state = BrokerState()
    result = state.queue_properties_get('nonexistent_queue')
    return {
        'returns_dict': isinstance(result, dict),
        'empty_dict': result == {},
        'type': type(result).__name__,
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
