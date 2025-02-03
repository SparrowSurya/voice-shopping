from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from . import utils
from . import mixins
from .serializers import AudioFileSerializer, AudioTextSerializer


class AudioUploadView(APIView, mixins.CommandResponseMixin):

    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = AudioFileSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        audio_file = serializer.validated_data['audio']
        text, error = utils.convert_to_text(audio_file, 16000, 4)
        if error or text == "":
            return Response({"message": text}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        return self.process_command(request, text)


class AudioTextUploadView(APIView, mixins.CommandResponseMixin):

    permission_classes = [IsAuthenticated]
    parser_classes = (JSONParser,)

    def post(self, request, *args, **kwargs):
        serializer = AudioTextSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        text = serializer.validated_data['text']
        if not text:
            return Response({"error": "No text provided."}, status=status.HTTP_400_BAD_REQUEST)

        return self.process_command(request, text)
