import numpy as np
from sklearn.model_selection import StratifiedKFold


def probe_01_shuffle_false_same_across_seeds():
    """O04: When shuffle=False, the current behavior of preserving the original order within each class must be preserved.
    PRESERVE: This tests that shuffle=False produces identical results regardless of random_state value.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Get first fold test indices for two different random states with shuffle=False
    skf1 = StratifiedKFold(n_splits=10, shuffle=False, random_state=1)
    skf2 = StratifiedKFold(n_splits=10, shuffle=False, random_state=42)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    # Return test indices from first fold for comparison
    return (list(folds1[0][1]), list(folds2[0][1]))


def probe_02_shuffle_true_different_seeds():
    """O03: When shuffle=True and different random_state values are used, the resulting train/test splits should be different (not just reordered).
    O03 [A vs B vs C vs D]: Patch A shuffles within classes, Patch B uses different seeds per class, Patch C creates indices per class, Patch D only fixes rng initialization.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Get first fold test indices for two different random states with shuffle=True
    skf1 = StratifiedKFold(n_splits=10, shuffle=True, random_state=1)
    skf2 = StratifiedKFold(n_splits=10, shuffle=True, random_state=2)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    # Return test indices from first fold for comparison
    return (list(folds1[0][1]), list(folds2[0][1]))


def probe_03_shuffle_true_same_seed_consistent():
    """O03: When shuffle=True and same random_state is used, results should be deterministic.
    PRESERVE: This tests reproducibility with same seed.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Get first fold test indices twice with same random_state
    skf1 = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
    skf2 = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    return (list(folds1[0][1]), list(folds2[0][1]))


def probe_04_binary_classification_structure():
    """O05: The documentation string for the shuffle parameter correctly states 'Whether to shuffle each stratification of the data before splitting into batches'.
    O05 [A vs B vs C]: Patch A explicitly shuffles class indices, Patch B uses different seeds per class, Patch C creates indices per class - all aim to achieve true per-class shuffling.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Check structure of first few folds to see if pairing pattern changes
    skf = StratifiedKFold(n_splits=10, shuffle=True, random_state=1)
    folds = list(skf.split(X, y))
    
    # Extract test index pairs for first 3 folds
    pairs = []
    for i in range(3):
        test_idx = folds[i][1]
        pairs.append(tuple(sorted(test_idx)))
    
    return pairs


def probe_05_shuffle_false_preserves_order():
    """O04: When shuffle=False, preserve original order within each class.
    PRESERVE: Test that without shuffling, the relative ordering within classes is maintained in test sets.
    """
    # Create data where class 0 indices are [0,1,2,3,4] and class 1 are [5,6,7,8,9]
    # With shuffle=False, test sets should contain consecutive indices from each class
    X = np.arange(10)
    y = np.array([0,0,0,0,0,1,1,1,1,1])
    
    skf = StratifiedKFold(n_splits=5, shuffle=False, random_state=None)
    folds = list(skf.split(X, y))
    
    # For each fold, get test indices and check if they come from same relative positions in each class
    test_indices = [fold[1] for fold in folds]
    return [list(idx) for idx in test_indices]


def probe_06_shuffle_true_changes_pairing():
    """O03: When shuffle=True, different random_state should produce different pairings, not just reordered folds.
    O03 [A vs B vs C vs D]: Critical difference - Patch D alone won't fix the core issue, while A/B/C attempt different solutions.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Get all test index pairs across all folds for two different seeds
    def get_all_pairs(random_state):
        skf = StratifiedKFold(n_splits=10, shuffle=True, random_state=random_state)
        folds = list(skf.split(X, y))
        return [tuple(sorted(fold[1])) for fold in folds]
    
    pairs1 = get_all_pairs(1)
    pairs2 = get_all_pairs(2)
    
    return (pairs1, pairs2)


def probe_07_n_splits_edge_case():
    """O01: _make_test_folds should shuffle within each class before assigning to folds when shuffle=True.
    O01 [A vs B vs C]: Patch A explicitly shuffles class indices, Patch B modifies KFold seeding, Patch C changes what's passed to KFold.
    """
    # Edge case: n_splits > class count
    X = np.arange(6)
    y = np.array([0,0,1,1,2,2])  # 3 classes, 2 samples each
    
    skf = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    folds = list(skf.split(X, y))
    
    # Check test set composition - should have one sample from each class per fold
    test_compositions = []
    for fold in folds:
        test_y = y[fold[1]]
        test_compositions.append(sorted(test_y.tolist()))
    
    return test_compositions


def probe_08_multiclass_shuffle_behavior():
    """O05: Documentation states shuffling should happen 'each stratification', meaning per class.
    O05 [A vs B vs C]: Different approaches to achieve per-class shuffling.
    """
    # Three classes with different counts
    X = np.arange(15)
    y = np.array([0,0,0,0,0,1,1,1,1,2,2,2,2,2,2])
    
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=123)
    folds = list(skf.split(X, y))
    
    # For each fold, get the class distribution in test set
    test_distributions = []
    for fold in folds:
        test_y = y[fold[1]]
        counts = {}
        for cls in np.unique(y):
            counts[cls] = np.sum(test_y == cls)
        test_distributions.append(counts)
    
    return test_distributions


def probe_09_shuffle_false_vs_true_same_seed():
    """O04/O03: Compare shuffle=False vs shuffle=True with same random_state to verify behavior difference.
    O04/O03 [A vs B vs C vs D]: All patches should maintain shuffle=False behavior while fixing shuffle=True.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Same random_state, different shuffle settings
    skf_false = StratifiedKFold(n_splits=10, shuffle=False, random_state=42)
    skf_true = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
    
    folds_false = list(skf_false.split(X, y))
    folds_true = list(skf_true.split(X, y))
    
    # Get test indices from first fold
    return (list(folds_false[0][1]), list(folds_true[0][1]))


