"""garage: a minimal, vendor-independent agent platform (Chapter 19).

The car view: the platform is a dealership with a service centre. It keeps a
catalogue of vehicles (agent specs), books trips (jobs), hands each trip to a
workshop bay (a Runner, e.g. the Claude Agent SDK), records everything in a logbook
(the ledger) and refuses trips that would break the customer's fuel budget.
"""

from .contracts import AgentSpec, Event, Job, RunResult, Runner
from .catalog import Catalog, CatalogError
from .ledger import Ledger
from .dispatcher import BudgetExceeded, Dispatcher

__all__ = [
    "AgentSpec", "Event", "Job", "RunResult", "Runner",
    "Catalog", "CatalogError", "Ledger", "Dispatcher", "BudgetExceeded",
]
