"""
Social listening agent (FR-2).
Background thread that polls SocialSignal rows and updates per-report velocity.
In production this would be replaced by a real-time WebSurfer agent stream.
"""
import threading
import time
from datetime import datetime, timedelta, timezone
from sqlmodel import select

from app.db import get_session
from app.models import SocialSignal, Report


class SocialListener(threading.Thread):
    def __init__(self, poll_interval: float = 1.0):
        super().__init__(daemon=True)
        self.poll_interval = poll_interval
        self.running = False

    def run(self) -> None:
        self.running = True
        while self.running:
            try:
                self.scan()
            except Exception:
                pass  # never let a scan error crash the listener
            time.sleep(self.poll_interval)

    def scan(self) -> None:
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=1)
        with get_session() as session:
            signals = session.exec(
                select(SocialSignal).where(SocialSignal.timestamp >= cutoff)
            ).all()

            counts: dict[int, int] = {}
            for s in signals:
                if s.report_id is not None:
                    counts[s.report_id] = counts.get(s.report_id, 0) + 1

            for rid, cnt in counts.items():
                r = session.get(Report, rid)
                if r:
                    r.velocity = float(min(cnt / 10.0, 1.0))
                    session.add(r)

            if counts:
                session.commit()

    def stop(self) -> None:
        self.running = False
