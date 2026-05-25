# Helpdesk Lite — Odoo 18 Custom Module

A lightweight support ticket management module for Odoo 18. Installable as a standalone app with role-based access, Kanban workflow, SLA deadline tracking, and a close-ticket wizard.

![Odoo](https://img.shields.io/badge/Odoo-18.0-714B67?style=flat&logo=odoo&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-LGPL--3-green?style=flat)

---

## Features

- **Ticket management** — Create, assign, and track support tickets with a sequence-based reference (HD/2025/00001)
- **Kanban workflow** — Drag tickets across configurable stages (New → In Progress → Waiting → Resolved)
- **Priority levels** — Four levels (Low / Medium / High / Critical) with visual indicators
- **SLA deadlines** — Set a deadline per ticket; overdue tickets are highlighted in red in list and kanban views
- **Tags** — Colour-coded many2many tags for categorisation
- **Close wizard** — Agents close tickets via a wizard that requires resolution notes, stamped to the chatter
- **Reopen** — Managers can reopen resolved tickets with one click
- **Chatter & activities** — Full mail.thread integration for internal notes and follower notifications
- **Role-based access** — Helpdesk Agent (create/edit own) and Helpdesk Manager (full access + configuration)
- **Days open** — Computed field showing how long a ticket has been open

---

## Module Structure

```
helpdesk_lite/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── helpdesk_ticket.py   # Core ticket model (mail.thread, mail.activity.mixin)
│   ├── helpdesk_stage.py    # Kanban stages with ticket count
│   └── helpdesk_tag.py      # Many2many tags
├── wizards/
│   ├── ticket_close_wizard.py          # TransientModel — close with resolution
│   └── ticket_close_wizard_views.xml
├── views/
│   ├── helpdesk_ticket_views.xml  # Form, list, kanban, search, actions
│   ├── helpdesk_stage_views.xml
│   └── helpdesk_menu.xml
├── data/
│   ├── helpdesk_sequence.xml      # HD/YYYY/00001 sequence
│   └── helpdesk_stage_data.xml    # Default stages (noupdate="1")
└── security/
    ├── helpdesk_security.xml      # Groups: Agent, Manager
    └── ir.model.access.csv
```

---

## Installation

1. Copy the `helpdesk_lite` folder into your Odoo `addons` directory (or a custom addons path).
2. Restart Odoo and enable developer mode.
3. Go to **Apps** → **Update Apps List**.
4. Search for **Helpdesk Lite** and click **Install**.

---

## Usage

| Role | Permissions |
|---|---|
| Helpdesk Agent | Create tickets, update status, close tickets |
| Helpdesk Manager | All agent permissions + delete, configure stages |

**Workflow:**

1. An agent creates a ticket — it gets a unique reference (`HD/2025/00001`) and lands in the **New** stage.
2. The agent assigns it, sets priority and an optional SLA deadline, then moves it through stages via the Kanban board or statusbar.
3. When resolved, the agent clicks **Close Ticket** → enters resolution notes in the wizard → ticket moves to **Resolved** and the chatter is updated.
4. A manager can reopen any closed ticket if needed.

---

## Technical Highlights

- `mail.thread` + `mail.activity.mixin` for full chatter integration
- `_read_group_stage_ids` to display all stages in kanban even when empty
- `@api.model_create_multi` for batch-safe sequence assignment on create
- `noupdate="1"` on stage seed data so customisations survive module upgrades
- Computed `is_overdue` and `days_open` fields without storing (always fresh)
- `ir.sequence` with yearly prefix (`HD/%(year)s/`)

---

## License

LGPL-3 — free to use, modify, and distribute.
