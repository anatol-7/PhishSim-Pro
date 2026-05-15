#!/usr/bin/env python3
"""
PhishSim Pro Advanced – Entry Point
Ethical phishing simulation and training platform.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from phishsim.core import load_config, send_single_test
from phishsim.campaign import run_campaign
from phishsim.webapp import start_webapp

def main():
    parser = argparse.ArgumentParser(description="PhishSim Pro Advanced")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("send", help="Send a single test email")
    subparsers.add_parser("campaign", help="Run a full phishing campaign using targets.csv")
    subparsers.add_parser("webserver", help="Start the training & tracking web server")
    args = parser.parse_args()
    config = load_config()
    if args.command == "send":
        send_single_test(config)
    elif args.command == "campaign":
        run_campaign(config)
    elif args.command == "webserver":
        start_webapp(config)

if __name__ == "__main__":
    main()
