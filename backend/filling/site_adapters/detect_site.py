"""Works out which application system a page or frame belongs to."""
from filling.site_adapters import greenhouse_adapter, lever_adapter

ADAPTERS = (greenhouse_adapter, lever_adapter)


def adapter_for(url: str):
    """The adapter for this address, or None for a site the app has no special rules for."""
    return next((adapter for adapter in ADAPTERS if adapter.URL.match(url or "")), None)
