# coding: utf-8
from __future__ import absolute_import

from dataclasses import dataclass


@dataclass(frozen=True)
class RegisterDefinition(object):
    address: int
    key: str
    name: str
    value_type: str
    scale: float
    unit: str


@dataclass(frozen=True)
class LiveValue(object):
    address: int
    name: str
    value: object
    unit: str
    raw: object


@dataclass(frozen=True)
class WorkMode(object):
    raw: int
    label: str
