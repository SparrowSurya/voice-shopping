from rest_framework import serializers


class AudioFileSerializer(serializers.Serializer):
    """Voice command sent by the user."""

    audio = serializers.FileField()


class AudioTextSerializer(serializers.Serializer):
    """Voice text command sent by the browser."""

    text = serializers.CharField()
