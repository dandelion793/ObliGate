import numpy as np
from sklearn.model_selection import StratifiedKFold


def probe_01_shuffle_within_classes():
    """O01: _make_test_folds should shuffle indices within each class before assigning to folds when shuffle=True"""
    # Create data with two classes, each having 10 samples in order
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    # Get the splits for shuffle=True
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(skf.split(X, y))
    
    # Extract train/test indices for first fold
    train_idx, test_idx = splits[0]
    
    # Check if indices from same class are interleaved (shuffled within class)
    # Class 1 indices: 0-9, Class 0 indices: 10-19
    train_class1 = [i for i in train_idx if i < 10]
    train_class0 = [i for i in train_idx if i >= 10]
    
    # If shuffling within classes works, we shouldn't see perfectly ordered blocks
    # For deterministic observation, check if the first few train indices contain both classes mixed
    # Return pattern of class membership for first 6 train indices
    train_classes = [1 if i < 10 else 0 for i in train_idx[:6]]
    
    return train_classes


def probe_02_permutation_used():
    """O02: _make_test_folds should use rng.permutation on indices within each class when shuffle=True"""
    # This probes whether permutation is used by checking consistency across different random_states
    # When shuffle=True, different random_states should produce different permutations
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    # Get splits for two different random states
    skf1 = StratifiedKFold(n_splits=3, shuffle=True, random_state=1)
    skf2 = StratifiedKFold(n_splits=3, shuffle=True, random_state=2)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    # Compare first fold's train indices
    train1 = sorted(splits1[0][0])
    train2 = sorted(splits2[0][0])
    
    # Return whether they are identical (they shouldn't be if permutation is applied within classes)
    return train1 == train2


def probe_03_different_splits_for_different_seeds():
    """O03: When shuffle=True and different random_state values are used, resulting splits should be different"""
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    # Get first fold train indices for two different random states
    skf1 = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    skf2 = StratifiedKFold(n_splits=5, shuffle=True, random_state=123)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    # Compare the first fold's train indices as frozensets for order-independent comparison
    train1_set = frozenset(splits1[0][0])
    train2_set = frozenset(splits2[0][0])
    
    return train1_set == train2_set


def probe_04_shuffle_false_preserves_order():
    """O04: When shuffle=False, preserve original order within each class"""
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    skf = StratifiedKFold(n_splits=5, shuffle=False, random_state=None)
    splits = list(skf.split(X, y))
    
    # For shuffle=False, the first fold should exclude the first two samples (0 and 10)
    # Check the pattern of class indices in the first fold's train set
    train_idx = splits[0][0]
    train_class1 = [i for i in train_idx if i < 10]  # class 1 indices (0-9)
    train_class0 = [i for i in train_idx if i >= 10]  # class 0 indices (10-19)
    
    # In original order, class1 indices should be [1,2,3,4,5,6,7,8,9] (missing 0)
    # and class0 should be [11,12,13,14,15,16,17,18,19] (missing 10)
    # Return whether they are in ascending order (preserved order)
    return (train_class1 == sorted(train_class1) and train_class0 == sorted(train_class0))


def probe_05_documentation_compliance():
    """O05: shuffle parameter documentation 'shuffle each stratification before splitting' must be implemented"""
    # This probes whether shuffling happens at the stratification level (within classes) rather than globally
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    # With shuffle=True, the distribution of indices from each class in early positions should be mixed
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(skf.split(X, y))
    
    # Look at first 4 train indices of first fold
    train_idx = splits[0][0][:4]
    # Count how many from class 1 (indices < 10) vs class 0 (indices >= 10)
    class1_count = sum(1 for i in train_idx if i < 10)
    class0_count = sum(1 for i in train_idx if i >= 10)
    
    return (class1_count, class0_count)


def probe_06_backward_compatibility_interface():
    """O06: split method must yield same interface (train/test indices)"""
    X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    y = np.array([0, 0, 1, 1])
    
    skf = StratifiedKFold(n_splits=2, shuffle=False, random_state=None)
    splits = list(skf.split(X, y))
    
    # Check that each split returns two numpy arrays
    train, test = splits[0]
    return (type(train).__name__, type(test).__name__, len(train), len(test))


def probe_07_iter_test_masks_works():
    """O07: _iter_test_masks must work correctly with updated _make_test_folds"""
    X = np.arange(10)
    y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
    
    skf = StratifiedKFold(n_splits=2, shuffle=False, random_state=None)
    
    # Get test masks
    masks = list(skf._iter_test_masks(X, y))
    
    # Each mask should be a boolean array of length 10
    mask_lengths = [len(mask) for mask in masks]
    mask_types = [mask.dtype for mask in masks]
    
    return (mask_lengths, mask_types)


def probe_08_empty_input_handling():
    """PRESERVE: Empty input handling - should raise appropriate error"""
    try:
        X = np.array([])
        y = np.array([])
        skf = StratifiedKFold(n_splits=2, shuffle=False)
        list(skf.split(X, y))
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_09_single_class_handling():
    """PRESERVE: Single class handling - should work with one class"""
    X = np.arange(10)
    y = np.zeros(10)
    
    skf = StratifiedKFold(n_splits=3, shuffle=False)
    splits = list(skf.split(X, y))
    
    # Should produce 3 splits
    return len(splits)


