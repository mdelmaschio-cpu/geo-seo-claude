"""Tests for SIA 102:2014 architect fee calculator."""

import math
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from sia102_calculator import calculate, _interpolate_n, PHASES, DIFFICULTY


class TestInterpolateN:
    def test_exact_table_value_100k(self):
        assert _interpolate_n(100_000) == pytest.approx(15.0)

    def test_exact_table_value_1m(self):
        assert _interpolate_n(1_000_000) == pytest.approx(8.5)

    def test_exact_table_value_10m(self):
        assert _interpolate_n(10_000_000) == pytest.approx(5.8)

    def test_below_minimum_clamps(self):
        assert _interpolate_n(1_000) == _interpolate_n(50_000)

    def test_above_maximum_clamps(self):
        assert _interpolate_n(999_999_999) == _interpolate_n(200_000_000)

    def test_midpoint_is_between_neighbors(self):
        # At 750k (between 500k=10% and 1M=8.5%) n must be between those values
        n = _interpolate_n(750_000)
        assert 8.5 < n < 10.0

    def test_monotonically_decreasing(self):
        costs = [100_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000]
        rates = [_interpolate_n(c) for c in costs]
        for a, b in zip(rates, rates[1:]):
            assert a > b


class TestCalculate:
    def test_basic_formula(self):
        bk = 1_000_000
        r = calculate(bk, difficulty=3)
        n = _interpolate_n(bk)
        z = DIFFICULTY[3][1]  # 1.00
        expected_total = n / 100 * bk * z
        assert r.total_fee == pytest.approx(expected_total)

    def test_base_fee_times_z_equals_total(self):
        r = calculate(2_000_000, difficulty=4)
        assert r.total_fee == pytest.approx(r.base_fee * r.z)

    def test_difficulty_3_z_is_1(self):
        r = calculate(1_000_000, difficulty=3)
        assert r.z == pytest.approx(1.0)
        assert r.base_fee == pytest.approx(r.total_fee)

    def test_higher_difficulty_higher_fee(self):
        fees = [calculate(3_000_000, difficulty=d).total_fee for d in range(1, 7)]
        for a, b in zip(fees, fees[1:]):
            assert a < b

    def test_phases_sum_to_100_pct(self):
        r = calculate(5_000_000, difficulty=3)
        assert sum(p.percentage for p in r.phases) == 100

    def test_phase_fees_sum_to_total(self):
        r = calculate(5_000_000, difficulty=3)
        assert sum(p.fee for p in r.phases) == pytest.approx(r.total_fee)

    def test_selected_phases_subset(self):
        r = calculate(5_000_000, difficulty=3, selected_phases=["31", "32", "51", "52"])
        codes = [p.code for p in r.phases]
        assert sorted(codes) == sorted(["31", "32", "51", "52"])

    def test_selected_phases_fees_correct(self):
        r = calculate(5_000_000, difficulty=3, selected_phases=["52"])
        # Phase 52 = 30% of total fee
        assert r.phases[0].fee == pytest.approx(r.total_fee * 0.30)

    def test_invalid_difficulty_raises(self):
        with pytest.raises(ValueError, match="difficoltà"):
            calculate(1_000_000, difficulty=0)

    def test_invalid_bk_raises(self):
        with pytest.raises(ValueError, match="Bk"):
            calculate(-1, difficulty=3)

    def test_zero_bk_raises(self):
        with pytest.raises(ValueError):
            calculate(0, difficulty=3)

    def test_large_project_5m(self):
        # 5M CHF, difficulty 3 (z=1.00) → n≈6.5% → fee≈325'000 CHF
        r = calculate(5_000_000, difficulty=3)
        assert 300_000 < r.total_fee < 360_000

    def test_small_project_200k(self):
        # 200k CHF, difficulty 3 → n≈12.5% → fee≈25'000 CHF
        r = calculate(200_000, difficulty=3)
        assert 20_000 < r.total_fee < 30_000

    def test_n_pct_stored_in_result(self):
        r = calculate(1_000_000)
        assert r.n_pct == pytest.approx(_interpolate_n(1_000_000))

    def test_result_difficulty_label(self):
        r = calculate(1_000_000, difficulty=3)
        assert r.difficulty_label == "Normale"

    def test_phase_codes_match_global_phases_order(self):
        r = calculate(1_000_000, difficulty=3)
        global_codes = [p[0] for p in PHASES]
        result_codes = [p.code for p in r.phases]
        assert result_codes == global_codes


class TestPhasesConstant:
    def test_all_eight_phases_defined(self):
        assert len(PHASES) == 8

    def test_phases_sum_100(self):
        assert sum(p[2] for p in PHASES) == 100

    def test_dl_phase_is_largest(self):
        # Direzione lavori (52) should be the largest phase at 30%
        pct_by_code = {code: pct for code, _, pct in PHASES}
        assert pct_by_code["52"] == max(pct_by_code.values())
