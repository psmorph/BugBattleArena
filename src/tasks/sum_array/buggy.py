def sum_array(arr):
    # BUG: multiplies instead of sums
    res = 1
    for x in arr:
        res *= x
    return res
