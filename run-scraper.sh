#!/bin/bash
# Nickberg Terminal - Scheduled Scraper
# Normal logging goes to logs/bot.log (rotated by the app). Only stderr
# (crashes/tracebacks) lands in scraper.log, so it stays small.
cd /home/nick/nickberg-terminal
source /home/nick/miniconda3/bin/activate
python src/main.py run > /dev/null 2>> logs/scraper.log
