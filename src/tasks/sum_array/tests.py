from solution import sum_array

def assert_eq(a, b):
    if a != b:
        raise AssertionError(f"{a} != {b}")

def run_tests():
    assert_eq(sum_array([1, 2, 3]), 6)
    assert_eq(sum_array([]), 0)
    assert_eq(sum_array([-1, 2]), 1)

if __name__ == "__main__":
    run_tests()
    print("ALL PASSED")
