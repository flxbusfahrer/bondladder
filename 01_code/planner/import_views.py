"""Bank export import: upload → (map columns) → review & estimate → use estimate.

Privacy: the raw file is read in memory and never stored. Transactions are kept
only until the user uses the estimate, deletes them, or 24 hours have passed.
"""
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction as db_transaction
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

import statistics

from planner.models import Budget, ImportSession, StatementSummary, Transaction, suggest_emergency_buffer
from planner import clock
from planner.statements import parsing
from planner.statements.samples import WRITERS as SAMPLE_WRITERS, generate as generate_sample
from planner.statements.categorize import CATEGORIES, GROUP_LABELS, categorize, group_of
from planner.statements.estimate import MIN_MONTHS, Tx, estimate

BLIND_SPOTS = [
    "Refunds and money from friends (e.g. PayPal, Splitwise) count as income.",
    "Credit card bills arrive as one lump sum per month.",
    "Only this account is included. Spending from other accounts or cards is missing.",
]


MAX_FILES = 3  # bank exports per import session (each up to parsing.MAX_ROWS rows)


def _sample_file(name):
    """A fictional bank export in one of the sample layouts, ending today (simulated date included)."""
    if name not in SAMPLE_WRITERS:
        raise Http404
    return SAMPLE_WRITERS[name](generate_sample(end=clock.today()))


def _masked_cell(cell):
    """Unknown layouts are kept until the columns are assigned: text cells lose account numbers, long references and
    e-mail addresses first. Dates and amounts stay readable for the parser."""
    if not isinstance(cell, str) or parsing.parse_date(cell) is not None or parsing.parse_amount(cell) is not None:
        return cell
    return parsing.mask(cell)


def _session(request):
    ImportSession.purge_stale()
    return ImportSession.objects.filter(user=request.user).order_by("-created_at").first()


def _store(session, parsed, file_index):
    """Add parsed transactions; rows already imported from an earlier file are skipped (overlap)."""
    existing = {(t.date, t.amount, t.description) for t in session.transactions.exclude(file_index=file_index)}
    new = [
        Transaction(session=session, date=p.date, amount=p.amount, description=p.description,
                    category=categorize(p.match_text, p.amount), file_index=file_index)
        for p in parsed if (p.date, p.amount, p.description) not in existing
    ]
    Transaction.objects.bulk_create(new)
    return len(parsed) - len(new)


def _finish_parse(request, session, table, mapping):
    try:
        parsed, skipped = parsing.parse_rows(table, mapping)
    except parsing.StatementError as e:
        messages.error(request, str(e))
        return redirect("planner:import_upload")
    if not parsed:
        messages.error(request, "No transactions were found with this column mapping.")
        return redirect("planner:import_upload")
    with db_transaction.atomic():
        session.file_count += 1
        session.pending_table = None
        session.save()
        duplicates = _store(session, parsed, session.file_count)
    note = f"{len(parsed) - duplicates} transactions imported"
    if skipped:
        note += f", {skipped} pending or unreadable rows skipped"
    if duplicates:
        note += f", {duplicates} duplicates from an earlier file ignored"
    messages.success(request, note + ".")
    return redirect("planner:import_review")


@login_required
def upload(request):
    session = _session(request)
    adding = request.GET.get("add") == "1" and session is not None
    if request.method == "POST":
        if adding and session.file_count >= MAX_FILES:
            messages.error(request, f"At most {MAX_FILES} files per import. Use the estimate or start again.")
            return redirect("planner:import_review")
        upload = request.FILES.get("file")
        sample = request.POST.get("sample")
        if sample:
            name, data = sample, _sample_file(sample)
        elif upload is not None:
            name, data = upload.name, upload.read()
        else:
            messages.error(request, "Please choose a file (CSV or XLSX, at most 2 MB).")
            return redirect(request.get_full_path())
        try:
            table = parsing.read_table(name, data)
        except parsing.StatementError as e:
            messages.error(request, str(e))
            return redirect(request.get_full_path())
        if not adding:
            ImportSession.objects.filter(user=request.user).delete()
            session = ImportSession.objects.create(user=request.user)
        mapping = parsing.detect_mapping(table.header)
        if mapping is None:
            session.pending_table = {"header": table.header,
                                     "rows": [[_masked_cell(_jsonable(c)) for c in r] for r in table.rows]}
            session.save()
            return redirect("planner:import_map")
        return _finish_parse(request, session, table, mapping)
    return render(request, "planner/import_upload.html", {
        "step": 2, "adding": adding, "session": session, "samples": list(SAMPLE_WRITERS),
    })


