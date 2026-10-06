"""Explicitly launched local worker; no autostart/service installation."""
import argparse
import time
from pathlib import Path
from .dashboard import Dashboard, ROOT
from .errors import FoundationError


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--once',action='store_true')
    args=parser.parse_args()
    app=Dashboard(args.root)
    try:
        while True:
            try:
                result=app.scheduler.tick()
                if result:print(result['id'],result['state'],flush=True)
            except FoundationError as exc:
                print('Worker stopped:',exc.code,flush=True)
                break
            if args.once:break
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        app.sessions.close()
        app.store.close()


if __name__=='__main__':main()
