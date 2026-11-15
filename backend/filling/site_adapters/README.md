# site_adapters

**What lives here:** One file per application system, named `<site>_adapter.py`: its web addresses, its fixed field names, and any control that needs special handling. `detect_site.py` picks the adapter.

**Look here when:** One application system fills worse than generic sites, or a new system needs support.

**Does not belong here:** Rules that apply to every site.
