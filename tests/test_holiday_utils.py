import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.tables import Base, Client, Holiday
from app.services.holiday_utils import load_holiday_map


class HolidayBillingDefaultsTests(unittest.TestCase):
    def test_bill_defaults_only_apply_to_holidays_without_explicit_rates(self):
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as db:
            client = Client(name="Client", holiday_bill_multiplier=1.5, active=1)
            db.add(client)
            db.flush()
            db.add_all([
                Holiday(date="2024-01-01", name="Default", multiplier_pay=2.0),
                Holiday(date="2024-01-02", name="Global", multiplier_bill=2.0),
                Holiday(date="2024-01-02", name="Client", client_id=client.client_id, multiplier_bill=2.5),
                Holiday(date="2024-01-03", name="Free", multiplier_bill=0.0),
            ])
            db.flush()

            holidays = load_holiday_map(db, client.client_id)

            self.assertEqual(holidays["2024-01-01"], {"bill": 1.5, "pay": 2.0})
            self.assertEqual(holidays["2024-01-02"]["bill"], 2.5)
            self.assertEqual(holidays["2024-01-03"]["bill"], 0.0)
            self.assertNotIn("2024-01-04", holidays)

    def test_missing_client_default_keeps_standard_billing(self):
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as db:
            client = Client(name="Client", active=1)
            db.add(client)
            db.flush()
            db.add(Holiday(date="2024-01-01", name="Holiday", multiplier_pay=1.5))
            db.flush()

            holidays = load_holiday_map(db, client.client_id)
            self.assertEqual(holidays["2024-01-01"].get("bill", 1.0), 1.0)


if __name__ == "__main__":
    unittest.main()