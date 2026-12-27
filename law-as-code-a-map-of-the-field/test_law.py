"""Three properties one might expect of the law. All three tests fail, and that is the point."""

from hypothesis import assume, given, settings
from hypothesis import strategies as st
from law import kept, splitting, taxable

income = st.integers(0, 300_000)
gain = st.integers(0, 20_000)
S = settings(max_examples=20_000, deadline=None, derandomize=True, database=None)


@S
@given(income, gain, gain)
def test_more_gain_never_leaves_less(income, a, b):
    assume(a <= b)
    assert kept(income, a) <= kept(income, b)


@S
@given(income, gain, gain)
def test_two_calendar_years_change_nothing(income, a, b):
    # same income in both years; half the sale moves into January
    assert kept(income, a) + kept(income, b) <= kept(income, a + b)


@S
@given(st.integers(0, 300_000), gain, gain)
def test_two_owners_change_nothing(joint, a, b):
    # couple, joint assessment: one realises everything vs. each a part
    one = splitting(joint + taxable(a + b))
    two = splitting(joint + taxable(a) + taxable(b))
    assert one == two
