"""Dependencies between modules, derived from what each one requires and publishes. Pure: it returns text.

Alternative methods may publish the same output (a project chooses one), so a requirement can have several
publishers here; the run itself refuses duplicates among the modules of one project.
"""


def depends_on(manifests):
    """For every module, the modules that publish what it requires or reads optionally (never itself)."""
    publishers = {}
    for manifest in manifests:
        for name in manifest.publishes:
            publishers.setdefault(name, set()).add(manifest.id)
    return {manifest.id: sorted(set().union(*(publishers.get(name, set())
                                              for name in (*manifest.requires, *manifest.optional))) - {manifest.id})
            for manifest in manifests}


def order(manifests):
    """Module ids with every dependency before its dependants; ties by id, a cycle is left at the end."""
    pending = depends_on(manifests)
    ordered = []
    while pending:
        ready = sorted(m for m, needs in pending.items() if not set(needs) - set(ordered))
        if not ready:
            ready = sorted(pending)
        ordered.extend(ready)
        pending = {m: needs for m, needs in pending.items() if m not in ready}
    return ordered


def lines(manifests):
    """One line per module in execution order: its maturity and the modules it depends on."""
    dependencies = depends_on(manifests)
    by_id = {manifest.id: manifest for manifest in manifests}
    return [f"{module_id} [{by_id[module_id].maturity}] <- {', '.join(dependencies[module_id]) or 'nothing'}"
            for module_id in order(manifests)]
