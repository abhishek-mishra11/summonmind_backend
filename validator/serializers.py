from rest_framework import serializers

class ValidateRequestSerializer(serializers.Serializer):
    schema = serializers.DictField()
    rules = serializers.ListField(child=serializers.DictField(), required=False)
    data = serializers.DictField()