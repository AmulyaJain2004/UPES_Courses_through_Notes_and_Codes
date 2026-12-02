from rest_framework import serializers

from api.services.contact_notifier import ContactSubmission


class ContactSubmissionSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=254)
    subject = serializers.CharField(max_length=150)
    message = serializers.CharField(max_length=5000)
    # Honeypot: hidden in the UI, so only bots fill it in.
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    def validate_subject(self, subject: str) -> str:
        if "\n" in subject or "\r" in subject:
            raise serializers.ValidationError("Subject must be a single line.")
        return subject

    @property
    def is_likely_spam(self) -> bool:
        return bool(self.validated_data.get("website"))

    def to_submission(self) -> ContactSubmission:
        return ContactSubmission(
            name=self.validated_data["name"],
            email=self.validated_data["email"],
            subject=self.validated_data["subject"],
            message=self.validated_data["message"],
        )
