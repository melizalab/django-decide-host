# -*- mode: python -*-

from typing import TYPE_CHECKING, cast

from django.db import models
from django.db.models import Count, JSONField, Max, Q
from django.utils import timezone

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager


class EventQuerySet(models.QuerySet):
    def with_names(self):
        return self.select_related("addr", "name")


class Event(models.Model):
    """An event is any state change in a connected controller"""

    id = models.AutoField(primary_key=True)
    addr = models.ForeignKey(
        "Controller",
        on_delete=models.PROTECT,
        help_text="the controller that generated the event",
    )
    name = models.ForeignKey(
        "Component", on_delete=models.PROTECT, help_text="the name of the component"
    )
    time = models.DateTimeField(db_index=True)
    data = JSONField()
    objects = cast(EventQuerySet, EventQuerySet.as_manager())

    def __str__(self):
        return f"{self.addr}:{self.name} @ {self.time.isoformat()}"

    class Meta:
        unique_together = ("addr", "name", "time")
        indexes = [models.Index(fields=["addr", "-time"], name="addr_time_desc_idx")]
        ordering = ("-time",)


class TrialQuerySet(models.QuerySet):
    def with_names(self):
        return self.select_related("addr", "subject", "name")


class Trial(models.Model):
    """A trial is one set of events in an experimental paradigm"""

    id = models.AutoField(primary_key=True)
    addr = models.ForeignKey(
        "Controller", on_delete=models.PROTECT, help_text="the controller for the trial"
    )
    name = models.ForeignKey(
        "Component",
        on_delete=models.PROTECT,
        help_text="the experiment paradigm (e.g., shape)",
    )
    subject = models.ForeignKey(
        "Subject", on_delete=models.PROTECT, help_text="the experimental subject"
    )
    time = models.DateTimeField(db_index=True)
    data = JSONField()
    objects = cast(TrialQuerySet, TrialQuerySet.as_manager())

    def __str__(self):
        return f"{self.addr}:{self.subject} @ {self.time.isoformat()}"

    class Meta:
        unique_together = ("name", "subject", "time")
        indexes = [
            models.Index(fields=["subject", "-time"], name="subject_time_desc_idx")
        ]
        ordering = ("-time",)


class ControllerQuerySet(models.QuerySet):
    def with_counts(self):
        return self.annotate(
            n_events=Count("event"), last_event_time=Max("event__time")
        )


class Controller(models.Model):
    """Represents a controller connected to this host"""

    id = models.AutoField(primary_key=True)
    name = models.SlugField(max_length=32, unique=True)
    objects = cast(ControllerQuerySet, ControllerQuerySet.as_manager())

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("name",)


class Component(models.Model):
    """Represents a component in a controller"""

    # the main reason for having this as a separate model rather than a string
    # field is to reduce data size and enhance indexing
    id = models.AutoField(primary_key=True)
    name = models.SlugField(max_length=32, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("name",)


class SubjectQuerySet(models.QuerySet):
    def with_counts(self):
        today_start = timezone.localtime(timezone.now()).replace(
            hour=0, minute=0, second=0
        )
        return self.annotate(
            n_trials=Count("trial"),
            last_trial_time=Max("trial__time"),
            n_trials_today=Count("trial", filter=Q(trial__time__gte=today_start)),
        )


class Subject(models.Model):
    """Represents an experimental subject"""

    id = models.AutoField(primary_key=True)
    name = models.SlugField(max_length=36, unique=True)
    objects = cast(SubjectQuerySet, SubjectQuerySet.as_manager())
    trial_set: "RelatedManager[Trial]"

    def n_trials_today(self):
        today_start = timezone.localtime(timezone.now()).replace(
            hour=0, minute=0, second=0
        )
        today_end = today_start.replace(hour=23, minute=59, second=59)
        return self.trial_set.filter(time__gte=today_start, time__lte=today_end).count()

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("name",)
