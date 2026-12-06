"""Load and prepare the immutable source CSV files."""
import pandas as pd

from .config import DATA_DIR


def load_data(data_dir=DATA_DIR):
    """Load all source tables without changing the CSV files."""
    return {
        "customers": pd.read_csv(data_dir / "customers.csv"),
        "providers": pd.read_csv(data_dir / "providers.csv"),
        "services": pd.read_csv(data_dir / "services.csv"),
        "bookings": pd.read_csv(data_dir / "bookings.csv"),
        "reviews": pd.read_csv(data_dir / "reviews.csv"),
        "availability": pd.read_csv(data_dir / "provider_availability.csv"),
    }


def prepare_data(tables):
    """Apply the notebook's in-memory type conversions and joins."""
    customers, providers, services = tables["customers"], tables["providers"], tables["services"]
    bookings, reviews, availability = tables["bookings"], tables["reviews"], tables["availability"]
    bookings["booked_at"] = pd.to_datetime(bookings.booked_at)
    bookings["scheduled_for"] = pd.to_datetime(bookings.scheduled_for)
    reviews["reviewed_at"] = pd.to_datetime(reviews.reviewed_at)
    providers["areas"] = providers.areas_served.str.split(";")
    providers["verified"] = providers.verified.astype(bool)
    providers = providers.merge(services[["service_id", "service_name"]], on="service_id")
    rev_full = reviews.merge(bookings[["booking_id", "provider_id", "customer_id", "service_id"]], on="booking_id")
    areas = sorted(set(bookings.area) | set(customers.area) | {a for values in providers.areas for a in values})
    service_names = sorted(services.service_name)
    return customers, providers, services, bookings, reviews, availability, rev_full, areas, service_names


customers, providers, services, bookings, reviews, availability, rev_full, AREAS, SERVICE_NAMES = prepare_data(load_data())
