"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model with no fields: the tool accepts no parameters.
    
    This enforces that the AI model cannot specify whose claims to retrieve.
    The employee is determined from request metadata only.
    """
    pass


def _get_expense_claims_for(employee_id: str) -> list[dict]:
    """Read expense_claims.csv and return claims for one employee, newest first.
    
    Args:
        employee_id: The employee ID to filter by (e.g., "E017")
    
    Returns:
        List of claim dictionaries, sorted by submitted_on descending.
        Returns empty list if employee has no claims.
    """
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    claims = []
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == employee_id:
                claims.append(row)
    
    # Sort by submitted_on descending (newest first)
    # YYYY-MM-DD format sorts correctly as strings
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims for the requesting employee.

    Takes no input. Returns a JSON array of the employee's expense claims, newest first.
    
    Each claim includes:
    - claim_id: The claim identifier (e.g., "EXP-0033")
    - employee_id: The employee who submitted it (e.g., "E017")
    - expense_date: When the expense occurred, in YYYY-MM-DD format
    - vendor: Where the expense was incurred
    - category: The type of expense (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: The amount in rupees (as a string, e.g., "4200")
    - status: Current status ("pending" or "approved")
    - decided_by: Who approved it, or empty if pending
    - submitted_on: When the claim was submitted, in YYYY-MM-DD format
    
    Returns only the claims belonging to the requesting employee. If the employee has no claims,
    returns an empty array.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    
    if asker_id is None:
        raise ValueError("Missing asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = _get_expense_claims_for(asker_id)
    
    return json.dumps(claims, ensure_ascii=False)

