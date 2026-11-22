"""Admin panel (superuser only): view, add, edit and delete users, products and brokers; reload the product CSVs.

Lists use whitelisted search/sort fields; deletes and reloads are POST-only behind a confirm page.
Every change is written to Django's admin LogEntry, and the ladder cache is cleared after product/broker changes.
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.admin.utils import construct_change_message
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import SetPasswordForm
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.decorators import superuser_required
from accounts.models import User
from backoffice.forms import BrokerForm, ProductForm, UserCreateForm, UserEditForm
from core.management.commands.seed import DEMO_USERS
from products import loader, refresh
from products.models import Broker, Product, Snapshot

PAGE_SIZE = 50
DEMO_USERNAMES = {row[0] for row in DEMO_USERS}
RELOAD_ERRORS = (loader.SnapshotError, KeyError, ValueError)


# ---------- helpers ----------

def log(request, obj, flag, message=""):
    LogEntry.objects.log_actions(request.user.pk, [obj], flag, message, single_object=True)


def data_changed():
    """Product/broker data feeds the cached ladders (planner/ladder_service.py); drop them."""
    cache.clear()


def listing(request, queryset, *, search, sorts, default_sort, columns, tiebreak="pk"):
    """Search, sort (whitelisted keys only) and paginate a queryset. Returns template context."""
    q = request.GET.get("q", "").strip()
    if q:
        cond = Q()
        for field in search:
            cond |= Q(**{f"{field}__icontains": q})
        queryset = queryset.filter(cond)
    sort = request.GET.get("sort", default_sort)
    if sort.lstrip("-") not in sorts:
        sort = default_sort
    desc = sort.startswith("-")
    field = sorts[sort.lstrip("-")]
    queryset = queryset.order_by(f"-{field}" if desc else field, *([tiebreak] if tiebreak else []))
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)
    heads = []
    for label, key, *extra in columns:
        head = {"label": label, "num": "num" in extra, "url": None, "arrow": ""}
        if key:
            p = params.copy()
            p["sort"] = f"-{key}" if sort == key else key
            head["url"] = "?" + p.urlencode()
            head["arrow"] = ("▼" if desc else "▲") if sort.lstrip("-") == key else ""
        heads.append(head)
    return {"page": page, "q": q, "heads": heads, "querystring": params.urlencode(), "total": page.paginator.count}


def confirm_delete(request, obj, *, kind, section, back, impact=(), notes=(), on_delete=None):
    if request.method == "POST":
        label = str(obj)
        log(request, obj, DELETION)  # before delete(), while the object still has its pk
        obj.delete()
        if on_delete:
            on_delete()
        messages.success(request, f"{kind} “{label}” deleted.")
        return redirect(back)
    return render(request, "backoffice/confirm.html", {
        "section": section, "title": f"Delete {kind.lower()} “{obj}”?",
        "impact": impact, "notes": notes, "action": "Delete", "danger": True, "cancel": reverse(back),
    })


# ---------- dashboard ----------

@superuser_required
def dashboard(request):
    snapshot = loader.active_snapshot()
    products = Product.objects.filter(snapshot=snapshot)
    counts = {
        "Users": User.objects.count(),
        "Products": products.count(),
        "Banks (issuers)": products.values("issuer").distinct().count(),
        "Brokers": Broker.objects.count(),
    }
    recent = LogEntry.objects.select_related("user", "content_type").order_by("-action_time")[:10]
    return render(request, "backoffice/dashboard.html", {
        "section": "dashboard", "counts": counts, "snapshot": snapshot, "recent": recent,
        "skipped": len(snapshot.report.get("skipped", [])) if snapshot else 0,
    })


# ---------- users ----------

USER_COLUMNS = [("Username", "username"), ("Name", "last_name"), ("Email", "email"), ("Role", "role"),
                ("Bank", None), ("Status", None), ("Last login", "last_login")]


@superuser_required
def user_list(request):
    users = User.objects.select_related("institution")
    role = request.GET.get("role", "")
    if role in User.Role.values:
        users = users.filter(role=role)
    ctx = listing(request, users, search=["username", "email", "first_name", "last_name"],
                  sorts={"username": "username", "last_name": "last_name", "email": "email", "role": "role",
                         "last_login": "last_login"},
                  default_sort="username", columns=USER_COLUMNS)
    return render(request, "backoffice/user_list.html", {
        **ctx, "section": "users", "role": role, "roles": User.Role.choices,
    })


def personal_data_counts(user):
    """Counts only: the content of goals, budgets and transactions is private (plan §3)."""
    return [
        ("goals", user.goals.count()),
        ("planned payments", user.planned_cashflows.count()),
        ("bank imports", user.import_sessions.count()),
        ("broker choices", user.brokers.count()),
    ]


@superuser_required
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        log(request, user, ADDITION, construct_change_message(form, None, True))
        messages.success(request, f"User “{user}” created.")
        return redirect("backoffice:user_list")
    return render(request, "backoffice/form.html", {
        "section": "users", "title": "New user", "form": form, "cancel": reverse("backoffice:user_list"),
    })


@superuser_required
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserEditForm(request.POST or None, instance=user, acting_user=request.user)
    if user.is_superuser:
        # Admin rights are read-only in the panel; deactivating an admin would revoke them.
        form.fields["is_active"].disabled = True
        form.fields["is_active"].help_text = "Admin accounts can't be deactivated here."
    if form.is_valid():
        form.save()
        if form.has_changed():
            log(request, user, CHANGE, construct_change_message(form, None, False))
        messages.success(request, f"User “{user}” saved.")
        return redirect("backoffice:user_list")
    return render(request, "backoffice/user_form.html", {
        "section": "users", "title": f"User “{user.username}”", "form": form, "obj": user,
        "counts": personal_data_counts(user), "cancel": reverse("backoffice:user_list"),
        "is_demo": user.username in DEMO_USERNAMES,
    })


@superuser_required
def user_password(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = SetPasswordForm(user, request.POST or None)
    for field in form.fields.values():
        field.widget.attrs["autocomplete"] = "new-password"
    if form.is_valid():
        form.save()
        if user.pk == request.user.pk:
            update_session_auth_hash(request, user)  # stay logged in after changing your own password
        log(request, user, CHANGE, [{"changed": {"fields": ["password"]}}])
        messages.success(request, f"Password for “{user}” changed.")
        return redirect("backoffice:user_edit", pk=user.pk)
    return render(request, "backoffice/form.html", {
        "section": "users", "title": f"Set password for “{user.username}”", "form": form,
        "cancel": reverse("backoffice:user_edit", args=[user.pk]), "submit": "Set password",
    })


@superuser_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.pk == request.user.pk or user.is_superuser:
        messages.error(request, "You can't delete your own account or another admin account here.")
        return redirect("backoffice:user_edit", pk=user.pk)
    impact = [f"{n} {label}" for label, n in personal_data_counts(user) if n]
    notes = ["This is a demo account: it is recreated with its default password at the next app start."] \
        if user.username in DEMO_USERNAMES else []
    return confirm_delete(request, user, kind="User", section="users", back="backoffice:user_list", impact=impact, notes=notes)


# ---------- products ----------

PRODUCT_COLUMNS = [("Name", "name"), ("Issuer", "issuer"), ("Type", "type"), ("Yield p.a.", "yield_pa", "num"),
                   ("Term", "term_months", "num"), ("Maturity", "maturity_date"), ("Eligible", None)]


@superuser_required
def product_list(request):
    active = loader.active_snapshot()
    snapshots = list(Snapshot.objects.order_by("-loaded_at"))
    try:
        snapshot = next((s for s in snapshots if s.pk == int(request.GET["snapshot"])), active)
    except (KeyError, ValueError):
        snapshot = active
    products = Product.objects.filter(snapshot=snapshot)
    ptype, eligible, issuer = request.GET.get("type", ""), request.GET.get("eligible", ""), request.GET.get("issuer", "")
    if ptype in Product.Type.values:
        products = products.filter(type=ptype)
    if eligible in ("yes", "no"):
        products = products.filter(eligible=eligible == "yes")
    if issuer:
        products = products.filter(issuer=issuer)
    ctx = listing(request, products, search=["name", "issuer", "isin", "product_id"],
                  sorts={"name": "name", "issuer": "issuer", "type": "type", "yield_pa": "yield_pa",
                         "term_months": "term_months", "maturity_date": "maturity_date"},
                  default_sort="issuer", columns=PRODUCT_COLUMNS)
    return render(request, "backoffice/product_list.html", {
        **ctx, "section": "products", "snapshot": snapshot, "snapshots": snapshots,
        "editable": snapshot is not None and snapshot == active, "types": Product.Type.choices,
        "type": ptype, "eligible": eligible, "issuer": issuer,
    })


SNAPSHOT_BANNER = ("Edits apply to the current data snapshot. When the product CSV files change, or you choose "
                   "“Discard product edits” on the Data page, a new snapshot replaces them.")


@superuser_required
def product_edit(request, pk=None):
    active = loader.active_snapshot()
    if pk:
        product = get_object_or_404(Product.objects.select_related("snapshot"), pk=pk)
    elif active is None:
        messages.error(request, "There is no active data snapshot yet. Load the CSV files on the Data page first.")
        return redirect("backoffice:data")
    else:
        product = Product()
    snapshot = product.snapshot if pk else active
    readonly = snapshot != active
    form = ProductForm(None if readonly else (request.POST or None), instance=product, snapshot=snapshot)
    if readonly:
        for field in form.fields.values():
            field.disabled = True
    elif form.is_valid():
        product = form.save()
        data_changed()
        log(request, product, CHANGE if pk else ADDITION, construct_change_message(form, None, not pk))
        messages.success(request, f"Product “{product}” saved.")
        return redirect("backoffice:product_list")
    return render(request, "backoffice/form.html", {
        "section": "products", "form": form, "obj": product if pk else None, "readonly": readonly,
        "title": f"Product “{product.name}”" if pk else "New product",
        "banner": "This product belongs to an inactive snapshot and is read-only." if readonly else SNAPSHOT_BANNER,
        "cancel": reverse("backoffice:product_list"),
        "delete_url": reverse("backoffice:product_delete", args=[pk]) if pk and not readonly else None,
    })


@superuser_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, snapshot=loader.active_snapshot())
    return confirm_delete(request, product, kind="Product", section="products", back="backoffice:product_list",
                          notes=[SNAPSHOT_BANNER.replace("Edits apply", "Deleting applies")], on_delete=data_changed)


@superuser_required
def issuer_list(request):
    """'Banks': issuers are a text field on each product, so this is a read-only grouping."""
    snapshot = loader.active_snapshot()
    issuers = (Product.objects.filter(snapshot=snapshot).values("issuer")
               .annotate(n=Count("pk"), eligible=Count("pk", filter=Q(eligible=True))))
    ctx = listing(request, issuers, search=["issuer"], sorts={"issuer": "issuer", "n": "n"}, default_sort="issuer", tiebreak=None,
                  columns=[("Bank / issuer", "issuer"), ("Products", "n", "num"), ("Eligible", None, "num")])
    return render(request, "backoffice/issuer_list.html", {**ctx, "section": "banks", "snapshot": snapshot})


# ---------- brokers ----------

BROKER_COLUMNS = [("Name", "name"), ("Order fee", "order_fee_fixed", "num"), ("Order fee %", "order_fee_pct", "num"),
                  ("Custody / month", "custody_fee_month", "num"), ("Cash rate", "cash_rate", "num"), ("Users", None, "num"), ("Status", None)]


def csv_broker_names():
    try:
        return {row["broker"] for row in loader.read_csv(loader.source_files(loader.latest_dir())[1]["brokers"])}
    except RELOAD_ERRORS + (OSError,):
        return set()


@superuser_required
def broker_list(request):
    ctx = listing(request, Broker.objects.annotate(users=Count("userbroker")), search=["name"],
                  sorts={"name": "name", "order_fee_fixed": "order_fee_fixed", "order_fee_pct": "order_fee_pct",
                         "custody_fee_month": "custody_fee_month", "cash_rate": "cash_rate"},
                  default_sort="name", columns=BROKER_COLUMNS)
    return render(request, "backoffice/broker_list.html", {**ctx, "section": "brokers"})


@superuser_required
def broker_edit(request, pk=None):
    broker = get_object_or_404(Broker, pk=pk) if pk else Broker()
    form = BrokerForm(request.POST or None, instance=broker)
    if form.is_valid():
        broker = form.save(commit=False)
        broker.locked = True  # keep the panel's values when the CSV is imported again
        broker.save()
        data_changed()
        log(request, broker, CHANGE if pk else ADDITION, construct_change_message(form, None, not pk))
        messages.success(request, f"Broker “{broker}” saved. The CSV import will leave it unchanged.")
        return redirect("backoffice:broker_list")
    return render(request, "backoffice/form.html", {
        "section": "brokers", "form": form, "obj": broker if pk else None,
        "title": f"Broker “{broker.name}”" if pk else "New broker",
        "banner": ("Brokers you save here are marked “edited in panel” and the CSV import leaves them unchanged. "
                   "Use “Reset to CSV values” to undo that."),
        "cancel": reverse("backoffice:broker_list"),
        "delete_url": reverse("backoffice:broker_delete", args=[pk]) if pk else None,
        "reset_url": reverse("backoffice:broker_reset", args=[pk]) if pk and broker.locked else None,
    })


@superuser_required
@require_POST
def broker_reset(request, pk):
    broker = get_object_or_404(Broker, pk=pk)
    broker.locked = False
    broker.save(update_fields=["locked"])
    try:
        files = loader.source_files(loader.latest_dir())[1]
        in_csv = broker.name in {row["broker"] for row in loader.read_csv(files["brokers"])}
        if in_csv:
            loader.load_brokers(files["brokers"], names={broker.name})
    except RELOAD_ERRORS as exc:
        messages.error(request, f"Could not read the brokers CSV: {exc}")
        return redirect("backoffice:broker_edit", pk=pk)
    data_changed()
    log(request, broker, CHANGE, "Reset to CSV values")
    if in_csv:
        messages.success(request, f"“{broker}” reset to the values from the brokers CSV.")
    else:
        messages.info(request, f"“{broker}” isn't in the brokers CSV, so its values stay; it's no longer locked.")
    return redirect("backoffice:broker_edit", pk=pk)


@superuser_required
def broker_delete(request, pk):
    broker = get_object_or_404(Broker, pk=pk)
    links = broker.userbroker_set.count()
    impact = [f"{links} user broker choice(s) are removed"] if links else []
    notes = ["This broker is in the brokers CSV, so it comes back at the next app start or reload."] \
        if broker.name in csv_broker_names() else []
    return confirm_delete(request, broker, kind="Broker", section="brokers", back="backoffice:broker_list", impact=impact, notes=notes,
                          on_delete=data_changed)


# ---------- data (CSV reload) ----------

def disk_status(active):
    """What is in the newest folder in 03_input/products/ compared to the database."""
    try:
        folder = loader.latest_dir()
        kind, files = loader.source_files(folder)
        content_hash = loader.files_hash(files)
    except loader.SnapshotError as exc:
        return {"error": str(exc)}
    match = Snapshot.objects.filter(content_hash=content_hash).first()
    if match and match.is_active:
        state = "current"
    elif match and match.report.get("blocked"):
        state = "blocked"
    else:
        state = "new"
    return {"folder": folder.name, "kind": kind, "state": state, "match": match}


def edits_since(snapshot):
    if snapshot is None:
        return 0
    return LogEntry.objects.filter(content_type__app_label="products", content_type__model="product",
                                   action_time__gte=snapshot.loaded_at).count()


@superuser_required
def data(request):
    active = loader.active_snapshot()
    blocked = Snapshot.objects.filter(report__has_key="blocked").order_by("-loaded_at").first()
    return render(request, "backoffice/data.html", {
        "section": "data", "snapshot": active, "disk": disk_status(active), "blocked": blocked,
        "skipped": active.report.get("skipped", []) if active else [],
        "jumps": active.report.get("review_yield_jumps", []) if active else [],
        "locked": list(Broker.objects.filter(locked=True).values_list("name", flat=True)),
        "edits": edits_since(active), "refresh": refresh.last_refresh(),
    })


def report_load(request, snapshot, created, action, prefix=""):
    """Message and log entry after a snapshot was loaded (CSV reload, discard, refresh)."""
    data_changed()
    locked = Broker.objects.filter(locked=True).count()
    if snapshot.report.get("blocked"):
        text = f"New files were not activated: {snapshot.report['blocked']}. The previous data keeps serving."
        messages.warning(request, prefix + text)
    elif created:
        text = (f"Loaded {snapshot.row_count} products ({snapshot.kind}, as of {snapshot.as_of}); "
                f"{len(snapshot.report.get('skipped', []))} rows skipped. Brokers re-imported, {locked} locked kept.")
        jumps = snapshot.report.get("review_yield_jumps", [])
        if jumps:
            text += f" {len(jumps)} yield jump(s) over 1 pp to review (see below)."
        messages.success(request, prefix + text)
    else:
        text = f"Product files unchanged, nothing to load. Brokers re-imported from CSV, {locked} locked kept."
        messages.info(request, prefix + text)
    log(request, snapshot, CHANGE, f"{action}: {prefix}{text}")


def run_reload(request, force):
    try:
        snapshot, created = loader.load(force=force, demo_only=settings.PRODUCTION)
    except RELOAD_ERRORS as exc:
        detail = f"missing column {exc}" if isinstance(exc, KeyError) else str(exc)
        messages.error(request, f"Reload failed, nothing was changed: {detail}")
        return redirect("backoffice:data")
    report_load(request, snapshot, created, "Discard edits" if force else "Reload")
    return redirect("backoffice:data")


@superuser_required
@require_POST
def data_fetch(request):
    """Fetch new Bund prices, yield curve and €STR (official sources), write a new snapshot folder and load it."""
    if settings.PRODUCTION:  # the hosted demo's disk is read-only: update locally and redeploy
        messages.error(request, "Not available in the hosted demo: update locally and redeploy.")
        return redirect("backoffice:data")
    try:
        info = refresh.run()
    except refresh.RefreshError as exc:
        messages.error(request, f"Update failed: {exc}")
        return redirect("backoffice:data")
    except RELOAD_ERRORS as exc:  # the folder was written, but loading it failed
        detail = f"missing column {exc}" if isinstance(exc, KeyError) else str(exc)
        folder = (refresh.last_refresh() or {}).get("folder", "?")
        messages.error(request, f"New data were written to 03_input/products/{folder}/, but loading them failed "
                                f"(the previous data keep serving): {detail}")
        return redirect("backoffice:data")
    prefix = (f"Fetched {info['bunds']['count']} Bunds as of {info['bunds']['as_of']}, yield curve of "
              f"{info['curve']['date']}, €STR {info['estr']['value']} % ({info['estr']['date']}). ")
    report_load(request, info["snapshot"], info["created"], "Update Bunds & yield curve", prefix)
    return redirect("backoffice:data")


@superuser_required
@require_POST
def data_reload(request):
    return run_reload(request, force=False)


@superuser_required
def data_discard(request):
    if request.method == "POST":
        return run_reload(request, force=True)
    active = loader.active_snapshot()
    edits = edits_since(active)
    return render(request, "backoffice/confirm.html", {
        "section": "data", "title": "Discard product edits and reload from CSV?",
        "impact": [f"{edits} product change(s) made in the panel since this snapshot was loaded are lost"
                   if edits else "All products are rebuilt from the CSV files"],
        "notes": ["Brokers edited in the panel (locked) are kept.",
                  "If the files on disk are new, this is the same as a normal reload."],
        "action": "Discard edits and reload", "danger": True, "cancel": reverse("backoffice:data"),
    })
