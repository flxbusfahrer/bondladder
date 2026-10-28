from django import forms

from ads.models import Campaign, Offer

DATE = forms.DateInput(attrs={"type": "date"})


class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ["name", "product_type", "rate_pa", "term_months", "min_amount", "promo_end", "target_url"]
        widgets = {"promo_end": DATE}


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = [
            "name", "offer", "placement", "start_date", "end_date",
            "pricing", "cpc_price", "budget", "flat_fee_per_week",
        ]
        widgets = {"start_date": DATE, "end_date": DATE}

    def __init__(self, *args, institution, **kwargs):
        super().__init__(*args, **kwargs)
        # Advertisers may only attach campaigns to their own offers.
        self.fields["offer"].queryset = Offer.objects.filter(institution=institution)
