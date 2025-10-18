from django.contrib import admin
from .models import Submission, Conference

# -----------------------------
# 🔧 Personnalisation de l'interface globale
# -----------------------------
admin.site.site_header = "CONFÉRENCE MANAGEMENT ADMIN 25/26"
admin.site.index_title = "Gestion des conférences"
admin.site.site_title = "Admin Conférences"

# -----------------------------
# 🏛️ ADMIN DE CONFERENCE
# -----------------------------
@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    list_display = ("name", "theme", "location", "start_date", "end_date", "duration")
    ordering = ("start_date",)
    list_filter = ("theme", "location", "start_date")
    search_fields = ("name", "description", "location")
    fieldsets = (
        ("Informations générales", {
            "fields": ("conference_id", "name", "theme", "description"),
        }),
        ("Logistique", {
            "fields": ("location", "start_date", "end_date"),
        }),
    )
    readonly_fields = ("conference_id",)

    def duration(self, obj):
        if obj.start_date and obj.end_date:
            return (obj.end_date - obj.start_date).days
        return "N/A"
    duration.short_description = "Durée (jours)"

    date_hierarchy = "start_date"

# -----------------------------
# 📄 ADMIN DE SUBMISSION
# -----------------------------
@admin.action(description="Marquer comme payé")
def mark_as_payed(modeladmin, request, queryset):
    queryset.update(payed=True)

@admin.action
def mark_as_accepted(m, req, q):
    q.update(status="accepted")

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "user_id", "conference", "submission_date", "payed")
    list_filter = ("status", "payed", "conference", "submission_date")
    search_fields = ("title", "keyword", "user_id__username")
    list_editable = ("status", "payed")
    fieldsets = (
        ("Infos générales", {"fields": ("submission_id", "title", "abstract", "keyword")}),
        ("Fichier et conférence", {"fields": ("paper", "conference")}),
        ("Suivi", {"fields": ("status", "payed", "submission_date", "user_id")}),
    )
    readonly_fields = ("submission_id", "submission_date")
    actions = [mark_as_payed, mark_as_accepted]