def probe_10_empty_classes_handling():
    """O06: split method must continue to yield same interface and maintain backward compatibility.
    PRESERVE: Test edge case with empty classes (should not occur in valid stratified data but test robustness).
    """
    # This should raise an error or handle gracefully
    try:
        X = np.arange(10)
        y = np.array([0] * 10)  # Only one class - not stratifiable for StratifiedKFold
        skf = StratifiedKFold(n_splits=3, shuffle=False, random_state=None)
        folds = list(skf.split(X, y))
        return len(folds)
    except Exception as e:
        return type(e).__name__


def probe_11_random_state_none_behavior():
    """O03: When shuffle=True and random_state=None, results should be non-deterministic between calls.
    O03 [A vs B vs C vs D]: Different handling of None random_state.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    # Call twice with random_state=None
    skf1 = StratifiedKFold(n_splits=10, shuffle=True, random_state=None)
    skf2 = StratifiedKFold(n_splits=10, shuffle=True, random_state=None)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    return (list(folds1[0][1]), list(folds2[0][1]))


def probe_12_shuffle_true_with_single_class():
    """O04: When shuffle=False, preserve order; but with single class, shuffle=True should still work.
    O04 [A vs B vs C]: Patch A handles single class correctly by checking unique_y, others may behave differently.
    """
    X = np.arange(10)
    y = np.zeros(10)  # Single class
    
    skf_false = StratifiedKFold(n_splits=5, shuffle=False, random_state=42)
    skf_true = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    
    folds_false = list(skf_false.split(X, y))
    folds_true = list(skf_true.split(X, y))
    
    return (list(folds_false[0][1]), list(folds_true[0][1]))


def probe_13_consistency_across_folds():
    """O01: _make_test_folds should shuffle within each class before assigning to folds.
    O01 [A vs B vs C]: Different implementations may affect consistency of shuffling across folds.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    skf = StratifiedKFold(n_splits=10, shuffle=True, random_state=1)
    folds = list(skf.split(X, y))
    
    # Check if test indices across folds show shuffled pattern within classes
    # Extract all test indices and see their distribution
    all_test_indices = []
    for fold in folds:
        all_test_indices.extend(fold[1].tolist())
    
    # Count how many times each index appears in test sets (should be once each)
    from collections import Counter
    counts = Counter(all_test_indices)
    
    return sorted(counts.items())


def probe_14_shuffle_false_deterministic():
    """PRESERVE: shuffle=False must be deterministic regardless of random_state value.
    """
    samples_per_class = 10
    X = np.linspace(0, samples_per_class*2-1, samples_per_class * 2)
    y = np.concatenate((np.ones(samples_per_class), np.zeros(samples_per_class)), axis=0)
    
    skf1 = StratifiedKFold(n_splits=10, shuffle=False, random_state=1)
    skf2 = StratifiedKFold(n_splits=10, shuffle=False, random_state=999)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    return (list(folds1[0][1]), list(folds2[0][1]))


def probe_15_n_splits_larger_than_min_class():
    """O07: _iter_test_masks must continue to work correctly with updated _make_test_folds.
    O07 [A vs B vs C]: Different implementations may affect mask generation.
    """
    # n_splits larger than smallest class count
    X = np.arange(12)
    y = np.array([0,0,0,0,1,1,1,1,1,1,1,1])  # Class 0 has 4, class 1 has 8
    
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    
    # Test _iter_test_masks directly through split (which uses it)
    folds = list(skf.split(X, y))
    
    return len(folds)


def probe_16_shuffle_true_with_imbalanced_classes():
    """O05: Documentation states shuffling should happen 'each stratification', meaning per class.
    O05 [A vs B vs C]: Different approaches to per-class shuffling with imbalanced data.
    """
    # Highly imbalanced: class 0 has 2 samples, class 1 has 18 samples
    X = np.arange(20)
    y = np.array([0,0] + [1]*18)
    
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=123)
    folds = list(skf.split(X, y))
    
    # Check test set compositions
    compositions = []
    for fold in folds:
        test_y = y[fold[1]]
        comp = (np.sum(test_y == 0), np.sum(test_y == 1))
        compositions.append(comp)
    
    return compositions


def probe_17_backward_compatibility_interface():
    """O06: split method must continue to yield same interface (train/test indices).
    PRESERVE: Verify the returned values are always ndarrays with expected shapes.
    """
    X = np.arange(10)
    y = np.array([0,0,0,1,1,1,2,2,2,2])
    
    skf = StratifiedKFold(n_splits=3, shuffle=False, random_state=None)
    folds = list(skf.split(X, y))
    
    # Check types and basic properties
    train_types = [type(fold[0]) for fold in folds]
    test_types = [type(fold[1]) for fold in folds]
    train_shapes = [fold[0].shape for fold in folds]
    test_shapes = [fold[1].shape for fold in folds]
    
    return {
        'train_types': train_types,
        'test_types': test_types,
        'train_shapes': train_shapes,
        'test_shapes': test_shapes
    }


def probe_18_shuffle_true_with_two_samples_per_class():
    """O03: When shuffle=True, different random_state should produce different splits.
    O03 [A vs B vs C vs D]: Minimal case to expose differences - only 2 samples per class.
    """
    X = np.arange(4)
    y = np.array([0,0,1,1])
    
    skf1 = StratifiedKFold(n_splits=2, shuffle=True, random_state=1)
    skf2 = StratifiedKFold(n_splits=2, shuffle=True, random_state=2)
    
    folds1 = list(skf1.split(X, y))
    folds2 = list(skf2.split(X, y))
    
    return (list(folds1[0][1]), list(folds2[0][1]))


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
