from collections.abc import Iterator

from sstcore.port.solid import BaseEnum


class SachmisEnum(BaseEnum):
    # IDEA: SachmisEnumMeta(SstEnumeta)??
    """Root enum for sachmis with scoped EnumField hydration."""

    @classmethod
    def iter_concrete(cls) -> Iterator[type[SachmisEnum]]:
        stack: list[type[SachmisEnum]] = [cls]
        seen: set[type[SachmisEnum]] = set()
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            if len(current) > 0:
                yield current
            stack.extend(current.__subclasses__())

    @classmethod
    def validate_subtree(cls, *, strict: bool = False) -> None:
        """Hydrate & validate EnumFields on all concrete subclasses of cls."""
        for enum_cls in cls.iter_concrete():
            if enum_cls._enum_fields_:
                enum_cls.validate_fields(strict=strict)

    @classmethod
    def subtree_ready(cls) -> bool:
        return all(
            enum_cls.fields_ready()
            for enum_cls in cls.iter_concrete()
            if enum_cls._enum_fields_
        )
