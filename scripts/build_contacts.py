"""Build Target Contacts (template columns) for the top five accounts.

Input:  data/contacts.csv (one hand-picked contact per company, each with a public source and a second source;
        raw search results in input/clay-search/ and input/zoominfo-contacts/)
Checks: the five companies are exactly the top five in data/priority_order.csv, in the same order.
Output: output/Target_Contacts.csv and output/Target_Contacts.xlsx
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = lambda *x: os.path.join(ROOT, *x)
acc = {r["Domain"]: r for r in csv.DictReader(open(P("output", "Target_Accounts.csv")))}
top = [r["domain"] for r in csv.DictReader(open(P("data", "priority_order.csv")))][:5]
rows = list(csv.DictReader(open(P("data", "contacts.csv"))))
assert [r["domain"] for r in rows] == top, f"contacts {[r['domain'] for r in rows]} != top five {top}"
cols = ["Contact name", "Company", "Job title", "Contact source URL", "Contact selection rationale",
        "Work email (optional)", "Email source URL (if applicable)", "Email verification status (if applicable)"]
out = [{"Contact name": r["contact_name"], "Company": acc[r["domain"]]["Company name"], "Job title": r["job_title"],
        "Contact source URL": r["contact_source_url"],
        "Contact selection rationale": f'{r["rationale"]} Second source: {r["second_source"]}. Alternate: {r["alternate"]}.',
        "Work email (optional)": r.get("work_email", ""), "Email source URL (if applicable)": r.get("email_source", ""),
        "Email verification status (if applicable)": r.get("email_status", "") or "Unknown"} for r in rows]
with open(P("output", "Target_Contacts.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(out)
try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = "Target Contacts"; ws.append(cols)
    for r in out:
        ws.append([r[c] for c in cols])
    for i, wd in enumerate([20, 14, 28, 42, 90, 24, 24, 18], 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = wd
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F"); c.alignment = Alignment(wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"; wb.save(P("output", "Target_Contacts.xlsx"))
except ImportError:
    print("openpyxl not installed: CSV written, xlsx skipped")
print(f"{len(out)} contacts written")
