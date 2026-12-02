"""
Collect different smaller Commands

.
"""

__all__: list[str] = [
    "config_details",
    "init",
    "model_display",
    "rules",
]

from itertools import product

# TODO: set imports to _private or make sub-package again
from sstcore import printer
from sstcore.console import sargs
from typer import Context

from ...data.dag import PromptTransitionRules, ResponseTransitionRules
from ...data.operator._iret_camp_folder_setup import create_new_base
from ...system.config import SachmisConfig
from . import _args, _scroll


def init(ctx: Context, name: _args.Name = ""):
    """Create new Camp with Forest and Local Data Structure"""
    config: SachmisConfig = ctx.obj["config"]
    name: str = name or config.names.camp_dir
    create_new_base(ctx.obj["system"], name)


def model_display():
    """Show all models of all providers"""
    _scroll.model_table()


def rules():
    """Show Prompt / Response Relationship and Transitions"""
    # LATER: check when that is useful, beside the beautiful scroll

    def _explain(rule: type):
        printer.title(name := rule.__name__)
        printer.header(
            title=rule.__doc__ or "NoRule",
            topic=name,
            text_style="white",
        )

    _explain(PromptTransitionRules)
    _explain(ResponseTransitionRules)

    for prompt, response in list(
        product(PromptTransitionRules, ResponseTransitionRules)
    ):
        r_pr1: bool = prompt.valid_ancestor(response)
        r_pr2: bool = response.valid_successor(prompt)
        if r_pr1 != r_pr2:
            printer(f"{r_pr1=}-{r_pr2=}")
            printer.danger("Inconsistent TransitionRules!")

        _scroll.conversation_transition_result(
            prompt, response, result=r_pr1, from_prompt=False
        )

        r_rp1: bool = prompt.valid_successor(response)
        r_rp2: bool = response.valid_ancestor(prompt)
        if r_rp1 != r_rp2:
            printer(f"{r_rp1=}-{r_rp2=}")
            printer.danger("Inconsistent TransitionRules!")

        _scroll.conversation_transition_result(
            prompt, response, result=r_rp1, from_prompt=True
        )


def config_details(ctx: Context, write_config: sargs.Write = False):
    """Print config() to Console, optional override json settings"""
    # LATER: merge with tools.config, attach or replace
    config: SachmisConfig = ctx.obj["config"]
    printer(config.settings)
    printer(config.paths.dot_env)
    printer(config.settings.file)

    if write_config:
        config.save_settings()
