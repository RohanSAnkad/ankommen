from django.contrib import admin, messages

from domain import CycleError, order_steps

from .models import Authority, Document, Step, load_specs


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 1


@admin.register(Authority)
class AuthorityAdmin(admin.ModelAdmin):
    list_display = ("name", "website")
    search_fields = ("name",)


@admin.register(Step)
class StepAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "citizenship",
        "purpose",
        "required_flag",
        "deadline_anchor",
        "deadline_offset_days",
        "deadline_kind",
        "last_verified",
        "position",
    )
    list_filter = ("citizenship", "purpose", "deadline_kind", "authority")
    search_fields = ("title", "summary", "slug")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("depends_on",)
    inlines = [DocumentInline]
    fieldsets = (
        (None, {"fields": ("title", "slug", "summary", "description", "tips", "authority", "cost", "position")}),
        ("Who it applies to", {"fields": ("citizenship", "purpose", "required_flag", "depends_on")}),
        ("Deadline", {"fields": ("deadline_anchor", "deadline_offset_days", "deadline_kind", "deadline_note")}),
        ("Source", {"fields": ("source_url", "last_verified")}),
    )

    def save_related(self, request, form, formsets, change):
        """After saving, warn the admin if the dependencies now form a cycle."""
        super().save_related(request, form, formsets, change)
        specs, _ = load_specs()
        try:
            order_steps(specs)
        except CycleError as exc:
            self.message_user(request, f"{exc}. Users will see an error until this is fixed.", messages.ERROR)
