from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import ValidateRequestSerializer
import re

MAX_DEPTH = 5
PLACEHOLDER_RE = re.compile(r'{{\s*(.*?)\s*}}')

class ValidateView(APIView):
    def post(self, request):
        serializer = ValidateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        schema = serializer.validated_data.get('schema', {})
        rules = serializer.validated_data.get('rules', [])
        data = dict(serializer.validated_data.get('data', {}))  # copy

        errors = []

        fields = schema.get('fields', {})
        for fname, ftype in fields.items():
            if fname not in data:
                errors.append(f"Missing field: {fname}")
                continue
            val = data[fname]
            if ftype == 'string' and not isinstance(val, str):
                errors.append(f"{fname} must be string")
            elif ftype == 'number' and not isinstance(val, (int, float)):
                errors.append(f"{fname} must be number")
            elif ftype == 'boolean' and not isinstance(val, bool):
                errors.append(f"{fname} must be boolean")

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        for rule in rules:
            rid = rule.get('id', '<no-id>')
            level = rule.get('level')
            if level != 'field':
                errors.append(f"Rule {rid} unsupported level: {level}")
                continue

            field = rule.get('field')
            if field not in data:
                errors.append(f"Rule {rid} failed: missing field {field}")
                continue

            condition = rule.get('condition', '')
            value = data.get(field)
            try:
                locals_for_eval = {'value': value}
                for k, v in data.items():
                    if isinstance(k, str) and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', k):
                        locals_for_eval[k] = v
                ok = eval(condition, {}, locals_for_eval)
                if not ok:
                    errors.append(f"Rule {rid} failed: {condition}")
            except Exception:
                errors.append(f"Rule {rid} invalid condition: {condition}")

        if errors:
            return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)
        computed = schema.get('computed', {})
        for comp_field, template in computed.items():
            rendered, depth_ok = self._render_with_depth(template, data, 0)
            if not depth_ok:
                return Response({'error': 'Max evaluation depth reached'}, status=status.HTTP_400_BAD_REQUEST)
            data[comp_field] = rendered

        return Response({'validatedData': data}, status=status.HTTP_200_OK)

    def _render_with_depth(self, template, data, depth):
        if depth > MAX_DEPTH:
            return None, False

        def _replace(match):
            key = match.group(1).strip()
            val = data.get(key, '')
            return str(val)

        rendered = PLACEHOLDER_RE.sub(_replace, template)

        if PLACEHOLDER_RE.search(rendered):
            return self._render_with_depth(rendered, data, depth + 1)
        return rendered, True
