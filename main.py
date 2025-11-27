import os
import logging
import time
from threading import Event

from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler

from mhrs_client import check_and_book_appointment

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s"
)

app = Flask(__name__)
stop_event = Event()

@app.route("/")
def health():
    return "MHRS bot çalışıyor 🩺", 200

def scheduled_job():
    try:
        logging.info("Randevu kontrolü başlatılıyor...")
        check_and_book_appointment()
        logging.info("Randevu kontrolü tamamlandı.")
    except Exception as e:
        logging.exception(f"Randevu kontrolü sırasında hata oluştu: {e}")

def create_scheduler():
    scheduler = BackgroundScheduler(timezone="Europe/Istanbul")
    interval_seconds = int(os.environ.get("CHECK_INTERVAL_SECONDS", "60"))
    scheduler.add_job(
        scheduled_job,
        "interval",
        seconds=interval_seconds,
        id="mhrs_job",
        replace_existing=True
    )
    return scheduler

def main():
    scheduler = create_scheduler()
    scheduler.start()
    logging.info("Scheduler başlatıldı.")

    port = int(os.environ.get("PORT", "8000"))
    host = "0.0.0.0"

    try:
        logging.info(f"Flask server {host}:{port} üzerinde başlatılıyor...")
        app.run(host=host, port=port)
    except KeyboardInterrupt:
        logging.info("Kapatma isteği alındı, scheduler durduruluyor...")
    finally:
        stop_event.set()
        scheduler.shutdown()

if __name__ == "__main__":
    main()
