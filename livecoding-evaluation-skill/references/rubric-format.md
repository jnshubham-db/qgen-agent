# Rubric JSON Format

## Top-level structure

The rubric is a JSON object with section names as top-level keys. A rubric always has `SQL` and `Spark`, plus either `Python` or `Scala` (mutually exclusive).

```json
{
  "SQL": { ... },
  "Python": { ... },
  "Spark": { ... }
}
```

## Section structure

Each section maps question numbers (as strings `"1"`, `"2"`, ...) to rubric items:

```json
{
  "1": {
    "Points": 30,
    "Grading Criteria": {
      "Summary": "Use JOINs and filters to find denylisted users",
      "Partial_marking": []
    }
  },
  "2": {
    "Points": 25,
    "Grading Criteria": {
      "Summary": "Use a window function to rank products by category",
      "Partial_marking": [
        { "points": 15, "summary": "Correct PARTITION BY and ORDER BY" },
        { "points": 10, "summary": "Correct window frame if required" }
      ]
    }
  }
}
```

## Field definitions

### RubricItem

| Field | Type | Description |
|-------|------|-------------|
| `Points` | number | Maximum points for this question |
| `Grading Criteria` | object | Contains `Summary` and `Partial_marking` |

### GradingCriteria

| Field | Type | Description |
|-------|------|-------------|
| `Summary` | string | What the question asks and how to evaluate it |
| `Partial_marking` | array | Partial marking rules (empty = all-or-nothing) |

### PartialMarking entry

| Field | Type | Description |
|-------|------|-------------|
| `points` | number | Positive = award when criterion met; negative = deduct from full points when violated |
| `summary` | string | What earns or loses these points |

## Applying partial marking rules

- **Empty `Partial_marking` array**: all-or-nothing — full points or zero
- **Positive-points entries**: award the listed points for each criterion that is met; sum up the awarded points
- **Negative-points entries**: start at full points and deduct for each violated criterion

A candidate cannot receive more than `Points` or fewer than `0` for any question regardless of how partial marking is applied.

## Example: negative partial marking

```json
{
  "Points": 50,
  "Grading Criteria": {
    "Summary": "Return a filtered and sorted list",
    "Partial_marking": [
      { "points": 30, "summary": "Sort list correctly" },
      { "points": 10, "summary": "Filter elements correctly" },
      { "points": 10, "summary": "Expected output correct" },
      { "points": -10, "summary": "Time complexity >= O(n^2) penalty" }
    ]
  }
}
```

Here the candidate can earn up to 50 (30 + 10 + 10) and loses 10 if their solution is O(n^2) or worse.
