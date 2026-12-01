



def probe_efcs_s0_r1_row_join_sparse_vs_dense():
    """O03 [A vs B]: row_join behavior difference between [] and {} initialization for sparse matrices"""
    import sympy as sy
    # Test the exact scenario from the change request that exposes the hstack/vstack behavior difference
    # Specifically, test hstack with zero-row matrices of varying column counts
    # This will trigger row_join calls in sequence, and patches A/B differ in how they handle empty matrices
    # with mismatched dimensions during row_join, while patch C changes the hstack iteration order
    M1 = sy.SparseMatrix(0, 0, [])
    M2 = sy.SparseMatrix(0, 1, [])
    M3 = sy.SparseMatrix(0, 2, [])
    M4 = sy.SparseMatrix(0, 3, [])
    
    # The key is to test the intermediate row_join steps that occur during hstack
    # First join M1 and M2: should produce (0, 1) matrix
    # Then join result with M3: this is where patches A and B differ in their handling
    # Patch A uses [] initialization, Patch B uses {} initialization for the new zero matrix
    # This affects whether the resulting matrix is considered sparse/dense and its internal representation
    # But more importantly, we need to trigger the condition where self.cols == 0 and self.rows != other.rows
    # So let's test a case that hits the row_join fix branch directly:
    # Create a 0x0 matrix and try to row_join with a 1x1 matrix - this triggers the patch logic
    M0x0 = sy.SparseMatrix(0, 0, [])
    M1x1 = sy.SparseMatrix(1, 1, [42])
    
    # This should trigger the patched condition in row_join: self.cols == 0 and self.rows != other.rows
    # For M0x0.row_join(M1x1): self.cols=0, self.rows=0, other.rows=1, so condition is true
    # Patch A creates _new(other.rows, 0, []) -> SparseMatrix(1, 0, [])
    # Patch B creates _new(other.rows, 0, {}) -> SparseMatrix(1, 0, {})
    # These may behave differently when further operations are performed
    
    # To observe the difference, we need to do an operation that depends on the internal storage
    # Let's check the type of the result or its internal representation through observable behavior
    # The most reliable way is to check what happens when we try to access elements or convert to list
    
    # Instead, test the exact failing case from the change request but with SparseMatrix explicitly
    # Since the original issue was with hstack, and patch C changes hstack implementation,
    # we need to test hstack with sparse matrices to distinguish patch C from A/B
    
    # Create sparse versions of the original test case
    M1_s = sy.SparseMatrix(0, 0, [])
    M2_s = sy.SparseMatrix(0, 1, [])
    M3_s = sy.SparseMatrix(0, 2, [])
    M4_s = sy.SparseMatrix(0, 3, [])
    
    # This will use hstack which either uses reduce (original) or iterative (patch C)
    # and the row_join method which is patched in A/B
    result = sy.SparseMatrix.hstack(M1_s, M2_s, M3_s, M4_s)
    
    # But to see differences between A and B, we need to test the storage difference
    # The key difference is in the initialization: [] vs {}
    # Let's create matrices with different initializations and see how row_join behaves
    
    # Test case that specifically triggers the patched branch with different initializations
    # Create a 0x0 sparse matrix with [] and {} and see how row_join behaves with same other matrix
    # But we can't control the initialization of the zero matrix in hstack, so let's test row_join directly
    
    # Create two different zero-column matrices: one with [] and one with {}
    M0x0_brackets = sy.SparseMatrix(0, 0, [])
    M0x0_braces = sy.SparseMatrix(0, 0, {})
    M1x2 = sy.SparseMatrix(1, 2, [1, 2])
    
    # Now test row_join with each - this should trigger the patched condition
    # For M0x0_brackets.row_join(M1x2): self.cols==0, self.rows==0, other.rows==1 -> condition true
    # It will create _new(1, 0, []) for patch A or _new(1, 0, {}) for patch B
    
    # To observe the difference, let's check the result's shape after a subsequent operation
    # Or check if the result is equal to a known matrix
    
    # Better approach: test the specific case mentioned in the change request but force sparse matrices
    # and check not just shape but also the actual content or type properties
    
    # Since all patches give same shape in the original probe, we need to trigger a case where
    # the internal representation affects observable behavior - like accessing .as_immutable() or .copy()
    
    # Let's try to get the string representation or check if the matrix is truly empty
    # The most reliable observable difference is in the behavior when converting to dense or accessing elements
    
    # Actually, the simplest way is to test the exact scenario but with a non-zero row count
    # that triggers the condition in a way that reveals the initialization difference
    
    # Test: row_join of a 1x0 matrix with a 1x1 matrix - this should NOT trigger the patch condition
    # because self.cols==0 but self.rows==other.rows (1==1), so condition false
    
    # Test: row_join of a 0x0 matrix with a 1x1 matrix - this DOES trigger the condition
    # Let's do that and then check something about the result
    
    # Create the matrices
    zero_by_zero = sy.SparseMatrix(0, 0, [])
    one_by_one = sy.SparseMatrix(1, 1, [42])
    
    # This will trigger the patched code path in both A and B
    result_join = zero_by_zero.row_join(one_by_one)
    
    # Now, to distinguish A and B, we need to see how the resulting matrix behaves
    # The difference is in the initialization: [] vs {}, which affects the internal dict representation
    # In sparse matrices, [] initialization creates a matrix with no entries, while {} creates one with empty dict
    # But both should have same shape and be functionally equivalent
    
    # Wait, looking at the diffs again: Patch A uses [] and Patch B uses {} in the _new call
    # So the difference is in what gets passed to _new: [] vs {}
    # This might affect whether the resulting matrix has a particular internal structure
    
    # The most reliable observable difference would be in the result of .as_explicit() or .tolist()
    # But let's try a different approach: test hstack with mixed sparse/dense or different orders
    
    # Since patch C changes hstack to use iterative instead of reduce, it might handle errors differently
    # Let's test with incompatible matrices that should raise ShapeError in some cases
    
    # Try hstack with matrices that have different row counts (should fail for non-zero rows)
    # But the original issue is specifically about zero-row matrices
    
    # The key insight: the original change request shows that in sympy 1.1, hstack of zero-row matrices
    # gives (0, 3) instead of (0, 6). This suggests the implementation now takes the max column count
    # rather than summing. So we need to test cases where the behavior differs based on whether
    # the implementation sums columns or takes max.
    
    # Looking at the change request examples:
    # zeros(0,0), zeros(0,1), zeros(0,2), zeros(0,3) -> (0,3) means max(0,1,2,3) = 3
    # zeros(1,0), zeros(1,1), zeros(1,2), zeros(1,3) -> (1,6) means sum(0+1+2+3) = 6
    
    # So the logic is: for zero-row matrices, use max columns; for non-zero rows, use sum columns
    
    # Therefore, to distinguish patches, test hstack with:
    # - All zero-row matrices -> should give max columns
    # - Mixed zero-row and non-zero-row matrices -> should raise error or give different result
    
    # Let's test mixed case: hstack(zeros(0,2), zeros(1,3))
    # This should be invalid (different row counts) and raise ShapeError
    # But the patches might handle this differently
    
    M0x2 = sy.Matrix.zeros(0, 2)
    M1x3 = sy.Matrix.zeros(1, 3)
    
    try:
        result_mixed = sy.Matrix.hstack(M0x2, M1x3)
        return ("mixed_success", result_mixed.shape)
    except Exception as e:
        # Return the exception type and args to distinguish
        return ("mixed_error", type(e).__name__, str(e))

