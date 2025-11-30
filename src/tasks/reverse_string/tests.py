from solution import reverse_string

def assert_eq(a, b):
    if a != b:
        raise AssertionError(f"{a} != {b}")

def run_tests():
    assert_eq(reverse_string("abc"), "cba")
    assert_eq(reverse_string(""), "")
    assert_eq(reverse_string("a"), "a")

if __name__ == "__main__":
    run_tests()
    print("ALL PASSED")
