from .managers import AllObjectsManager, SoftDeleteManager
from .mixins import (
    ShortUUIDMixin,
    SoftDeleteMixinAbstract,
    TimeStampedMixinAbstract,
    UserTrackingMixinAbstract,
)


class BaseModelAbstract(
    ShortUUIDMixin,
    TimeStampedMixinAbstract,
    UserTrackingMixinAbstract,
    SoftDeleteMixinAbstract,
):
    """Full base class: short UUID + timestamps + user tracking + soft delete"""

    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True


class TimeStampedModelAbstract(ShortUUIDMixin, TimeStampedMixinAbstract):
    """Short UUID + timestamps"""

    class Meta:
        abstract = True


class TrackedModelAbstract(
    ShortUUIDMixin, TimeStampedMixinAbstract, UserTrackingMixinAbstract
):
    """Short UUID + timestamps + user tracking"""

    class Meta:
        abstract = True
