from datetime import datetime

from portal.application.ports import Clock


class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now().replace(microsecond=0)
