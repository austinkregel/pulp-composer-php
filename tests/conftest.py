"""
Shared pytest configuration.

Set ``PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`` when running tests so setuptools
``pytest11`` entry points from pulpcore / other Pulp plugins do not load
(their functional plugins expect a full stack and can break plain unit runs).
"""
