"""
Define Global Bases for Model Mixins

-
"""

__all__: list[str] = [
    "ModelMixin",
    "GrokMixin",
    "GeminiMixin",
    "DummyMixin",
]

from typing import ClassVar as _ClassVar

from pydantic import BaseModel as _BaseModel

from . import model as _pm

#  LINE: -- Empty Base -- -- - -- -- - -- -- - -- -- - -- -- - -- --


class ModelBase: ...


class GrokBase: ...


class GeminiBase: ...


class DummyBase: ...


#  LINE: -- Core Attrs -- -- - -- -- - -- -- - -- -- - -- -- - -- --


class ModelCore(ModelBase):
    provider: _ClassVar[_pm.Provider]
    model_enum: _ClassVar[type[_pm.Model]]


class GrokCore:
    provider: _ClassVar[_pm.Provider] = _pm.Provider.XAI
    model_enum: _ClassVar[type[_pm.Model]] = _pm.Grok


class GeminiCore:
    provider: _ClassVar[_pm.Provider] = _pm.Provider.GOOGLE
    model_enum: _ClassVar[type[_pm.Model]] = _pm.Gemini


class DummyCore:
    provider: _ClassVar[_pm.Provider] = _pm.Provider.DUMMY
    model_enum: _ClassVar[type[_pm.Model]] = _pm.DummyModel


#  LINE: -- _BaseModel with Core Attrs -- -- - -- -- - -- -- - -- -- - -- -- - -- --


class ModelMixin(ModelCore, _BaseModel, frozen=True):
    pass


class GrokMixin(GrokCore, ModelMixin):
    pass


class GeminiMixin(GeminiCore, ModelMixin):
    pass


class DummyMixin(DummyCore, ModelMixin):
    pass
