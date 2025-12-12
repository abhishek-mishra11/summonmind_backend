# ARCHITECTURE.md

## 1. Overview
This backend provides a minimal rule-based validation service using Django REST Framework.
It exposes a single endpoint:

POST /validate

The service validates data against a simple JSON schema, executes declarative rules, and generates computed fields using template expressions.

---

## 2. Schema Validation Approach
The schema contains:
- version: numeric
- fields: key → type (string, number, boolean)
- computed: key → template ("{{firstName}} {{lastName}}")

Validation flow:
1. For each field:
   - Validate existence in input data
   - Validate Python data type matches the schema
2. If any mismatch occurs → errors[] returned.

Type mapping:
- string → str
- number → int/float
- boolean → bool

---

## 3. Rule Execution Model
Rules are declarative JSON objects:

{
  "id": "r1",
  "level": "field",
  "field": "age",
  "condition": "value >= 18",
  "action": "validate"
}

Execution steps:
1. Only field-level rules supported.
2. `value` mapped to data[field] for evaluation.
3. Condition executed using eval() with safe locals.
4. If condition fails → rule error collected.

Engine is deterministic (same input → same output).

---

## 4. Computed Field Resolution
Computed fields use templates:

"fullName": "{{firstName}} {{lastName}}"

Algorithm:
1. Regex find placeholders {{ key }}.
2. Replace each using corresponding data value.
3. If new placeholders appear → resolve again.
4. Depth limited to 5.

Output injected into validatedData.

---

## 5. Recursion Safety / Depth Guard
To prevent infinite recursion:

Max recursion depth = 5.

If exceeded:

{ "error": "Max evaluation depth reached" }

Ensures safe and stable template processing.

---

## 6. Determinism & Idempotency
- No randomness.
- Pure request-based computation.
- Same request → same response.
- Rule evaluation and computed fields deterministic.

---

## 7. Folder Structure

summonmind_backend/
│
├── validator/
│   ├── views.py
│   ├── serializers.py
│
├── samples/
│   ├── valid.json
│   ├── invalid.json
│
├── summonmind_backend/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│
├── README.md
├── ARCHITECTURE.md
├── manage.py

- views.py → rule engine + schema validation + templates + depth guard
- serializers.py → request format validation
- samples/ → ready test inputs

---

## 8. Testing
Includes:
- valid.json — passes all rules
- invalid.json — fails a rule

Test through:
- cURL
- Postman
- Python script

---

# End of Architecture Document
