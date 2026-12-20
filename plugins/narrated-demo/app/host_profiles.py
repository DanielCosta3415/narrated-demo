"""Fixed fictional PT-BR presenters. No user-supplied identity registration."""
from typing import NamedTuple

import neural_face
from studio import require


class Host(NamedTuple):
    name: str
    kind: str
    portrait: str
    disclosure: str


DORA = Host("Dora", "synthetic_dora_ptbr", neural_face.PORTRAIT, "APRESENTADORA SINTÉTICA")
ALEX = Host("Alex", "synthetic_alex_ptbr",
            "3116792ab58444cc7ed7b98b44ec672428f0b9f8643479bbd8fa3fbc16bbacfa",
            "APRESENTADOR SINTÉTICO")
HOSTS = (DORA, ALEX)


def select(name):
    for host in HOSTS:
        if name == host.name:
            return host
    raise ValueError("Only synthetic Dora or Alex")


def from_receipt(info):
    for host in HOSTS:
        if info.get("kind") == host.kind:
            require(info.get("portrait_sha256") == host.portrait, "Wrong presenter portrait")
            return host
    raise ValueError("Unknown PT-BR presenter")
