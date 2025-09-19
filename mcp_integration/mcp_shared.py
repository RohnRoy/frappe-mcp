import json
import frappe
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Frappe MCP Shared")

# ---------- Resources ----------
@mcp.resource("doctype://{doctype}")
def doctype_schema(doctype: str) -> str:
    """Return DocType meta as JSON."""
    meta = frappe.get_meta(doctype).as_dict(no_default_fields=False)
    return json.dumps(meta, default=str)

# ---------- Tools ----------
@mcp.tool()
def get_doc(doctype: str, name: str) -> dict:
    """Fetch a document by doctype & name."""
    doc = frappe.get_doc(doctype, name)
    return doc.as_dict()

@mcp.tool()
def insert_doc(doctype: str, data: dict) -> dict:
    """Insert a document and commit."""
    doc = frappe.get_doc({ "doctype": doctype, **data })
    doc.insert()
    frappe.db.commit()
    return {"name": doc.name, "doctype": doctype}

@mcp.tool()
def update_doc(doctype: str, name: str, updates: dict) -> dict:
    """Update fields of a document and commit."""
    doc = frappe.get_doc(doctype, name)
    for k, v in (updates or {}).items():
        setattr(doc, k, v)
    doc.save()
    frappe.db.commit()
    return {"name": doc.name, "updated": list(updates.keys())}
