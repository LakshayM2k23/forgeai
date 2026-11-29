# How the demo documents were produced
Both document sets are LLM-synthesised (Claude), then hand-checked for internal consistency. Prompts used:

**HR set** - "Write three short, realistic HR policy documents for shore staff of a ship-management company (leave policy, travel & expense policy,
code of conduct) as Markdown with `##` section headings and concrete numbers (days, USD limits, deadlines). Then write a fifth-section grievance
procedure. Do NOT mention payroll, salaries or tax anywhere (the brief deliberately asks for payroll so the groundability guard has a gap to catch)."
The grievance procedure was rendered to PDF with `reportlab` to exercise the PDF path.

**Ship-spares set** - "Create a 27-row CSV spares catalogue (part_no, description, category, unit_price_usd, lead_time_days, min_order_qty, supplier_id,
stock_status) for a ship-management company; two supplier terms-of-supply documents (NM01 NordMarine, OP02 OceanParts) with payment, shipping, warranty,
returns terms that DIFFER from each other; and a purchase approval procedure with USD thresholds. Do not include live stock quantities or any ERP
(the brief asks for live ERP stock so the guard has a gap)."
