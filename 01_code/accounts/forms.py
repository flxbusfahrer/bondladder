from django.contrib.auth.forms import UserCreationForm

from accounts.models import User


class SignupForm(UserCreationForm):
    """Consumer self-signup. The role is never taken from the request."""

    class Meta:
        model = User
        fields = ("username", "email")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.CONSUMER
        user.institution = None
        if commit:
            user.save()
        return user
