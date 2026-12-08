"""Domain classes for Formula 1 drivers, teams, circuits and races.

Each class mirrors one table in ``data/cleaned/`` (see the column
guide in ``data/README.md``), but none of them reads files: they only
hold values and answer simple questions about them. Building objects
from the CSV files is the job of the loader.

Import the classes from this package::

    from f1_championship_analyzer.models import Driver, RaceResult
"""

from f1_championship_analyzer.models.circuit import Circuit
from f1_championship_analyzer.models.driver import Driver
from f1_championship_analyzer.models.race import Race
from f1_championship_analyzer.models.result import RaceResult
from f1_championship_analyzer.models.team import Team

__all__ = ["Circuit", "Driver", "Race", "RaceResult", "Team"]
