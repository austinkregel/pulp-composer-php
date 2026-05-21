from pulpcore.plugin import PulpPluginAppConfig


class PulpComposerPluginAppConfig(PulpPluginAppConfig):
    """Entry point for the pulp_composer plugin."""

    name = "pulp_composer.app"
    label = "composer"
    version = "0.1.0"
    python_package_name = "pulp-composer"
    domain_compatible = True
