# Starter for Day 3: the answers are taken out. Follow the Day 3 sheet and fill in each TODO.
# Read the input selected in Settings.
from pyspark import pipelines as dp
from pyspark.sql import Window, functions as F

SOURCE = ...  # TODO (see the Day 3 sheet)
DATE = "^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$"

# Count failures without removing rows.
RULES = ...  # TODO (see the Day 3 sheet)

@dp.materialized_view()
@dp.expect_all(RULES)
def checked_nem():
    ...  # TODO: write this function (see the Day 3 sheet)
    # Check the date format before parsing market time.
    # TODO: write this part (see the Day 3 sheet)
    # Keep the first reason in this order.
    # Rank valid rows separately so a broken row cannot win.
# Save failures from the complete input.
@dp.materialized_view()
def rejected_nem():
    ...  # TODO: write this function (see the Day 3 sheet)
    # TODO: write this part (see the Day 3 sheet)
# Let the expectation count and remove failures from Silver.
@dp.materialized_view()
@dp.expect_or_drop("good_row", "reject_reason IS NULL")
def silver_nem():
    ...  # TODO: write this function (see the Day 3 sheet)
    # Use the interval start, so midnight belongs to yesterday.
    # TODO: write this part (see the Day 3 sheet)
# Summarise each region and day.
@dp.materialized_view
def gold_daily_nem():
    ...  # TODO: write this function (see the Day 3 sheet)
    # TODO: write this part (see the Day 3 sheet)
