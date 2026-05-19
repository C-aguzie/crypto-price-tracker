import schedule
import time
from tracker import init_db, run

# runs every 30 minutes 
def start():
    init_db()
    run()  # run once immediately on start
    schedule.every(30).minutes.do(run)

    print("Scheduler running. Ctrl+C to stop.\n")
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    start()
