# ERD Summary (erd_sample)

| Table | Kind | Source | PK | FKs |
|---|---|---|:---:|:---:|
| `Hotel` | `regular` | `base` | `hotel_id` | 0 |
| `Room` | `weak` | `base` | `hotel_id, room_number` | 1 |
| `VIPGuest` | `isa` | `base` | `guest_id` | 1 |