@login_required
def sample_download(request, name):
    """Download a fictional sample export, e.g. to try the upload itself."""
    content_type = "text/csv" if name.endswith(".csv") else \
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    response = HttpResponse(_sample_file(name), content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response


def _jsonable(cell):
    if cell is None or isinstance(cell, (str, int, float)):
        return cell
    return str(cell)


@login_required
def map_columns(request):
    session = _session(request)
    if not session or not session.pending_table:
        return redirect("planner:import_upload")
    header = session.pending_table["header"]
    choices = [("", "—")] + [(str(i), h or f"Column {i + 1}") for i, h in enumerate(header)]
    errors = []
    if request.method == "POST":
        pick = {k: request.POST.get(k, "") for k in ("date", "amount", "debit", "credit", "description", "counterparty")}
        valid = {str(i) for i in range(len(header))}
        index = {k: int(v) if v in valid else None for k, v in pick.items()}
        if index["date"] is None or index["description"] is None:
            errors.append("Please choose the date and the description column.")
        if index["amount"] is None and (index["debit"] is None or index["credit"] is None):
            errors.append("Please choose an amount column, or both a debit and a credit column.")
        if not errors:
            mapping = {**index, "kind": None, "status": None,
                       "counterparty": [index["counterparty"]] if index["counterparty"] is not None else []}
            if mapping["amount"] is not None:
                mapping["debit"] = mapping["credit"] = None
            table = parsing.Table(header, session.pending_table["rows"])
            return _finish_parse(request, session, table, mapping)
    preview = session.pending_table["rows"][:5]
    labels = [
        ("date", "Date"), ("amount", "Amount (signed)"), ("debit", "…or debit (Soll)"),
        ("credit", "…and credit (Haben)"), ("description", "Description / purpose"), ("counterparty", "Payee (optional, not stored)"),
    ]
    fields = [(key, label, request.POST.get(key, "")) for key, label in labels]
    return render(request, "planner/import_map.html", {
        "step": 2, "header": header, "preview": preview, "choices": choices, "fields": fields, "errors": errors,
    })


def _estimate(session):
    txs = [Tx(t.date, t.amount, t.category, t.one_off) for t in session.transactions.all()]
    return estimate(txs, session.savings_continue)


@login_required
def review(request):
    session = _session(request)
    if not session or session.file_count == 0:
        return redirect("planner:import_upload")
    transactions = list(session.transactions.all())
    if request.method == "POST":
        valid = set(CATEGORIES)
        changed = []
        for t in transactions:
            category = request.POST.get(f"cat_{t.pk}", t.category)
            one_off = request.POST.get(f"oneoff_{t.pk}") == "on"
            if category in valid and (category != t.category or one_off != t.one_off):
                t.category, t.one_off = category, one_off
                changed.append(t)
        Transaction.objects.bulk_update(changed, ["category", "one_off"])
        session.savings_continue = request.POST.get("savings_continue") == "yes"
        session.save(update_fields=["savings_continue"])
        messages.success(request, "Estimate updated.")
        return redirect("planner:import_review")

    result = _estimate(session)
    has_savings = any(group_of(t.category) == "savings" for t in transactions)
    return render(request, "planner/import_review.html", {
        "step": 2,
        "session": session,
        "transactions": transactions,
        "estimate": result,
        "min_months": MIN_MONTHS,
        "category_groups": [
            (group_label, [(key, label) for key, (label, g) in CATEGORIES.items() if g == group])
            for group, group_label in GROUP_LABELS.items()
        ],
        "has_savings": has_savings,
        "blind_spots": BLIND_SPOTS,
    })


@login_required
@require_POST
def use_estimate(request):
    session = _session(request)
    if not session:
        return redirect("planner:import_upload")
    result = _estimate(session)
    if not result.enough_data:
        messages.error(request, f"At least {MIN_MONTHS} full months are needed for an estimate.")
        return redirect("planner:import_review")
    try:
        amount = Decimal(request.POST.get("monthly_savings", "")).quantize(Decimal("0.01"))
        if amount < 0:
            raise InvalidOperation
    except InvalidOperation:
        messages.error(request, "Please enter a valid monthly amount (0 or more).")
        return redirect("planner:import_review")

    with db_transaction.atomic():
        budget = Budget.objects.filter(user=request.user).first() or Budget(user=request.user)
        budget.monthly_savings = amount
        budget.method = Budget.Method.ESTIMATED
        budget.estimated_fcf = result.median
        budget.save()
        StatementSummary.objects.update_or_create(user=request.user, defaults={
            "months": [
                {"month": r.month.isoformat(), "income": str(r.income), "fixed": str(r.fixed),
                 "variable": str(r.variable), "savings": str(r.savings), "fcf": str(r.fcf),
                 "by_category": {k: str(v) for k, v in r.by_category.items()}}
                for r in result.months
            ],
            "median": result.median, "low": result.low, "high": result.high,
        })
        ImportSession.objects.filter(user=request.user).delete()
        fixed_costs = Decimal(statistics.median(-m.fixed for m in result.months))
        buffer = suggest_emergency_buffer(request.user, fixed_costs)
    messages.success(request, "Monthly savings set. Your individual transactions have been deleted; only monthly totals are kept.")
    if buffer:
        messages.info(request, f"Based on your fixed costs of about €{fixed_costs:,.0f}/month, we suggest an emergency buffer. See below.")
    return redirect("planner:budget")


@login_required
@require_POST
def delete_bank_data(request):
    ImportSession.objects.filter(user=request.user).delete()
    StatementSummary.objects.filter(user=request.user).delete()
    Budget.objects.filter(user=request.user, method=Budget.Method.ESTIMATED).update(estimated_fcf=None)
    messages.success(request, "All your bank data has been deleted.")
    return redirect("planner:budget")
