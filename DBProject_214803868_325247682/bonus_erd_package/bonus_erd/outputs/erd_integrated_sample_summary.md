# ERD Summary (erd_integrated_sample)

| Table | Kind | Source | PK | FKs |
|---|---|---|:---:|:---:|
| `Hotel` | `regular` | `shared` | `hotel_id` | 0 |
| `Room` | `weak` | `base` | `hotel_id, room_number` | 1 |
| `VIPGuest` | `isa` | `base` | `guest_id` | 1 |
| `Restaurant` | `regular` | `integrate` | `restaurant_id` | 1 |