def probe_10_two_sample_handling():
    """PRESERVE: Minimal case handling - 2 samples, 2 classes"""
    X = np.array([[1], [2]])
    y = np.array([0, 1])
    
    skf = StratifiedKFold(n_splits=2, shuffle=False)
    splits = list(skf.split(X, y))
    
    # Each split should have train size 1, test size 1
    train_sizes = [len(train) for train, _ in splits]
    test_sizes = [len(test) for _, test in splits]
    
    return (train_sizes, test_sizes)


def probe_11_n_splits_larger_than_samples():
    """PRESERVE: Error handling when n_splits > n_samples"""
    X = np.arange(3)
    y = np.array([0, 0, 1])
    
    try:
        skf = StratifiedKFold(n_splits=5, shuffle=False)
        list(skf.split(X, y))
        return "no_error"
    except ValueError as e:
        return "value_error"
    except Exception as e:
        return type(e).__name__


def probe_12_shuffle_false_consistency():
    """PRESERVE: shuffle=False should be deterministic regardless of random_state"""
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    skf1 = StratifiedKFold(n_splits=5, shuffle=False, random_state=42)
    skf2 = StratifiedKFold(n_splits=5, shuffle=False, random_state=123)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    # First fold train indices should be identical
    train1 = splits1[0][0]
    train2 = splits2[0][0]
    
    return np.array_equal(train1, train2)


def probe_13_class_imbalance_handling():
    """O01/O04: Behavior with imbalanced classes (3 vs 17 samples)"""
    X = np.arange(20)
    # 3 samples of class 0, 17 of class 1
    y = np.concatenate([np.zeros(3), np.ones(17)])
    
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(skf.split(X, y))
    
    # Check first fold: should have proportional representation
    train_idx, test_idx = splits[0]
    
    train_class0 = sum(1 for i in train_idx if i < 3)
    train_class1 = sum(1 for i in train_idx if i >= 3)
    
    test_class0 = sum(1 for i in test_idx if i < 3)
    test_class1 = sum(1 for i in test_idx if i >= 3)
    
    return (train_class0, train_class1, test_class0, test_class1)


def probe_14_shuffle_true_with_none_random_state():
    """O02/O03: shuffle=True with random_state=None should produce different results on different calls"""
    X = np.arange(10)
    y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
    
    # Call twice with random_state=None - should be different each time
    skf1 = StratifiedKFold(n_splits=2, shuffle=True, random_state=None)
    skf2 = StratifiedKFold(n_splits=2, shuffle=True, random_state=None)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    train1_set = frozenset(splits1[0][0])
    train2_set = frozenset(splits2[0][0])
    
    return train1_set == train2_set


def probe_15_boundary_n_splits():
    """PRESERVE: Boundary case n_splits=2"""
    X = np.arange(10)
    y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
    
    skf = StratifiedKFold(n_splits=2, shuffle=False)
    splits = list(skf.split(X, y))
    
    return len(splits)


def probe_16_multiclass_handling():
    """PRESERVE: Three-class handling"""
    X = np.arange(15)
    y = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2, 0, 0, 0, 1, 1, 1])
    
    skf = StratifiedKFold(n_splits=3, shuffle=False)
    splits = list(skf.split(X, y))
    
    return len(splits)


def probe_17_shuffle_false_with_random_state():
    """PRESERVE: shuffle=False ignores random_state"""
    X = np.arange(10)
    y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
    
    skf1 = StratifiedKFold(n_splits=2, shuffle=False, random_state=42)
    skf2 = StratifiedKFold(n_splits=2, shuffle=False, random_state=123)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    return np.array_equal(splits1[0][0], splits2[0][0])


def probe_18_large_n_splits():
    """O04: shuffle=False with n_splits equal to class size"""
    X = np.arange(10)
    y = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])
    
    skf = StratifiedKFold(n_splits=5, shuffle=False)
    splits = list(skf.split(X, y))
    
    # Each test set should have exactly 1 sample from each class
    test_sizes = []
    for _, test in splits:
        class0_in_test = sum(1 for i in test if i < 5)
        class1_in_test = sum(1 for i in test if i >= 5)
        test_sizes.append((class0_in_test, class1_in_test))
    
    return test_sizes


def probe_19_zero_variance_y():
    """PRESERVE: All same class handling"""
    X = np.arange(5)
    y = np.zeros(5)
    
    skf = StratifiedKFold(n_splits=2, shuffle=False)
    splits = list(skf.split(X, y))
    
    return len(splits)


def probe_20_shuffle_impact_on_fold_order():
    """O03: When shuffle=True, different random_states should affect fold content, not just order"""
    X = np.arange(20)
    y = np.concatenate([np.ones(10), np.zeros(10)])
    
    skf1 = StratifiedKFold(n_splits=4, shuffle=True, random_state=1)
    skf2 = StratifiedKFold(n_splits=4, shuffle=True, random_state=2)
    
    splits1 = list(skf1.split(X, y))
    splits2 = list(skf2.split(X, y))
    
    # Compare all folds - if only order changes, the set of all train indices should be the same
    # But if content changes, some train sets will differ
    train_sets1 = [frozenset(train) for train, _ in splits1]
    train_sets2 = [frozenset(train) for train, _ in splits2]
    
    # Count how many train sets are identical between the two runs
    identical_count = sum(1 for s1 in train_sets1 for s2 in train_sets2 if s1 == s2)
    
    return identical_count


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
