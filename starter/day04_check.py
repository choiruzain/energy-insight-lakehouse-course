# Databricks notebook source
# Starter for Day 4: the answers are taken out. Follow the Day 4 sheet and fill in each TODO.
# Run by the nem_daily Job after the pipeline. A failed check fails the run,
# and the failure alert sends an email.
grid = "workspace.grid."
# TODO: write this part (see the Day 4 sheet)
# Every region has every day from July 2024 to June 2025
# TODO: write this part (see the Day 4 sheet)
# Every day has all 288 five-minute intervals
# TODO: write this part (see the Day 4 sheet)
assert missing.count() == 0, "Some days are missing"
assert short.count() == 0, "Some days are incomplete"
