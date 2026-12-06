"""The notebook's 13 acceptance cases, expressed as independent pytest tests."""
from sahulat.config import CUTOFF
from sahulat.data import bookings, providers
from sahulat.recommender import HIST_ALL, STATS_ALL, recommend
from sahulat.storage import safe_recommend


def uncovered_pair():
    coverage = providers.explode("areas").groupby(["service_name", "areas"]).size()
    from sahulat.data import AREAS, SERVICE_NAMES
    return next((service, area) for service in SERVICE_NAMES for area in AREAS if (service, area) not in coverage.index)


def test_normal_electrician_dha():
    result = safe_recommend("Electrician", "DHA", k=5); frame = result["results"]
    assert result["status"] == "ok" and len(frame) > 0 and frame.score.is_monotonic_decreasing
    assert all("DHA" in providers.set_index("provider_id").loc[provider, "areas"] for provider in frame.provider_id)


def test_personalised_customer():
    for (customer, provider), value in HIST_ALL.items():
        if value == 1.0:
            row = STATS_ALL.loc[provider]; frame = recommend(row.service_name, row.areas[0], customer_id=customer, k=20)["results"]
            if provider in set(frame.provider_id):
                assert frame.set_index("provider_id").loc[provider, "c_personal"] > 0; return
    assert False, "no liked pair found"


def test_date_filter():
    result = safe_recommend("Plumber", "Clifton", date="2026-12-08", k=5)
    assert result["status"] == "ok" and result["results"].why.str.contains("open slot").all()


def test_invalid_service_name(): assert safe_recommend("Astronaut", "DHA")["status"] == "invalid_input"
def test_invalid_area(): assert safe_recommend("Plumber", "Mars")["status"] == "invalid_input"
def test_invalid_k_zero(): assert safe_recommend("Plumber", "DHA", k=0)["status"] == "invalid_input"
def test_empty_service_text(): assert safe_recommend("  ", "DHA")["status"] == "invalid_input"


def test_uncovered_service_area():
    service, area = uncovered_pair(); assert safe_recommend(service, area)["status"] == "empty"


def test_unknown_customer_cold_start():
    result = safe_recommend("Plumber", "DHA", customer_id="C99999")
    assert result["status"] == "ok" and len(result["warnings"]) == 1


def test_date_outside_availability_window(): assert safe_recommend("Plumber", "DHA", date="2026-12-25")["status"] == "empty"
def test_case_and_spacing_matching(): assert safe_recommend("ELECTRICIAN", "  dha ")["status"] == "ok"


def test_outside_area_option():
    service, area = uncovered_pair(); result = safe_recommend(service, area, allow_outside_area=True)
    assert result["status"] == "ok" and result["results"].why.str.contains("does NOT list").all()


def test_no_train_test_leakage():
    train = bookings[bookings.booked_at < CUTOFF]
    test = bookings[(bookings.booked_at >= CUTOFF) & (bookings.status == "Completed")]
    assert train.booked_at.max() < CUTOFF <= test.booked_at.min()
    assert not set(train.booking_id) & set(test.booking_id)
