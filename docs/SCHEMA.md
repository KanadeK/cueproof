# CueProof YAML schema v1

CueProof accepts one UTF-8 YAML document. Unknown fields are errors so a typo cannot silently change
the proof. Durations are finite seconds. IDs begin with an ASCII letter and then contain only ASCII
letters, numbers, `_`, or `-`.

Start from [`examples/feasible-show.yaml`](../examples/feasible-show.yaml) rather than an empty file.

## Root

| Field | Type | Meaning |
| --- | --- | --- |
| `version` | integer | Must be `1` |
| `show.title` | non-empty string | Human-readable show name |
| `locations` | list | Named nodes in the backstage route graph |
| `routes` | list | Undirected travel edges between locations |
| `handlers` | list | Crew members and their initial locations |
| `items` | list | Props/set pieces and their initial locations |
| `transitions` | list | Ordered timed windows containing movement tasks |

IDs are unique within their own collection. A transition's task IDs are unique within that
transition.

## Locations and routes

```yaml
locations:
  - id: wing_sl
    name: Stage-left wing
routes:
  - from: wing_sl
    to: cafe_table
    seconds: 4
```

`from` and `to` must reference declared locations. Routes are undirected. `seconds` is a
non-negative finite number. CueProof uses the shortest total route time; a missing connection is a
`NO_ROUTE` conflict.

## Crew and items

```yaml
handlers:
  - id: alex
    name: Alex Rivera
    starts_at: props_sl
items:
  - id: letter
    name: Sealed letter
    starts_at: props_sl
```

`starts_at` must reference a declared location. Crew and item positions carry forward after every
task and transition.

## Transitions and tasks

```yaml
transitions:
  - id: preset
    name: House preset
    window_seconds: 30
    tasks:
      - id: set-letter
        action: PRESET
        item: letter
        handler: alex
        from: props_sl
        to: cafe_table
        work_seconds: 2
        after: []
```

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Task ID, unique inside this transition |
| `action` | yes | Label printed on run sheets, such as `PRESET` or `STRIKE` |
| `item` | yes | Declared item ID |
| `handler` | yes | Declared crew ID |
| `from` | yes | Item location at task start |
| `to` | yes | Destination location |
| `work_seconds` | yes | Non-travel handling time at the endpoints, zero or greater |
| `after` | no | Task IDs in the same transition that must finish first |

`window_seconds` must be positive. A task's duration is crew approach time plus item movement time
plus `work_seconds`. Its start is constrained by explicit dependencies and by prior work using the
same crew member or item.

## Proof boundary

CueProof proves only the declared model. Routes represent time, not geometry; the scheduler does
not model collisions, visibility, fatigue, load limits, rigging, multi-person lifts, or automation.
Use the generated sheets as rehearsal input, not as a substitute for professional safety review.
