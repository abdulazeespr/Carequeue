"""Add made-up doctors and weekly schedules. Safe to run again: existing names are skipped."""

import asyncio
import datetime as dt
from decimal import Decimal

from app.application import hospital
from app.domain.entities import Schedule
from app.infrastructure.clock import hospital_now
from app.infrastructure.database import SessionLocal
from app.infrastructure.hospital_repository import SqlHospitalRepository

MON_WED_FRI, TUE_THU_SAT, MON_TO_SAT = (0, 2, 4), (1, 3, 5), (0, 1, 2, 3, 4, 5)

# name, specialty, fee, weekdays, from hour, to hour, tokens
DOCTORS = [
    ("Dr. Meera Nair", "Dermatology", 400, MON_WED_FRI, 9, 12, 20),
    ("Dr. Arjun Menon", "Cardiology", 600, TUE_THU_SAT, 10, 13, 15),
    ("Dr. Fathima Rahman", "Pediatrics", 350, MON_TO_SAT, 9, 13, 25),
    ("Dr. Joseph Mathew", "Orthopedics", 500, MON_WED_FRI, 14, 17, 15),
    ("Dr. Lakshmi Pillai", "Gynecology", 500, TUE_THU_SAT, 14, 17, 15),
    ("Dr. Rahul Das", "General Medicine", 250, MON_TO_SAT, 16, 20, 30),
]


async def main() -> None:
    async with SessionLocal() as session:
        repo = SqlHospitalRepository(session)
        existing = {doctor.name for doctor in await repo.list_doctors()}
        for name, specialty, fee, weekdays, start, end, tokens in DOCTORS:
            if name in existing:
                print(f"Skipped {name}: already there")
                continue
            doctor = await hospital.add_doctor(repo, name, specialty, Decimal(fee))
            for weekday in weekdays:
                schedule = Schedule(
                    0, doctor.id, weekday, dt.time(start), dt.time(end), tokens, True
                )
                await hospital.add_schedule(repo, schedule, hospital_now())
            print(f"Added {name} ({specialty})")
        sessions = await repo.list_sessions(hospital_now().date())
        print(f"Doctors: {len(await repo.list_doctors())}, upcoming sessions: {len(sessions)}")


if __name__ == "__main__":
    asyncio.run(main())