```python
def probe_efcs_s0_r2_row_join_sparse_vs_dense():
    """O03 [A vs B vs C]: row_join behavior difference between [] and {} initialization for sparse matrices, and iterative vs reduce hstack"""
    import sympy as sy
    
    # The key differences are:
    # - Patches A and B differ in row_join/col_join initialization: [] vs {}
    # - Patch C changes hstack/vstack from reduce to iterative, which affects error handling order
    # - All patches handle zero-dimension edge cases, but the internal storage ([] vs {}) affects
    #   how subsequent operations like .tolist() or element access behave on the resulting matrix
    
    # To distinguish A and B: create a case that triggers their patched row_join branch
    # and then observe the result's internal representation through observable behavior.
    # The critical difference is in _new(other.rows, 0, []) vs _new(other.rows, 0, {})
    # This affects whether the sparse matrix has an empty list or empty dict as its internal data.
    # This becomes observable when calling .as_immutable() or when the matrix is used in contexts
    # that depend on the exact storage type, but the most reliable is to check .shape after
    # a subsequent operation that exposes storage differences.
    
    # However, the simplest observable difference is in the behavior of .row_join() on the
    # result of the patched operation. Let's create a chain:
    # 1. Create 0x0 sparse matrix with [] initialization (like Patch A would produce)
    # 2. row_join with 1x1 matrix -> triggers patched branch, produces 1x0 matrix
    # 3. Then row_join that result with another 1x1 matrix -> this second join should behave
    #    differently depending on whether the intermediate 1x0 matrix was created with [] or {}
    
    # But we can't control the initialization of the intermediate matrix directly.
    # Instead, test the exact scenario from the change request but with explicit SparseMatrix
    # construction using different initializations for the zero matrices, then hstack them.
    
    # Create sparse matrices with different initializations for the zero-column matrices
    # that will trigger the patched row_join logic during hstack
    
    # For hstack(M1, M2, M3, M4) where all have 0 rows:
    # - First: M1.row_join(M2) -> M1 is 0x0, M2 is 0x1: triggers patched branch in A/B
    # - Then: result.row_join(M3): result is 0x1, M3 is 0x2: does NOT trigger patched branch (cols match? no, 1!=2)
    #   so it goes to normal path which requires same rows (ok, both 0) but cols must match for row_join? 
    #   Wait, row_join requires same rows, not cols. So 0x1.row_join(0x2) is valid and produces 0x3.
    
    # Actually, let's read the row_join docstring: "Join two matrices along columns (horizontally)" 
    # and the condition is "if not A.rows == B.rows". So for 0x1 and 0x2: rows are both 0, so it's ok.
    
    # The patched branch in row_join is: "if self.cols == 0 and self.rows != other.rows"
    # So for 0x1.row_join(0x2): self.cols=1, so condition false -> normal path.
    
    # Therefore, the patched branch is only triggered when joining a matrix with 0 columns
    # to another with different row count.
    
    # So to trigger the patched branch, we need:
    # - A matrix with cols==0 and rows != other.rows
    # Example: 0x0.row_join(1x1) -> triggers
    #           1x0.row_join(1x1) -> doesn't trigger (rows equal)
    #           0x0.row_join(2x1) -> triggers
    
    # Let's use 0x0.row_join(2x1) to get a 2x0 matrix, then check something about it.
    
    # Create matrices
    zero_by_zero = sy.SparseMatrix(0, 0, [])
    two_by_one = sy.SparseMatrix(2, 1, [1, 2])
    
    # This triggers the patched row_join branch in both A and B
    result_2x0 = zero_by_zero.row_join(two_by_one)
    
    # Now, the difference between A and B is in how result_2x0 was created:
    # Patch A: _new(2, 0, []) -> SparseMatrix with list-based empty storage
    # Patch B: _new(2, 0, {}) -> SparseMatrix with dict-based empty storage
    
    # These may behave differently when accessing .shape after certain operations,
    # but the most reliable observable difference is in the result of .tolist()
    # because an empty list initialization vs empty dict initialization might affect
    # how the sparse matrix converts to dense form.
    
    # However, .tolist() on a 2x0 matrix should be [[], []] regardless.
    
    # Another idea: the difference appears when the matrix is used in hstack again.
    # Let's do: hstack(result_2x0, two_by_one)
    # For this: result_2x0 is 2x0, two_by_one is 2x1 -> valid row_join, no patched branch.
    # But the internal storage of result_2x0 might affect the performance or behavior
    # of subsequent operations in ways that are observable through timing? No, deterministic only.
    
    # Let's look at the patches again. The difference is in the third argument to _new: [] vs {}
    # In sympy, SparseMatrix._new(rows, cols, data) interprets data differently:
    # - If data is a list, it's treated as a flat list of entries (but for 2x0, list is empty)
    # - If data is a dict, it's treated as a dictionary mapping (i,j) -> value
    
    # The observable difference is in the .get() method or .is_sparse property?
    # But we can't call private methods.
    
    # The most straightforward observable difference is in the string representation
    # or in the result of .as_explicit(), but those are expensive and may not differ.
    
    # Wait, the original problem statement says that in sympy 1.1, hstack of zero-row matrices
    # gives (0,3) instead of (0,6). This suggests the new behavior takes max column count.
    # None of the patches shown implement that logic. So perhaps the correct patch is not among A-D,
    # but we need to distinguish the given patches.
    
    # Looking at patch C: it changes hstack from reduce(kls.row_join, args) to iterative.
    # The difference between reduce and iterative is in error handling order when args are incompatible.
    # But in our mixed case (0x2, 1x3), all patches raise ShapeError.
    
    # The key insight from the diffs: patches A and D are identical, and B is different only in {} vs []
    # So A and D should behave identically, B differently, C differently.
    
    # To distinguish A/D from B: test a case that involves the internal storage difference
    # in a way that affects shape calculation. But shape is determined by rows/cols, not storage.
    
    # Another idea: test col_join instead of row_join, since the patches modify both.
    # And use a case that triggers the col_join patched branch: "if self.rows == 0 and self.cols != other.cols"
    # Example: 0x0.col_join(1x2) -> triggers, creates 0x2 matrix via _new(0, 2, []) or _new(0, 2, {})
    
    # Then, hstack that result with another matrix? Not helpful.
    
    # Let's try to trigger the patched branch and then check the result's type or properties
    # that depend on initialization. The only safe observable is the result of .shape,
    # but that's the same.
    
    # Wait, the problem says "every candidate gave the SAME observable result", meaning
    # the current probe returns the same thing for all. We need to change the input so that
    # they return different things.
    
    # The patches A and B differ only in the third argument to _new: [] vs {}
    # In sympy, SparseMatrix constructed with [] vs {} for the same dimensions may have
    # different behavior when converted to dense or when accessing elements, but for zero-size
    # matrices, it's unlikely.
    
    # However, there's a crucial detail: in patch A and D, the code is:
    #   return self._new(0, other.cols, []).col_join(other)
    # In patch B, it's:
    #   return self._new(0, other.cols, {}).col_join(other)
    
    # The .col_join(other) call on a newly created matrix may behave differently depending
    # on whether the new matrix was created with [] or {}.
    
    # So let's test the col_join patched branch directly with a case that makes the difference visible.
    
    # Create: 0x0.col_join(1x2) -> triggers patched branch
    # Then, on the result (which should be 1x2), call .row_join with a 1x0 matrix
    # But 1x2.row_join(1x0) is valid and should give 1x2.
    
    # Better: test what happens when we call .col_join on the result of the patched branch
    # with a matrix that has different dimensions.
    
    # Actually, the simplest way is to test the exact scenario from the change request
    # but with a twist: use matrices that are not all zero-row, but include a zero-column matrix
    # that will trigger the patched branch during the hstack sequence.
    
    # Recall hstack(M1, M2, M3, M4) for zero-row matrices:
    # - M1 is 0x0, M2 is 0x1: M1.row_join(M2) -> triggers patched branch in A/B
    # - Result is 0x1
    # - Then (0x1).row_join(M3) where M3 is 0x2: no patched branch, just normal row_join -> 0x3
    # - Then (0x3).row_join(M4) where M4 is 0x3: wait, M4 is 0x3, so 0x3.row_join(0x3) -> 0x6? 
    #   But the change request says it returns (0,3), so the new logic is different.
    
    # Given the time, the most reliable way is to test the patched branch directly
    # and then check the result's behavior when used in a context that depends on
    # the internal data structure. The only safe observable is to try to access
    # an element and see if it raises an exception or returns a default, but for
    # zero-size matrices, accessing [0,0] should raise IndexError.
    
    # Let's do this: create the patched result and then call .tolist() on it.
    # For a 0x0 matrix created with [] vs {}, tolist() should be the same: []
    # For a

def probe_efcs_s1_r1_col_join_sparse_vs_dense():
    """O04 [A vs B]: col_join behavior difference between [] and {} initialization for sparse matrices"""
    import sympy as sy
    try:
        # Create sparse matrices with zero-row matrix that has non-zero columns
        # This triggers the patched condition: self.rows == 0 and self.cols != other.cols
        M1 = sy.SparseMatrix(0, 0, [])  # 0x0 matrix with [] initialization
        M2 = sy.SparseMatrix(0, 1, [])  # 0x1 matrix with [] initialization  
        M3 = sy.SparseMatrix(0, 2, [])  # 0x2 matrix with [] initialization
        M4 = sy.SparseMatrix(0, 3, [])  # 0x3 matrix with [] initialization
        # hstack should trigger row_join chain which depends on how col_join handles zero-row matrices
        # But we need to test col_join directly with cases that distinguish [] vs {}
        # Try col_join with zero-row matrix having different column counts than other
        # Patch A uses [] initialization, Patch B uses {} initialization in the _new call
        # So create a zero-row matrix with cols != other.cols and see what shape results
        M_zero = sy.SparseMatrix(0, 0, [])  # 0x0
        M_other = sy.SparseMatrix(2, 1, [1, 1])  # 2x1
        # This will trigger the patched branch in col_join: self.rows == 0 and self.cols != other.cols
        # Since M_zero.cols (0) != M_other.cols (1), the patch applies
        result = M_zero.col_join(M_other)
        return result.shape
    except Exception as e:
        return type(e).__name__

```python
def probe_efcs_s1_r2_col_join_sparse_vs_dense():
    """O04 [A vs B]: col_join behavior difference between [] and {} initialization for sparse matrices"""
    import sympy as sy
    # Create zero-row matrix with non-zero columns to trigger the patched branch
    # where self.rows == 0 and self.cols != other.cols
    # Use M_zero = 0x1 matrix so that self.cols (1) != other.cols (0) for a 2x0 other matrix
    # This ensures the patched condition is met and the _new() call is used
    M_zero = sy.SparseMatrix(0, 1, [])  # 0x1 matrix with [] initialization
    M_other = sy.SparseMatrix(2, 0, [])  # 2x0 matrix - now M_zero.cols (1) != M_other.cols (0)
    # This triggers the patched branch in col_join: self.rows == 0 and self.cols != other.cols
    # Patch A uses [] in _new(0, other.cols, []), Patch B uses {} in _new(0, other.cols, {})
    # The difference manifests when the resulting matrix's internal representation affects shape inference
    # or when the _new constructor with {} vs [] leads to different behavior in subsequent col_join
    # So we do col_join in the reverse order to hit the same patch logic but with different dimensions
    # Actually, let's test the exact scenario from the change request: hstack of zero-row matrices
    # But we need to distinguish [] vs {} in the _new call — those affect SparseMatrix's internal dict/list storage
    # The key is that SparseMatrix._new(0, N, {}) creates a matrix with empty dict storage,
    # while _new(0, N, []) creates one with empty list storage — this affects how row_join/col_join handle them later
    # So instead, test row_join with zero-col matrices, since Patch A and B differ in row_join's _new call too
    # Use zero-col matrix with rows != other.rows to trigger the row_join patch
    M_zero_col = sy.SparseMatrix(1, 0, [])  # 1x0 matrix with [] initialization
    M_other_nonzero_col = sy.SparseMatrix(0, 2, [])  # 0x2 matrix — M_zero_col.rows (1) != M_other_nonzero_col.rows (0)
    # This triggers the row_join patched branch: self.cols == 0 and self.rows != other.rows
    # Patch A uses _new(other.rows, 0, []) -> _new(0, 0, [])
    # Patch B uses _new(other.rows, 0, {}) -> _new(0, 0, {})
    # Then row_join is called on that result, and the internal storage type affects whether
    # the final matrix is considered "empty" in a way that changes shape computation in hstack
    # So let's do the full hstack chain as in the change request, but with matrices that force
    # the patched _new calls to create matrices with different internal representations
    # Use M1 = 0x0, M2 = 0x1, M3 = 0x2, M4 = 0x3 — but construct them with explicit {} or [] to control
    # However, we can't control how they're constructed externally; instead, trigger the patch
    # by having the first matrix in hstack be non-empty but cause intermediate zero-dim matrices
    # Better: directly test the _new call effect by creating the exact matrix that the patch constructs
    # and then checking its type or storage — but we can't inspect internals. So check behavior:
    # SparseMatrix(0, N, {}) and SparseMatrix(0, N, []) both have same shape, but when used in row_join/col_join,
    # their interaction with other zero-dim matrices may differ in whether they are "ignored" or not
    # The original issue shows hstack([0x0, 0x1, 0x2, 0x3]) gives (0,3) in 1.1 vs (0,6) in 1.0
    # So the patches change how zero-width matrices are handled in row_join chains
    # Let's use the exact failing case but with SparseMatrix explicitly to force sparse code path
    M1 = sy.SparseMatrix(0, 0, {})
    M2 = sy.SparseMatrix(0, 1, {})
    M3 = sy.SparseMatrix(0, 2, {})
    M4 = sy.SparseMatrix(0, 3, {})
    # Now hstack should go through row_join chain: M1.row_join(M2).row_join(M3).row_join(M4)
    # The patches change row_join for zero-col matrices, so if any intermediate result has zero cols,
    # the _new call with [] vs {} may affect subsequent joins
    # But all inputs here have zero rows, not zero cols — so row_join's zero-col patch isn't triggered
    # Wait — row_join requires same rows. For zero-row matrices: M1 (0x0) and M2 (0x1) have same rows (0),
    # so row_join is allowed and produces 0x(0+1)=0x1. So no zero-col case.
    # The patches' row_join change is for when self.cols == 0 and self.rows != other.rows
    # So to trigger that, we need self = matrix with cols==0 and rows != other.rows
    # So let's do: M_self = sy.SparseMatrix(1, 0, []) and M_other = sy.SparseMatrix(0, 2, [])
    # Then M_self.row_join(M_other) triggers the patch
    # Patch A: _new(other.rows, 0, []) = _new(0, 0, []) -> SparseMatrix(0,0,[])
    # Patch B: _new(other.rows, 0, {}) = _new(0, 0, {}) -> SparseMatrix(0,0,{})
    # Then .row_join(M_other) is called on that result — but both are 0x0, so joining 0x0 with 0x2
    # gives 0x2. Still same shape.
    # The difference must be in how the _new result's internal storage affects subsequent operations
    # Or in whether the _new call succeeds at all — but both [] and {} are valid for SparseMatrix
    # Looking at SparseMatrix.__init__: it accepts both list and dict for entries
    # So the real difference is likely in how the resulting matrix behaves in further row_join/col_join
    # So let's do a two-step: first create the patched _new result, then use it in another join
    # Step 1: trigger the row_join patch to get a matrix from _new
    M_self = sy.SparseMatrix(1, 0, [])  # 1x0
    M_other_1 = sy.SparseMatrix(0, 2, [])  # 0x2 -> rows differ: 1 vs 0, cols same? no, row_join needs same rows
    # row_join requires same rows, so M_self.rows (1) != M_other_1.rows (0) -> can't row_join
    # So that won't work.
    # Let's trigger the col_join patch instead, which is for self.rows == 0 and self.cols != other.cols
    # So self = 0xN, other = RxM where R>0 and M != N
    # Then patch creates _new(0, other.cols, ...) and col_joins
    # So self = 0x1, other = 2x2 -> self.rows==0, self.cols==1 != other.cols==2 -> triggers
    # Patch A: _new(0, 2, []) -> 0x2 matrix with [] storage
    # Patch B: _new(0, 2, {}) -> 0x2 matrix with {} storage
    # Then .col_join(other) is called: 0x2 col_joined with 2x2 -> should give 2x2
    # Same shape.
    # But perhaps the internal storage affects whether the 0x2 matrix is considered "compatible"
    # for col_join with a 2x2? No, col_join requires same cols, and 0x2 and 2x2 both have 2 cols.
    # So col_join(0x2, 2x2) = (0+2)x2 = 2x2.
    # Still same.
    # The key insight: the difference between [] and {} in _new for SparseMatrix is that
    # SparseMatrix(0, N, []) creates a matrix with entries=[] (list), while SparseMatrix(0, N, {}) creates
    # one with entries={} (dict). When such matrices are used in further operations, their
    # sparsity pattern handling may differ — but shape is same.
    # However, the problem statement says the observable result is the same for all candidates
    # with the current probe, meaning shape is same. So we need a different observable:
    # perhaps the type of the returned matrix, or whether an exception is raised, or the result
    # of some operation on the result.
    # Looking at the patches: both A and B change the same lines but with different literals: [] vs {}
    # So the only way to distinguish is to cause a situation where [] and {} lead to different behavior
    # in SparseMatrix. When does SparseMatrix care about the type of entries?
    # In __getitem__ or when converting to dense? But we can't assume conversion exists.
    # Another idea: the _new method might behave differently when entries is [] vs {} for zero-dim matrices
    # in terms of whether it considers the matrix "empty" in a way that affects hstack logic.
    # But the current probe doesn't use hstack. Let's use hstack with matrices that will cause
    # the patched code to be executed and then check something beyond shape — like the number of stored entries
    # or the result of accessing an element. But we can't access elements of zero-row matrix safely.
    # Let's try to trigger an exception: what if we pass invalid entries to _new? But both [] and {} are valid.
    # Wait — the original change request shows hstack([0x0,0x1,0x2,0x3]) gives (0,3) in 1.1, meaning
    # it's taking the max width? Or the last width? (0,3) suggests it's using the width of the last matrix.
    # So the patches likely change the hstack algorithm to use a different rule for zero-row matrices.
    # Patch C changes hstack to use iterative row_join instead of reduce, which could affect order of operations
    # and thus how zero-matrices are handled.
    # So to distinguish A/B from C, we need a case where reduce vs iterative matters.
    # For example, if row_join is not associative for zero-dim matrices, then reduce(kls.row_join, [A,B,C])
    # vs ((A.row_join(B)).row_join(C)) might differ.
    # So let's test associativity with zero-row matrices:
    # Test: A = 0x0, B = 0x1, C = 0x2
    # Option 1: (A.row_join(B)).row_join(C) -> (0x1).row

def probe_efcs_s2_r1_hstack_single_matrix():
    """PRESERVE: hstack with zero-row matrices of varying column counts should expose differing behavior in null matrix stacking logic"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_efcs_s2_r2_hstack_single_matrix():
    """PRESERVE: hstack with mixed zero-row and zero-col matrices should expose differing behavior in null matrix stacking logic"""
    import sympy as sy
    # Test case that triggers the patched conditions in col_join/row_join:
    # First matrix has 0 rows but non-zero cols, second has non-zero rows but 0 cols
    # This creates ambiguity in stacking order and triggers the new conditional logic
    M1 = sy.Matrix.zeros(0, 2)  # 0 rows, 2 cols
    M2 = sy.Matrix.zeros(3, 0)  # 3 rows, 0 cols
    try:
        result = sy.Matrix.hstack(M1, M2)
        return result.shape
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
