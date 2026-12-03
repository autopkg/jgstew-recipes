#!/usr/local/autopkg/python
#
# James Stewart @JGStew - 2026
#
# Link:
# - https://github.com/autopkg/jgstew-recipes/blob/main/SharedProcessors/DateTimeFromEpoch.py
#
"""See docstring for DateTimeFromEpoch class

to run this directly from bash, use:

```
PYTHONPATH="../autopkg/Code:SharedProcessors" ./.venv/bin/python <<EOF
from DateTimeFromEpoch import DateTimeFromEpoch
p = DateTimeFromEpoch({"datetime_epoch": "1646850394"})
p.main()
print(p.env)
EOF
```

"""

import datetime

from autopkglib import (  # pylint: disable=import-error,wrong-import-position,unused-import
    Processor,
    ProcessorError,
)

__all__ = ["DateTimeFromEpoch"]

# epoch values with an absolute value at or above this are treated as
# milliseconds when datetime_epoch_unit is "auto". 1e11 seconds is ~year 5138,
# while 1e11 milliseconds is ~1973, so real-world values separate cleanly.
EPOCH_MS_THRESHOLD = 1e11

VALID_UNITS = ("auto", "s", "ms")


class DateTimeFromEpoch(Processor):  # pylint: disable=invalid-name
    """Converts a Unix epoch timestamp (seconds or milliseconds) into a datetime string formatted with strftime, always in UTC."""

    description = __doc__
    input_variables = {
        "datetime_epoch": {
            "required": True,
            "description": (
                "Unix epoch timestamp in seconds or milliseconds, "
                "as an int, float or numeric string"
            ),
        },
        "datetime_strftime": {
            "required": False,
            "default": "%Y-%m-%dT%H:%M:%SZ",
            "description": "the strftime format for the output (default: %Y-%m-%dT%H:%M:%SZ)",
        },
        "datetime_epoch_unit": {
            "required": False,
            "default": "auto",
            "description": (
                "unit of datetime_epoch: auto, s or ms (default: auto). "
                "auto treats values with abs(value) >= 1e11 as milliseconds"
            ),
        },
        "datetime_parsed_name": {
            "required": False,
            "default": "datetime_parsed",
            "description": "the env variable to store output as",
        },
    }
    output_variables = {
        "datetime_parsed_name": {
            "description": "variable datetime parsed result is stored in"
        },
        "datetime_parsed": {"description": "parsed result"},
    }

    def main(self):
        """Execution starts here."""

        datetime_parsed_name = self.env.get("datetime_parsed_name", "datetime_parsed")
        datetime_epoch = self.env.get("datetime_epoch", "")
        datetime_strftime = self.env.get("datetime_strftime", "%Y-%m-%dT%H:%M:%SZ")
        datetime_epoch_unit = (
            str(self.env.get("datetime_epoch_unit", "auto")).strip().lower()
        )

        if datetime_epoch is None or str(datetime_epoch).strip() == "":
            raise ProcessorError("datetime_epoch is missing or empty")

        if datetime_epoch_unit not in VALID_UNITS:
            raise ProcessorError(
                f"datetime_epoch_unit must be one of {VALID_UNITS}, "
                f"got: {datetime_epoch_unit!r}"
            )

        try:
            epoch_value = float(str(datetime_epoch).strip())
        except ValueError as err:
            raise ProcessorError(
                f"datetime_epoch is not numeric: {datetime_epoch!r}"
            ) from err

        unit_used = datetime_epoch_unit
        if unit_used == "auto":
            unit_used = "ms" if abs(epoch_value) >= EPOCH_MS_THRESHOLD else "s"

        seconds = epoch_value / 1000 if unit_used == "ms" else epoch_value

        try:
            result = datetime.datetime.fromtimestamp(
                seconds, tz=datetime.timezone.utc
            ).strftime(datetime_strftime)
        except (OverflowError, OSError, ValueError) as err:
            raise ProcessorError(
                f"datetime_epoch {datetime_epoch!r} (unit: {unit_used}) "
                f"is out of range: {err}"
            ) from err

        self.output(
            f"datetime_epoch: {datetime_epoch} unit: {unit_used} result: {result}"
        )

        self.env["datetime_parsed_name"] = datetime_parsed_name
        self.env[datetime_parsed_name] = result
        self.env["datetime_parsed"] = result

        # add custom output variable definition:
        if datetime_parsed_name and result:
            self.output_variables[datetime_parsed_name] = {
                "description": "custom datetime output",
            }


if __name__ == "__main__":
    PROCESSOR = DateTimeFromEpoch()
    PROCESSOR.execute_shell()
