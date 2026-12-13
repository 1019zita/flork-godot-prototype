# Prop State Transition Table

## Required transition record

| From | Event | To | Driver after event | Required evidence |
|---|---|---|---|---|
| `RESTING_ON_SURFACE` | reach begins | `APPROACHING` | character hand | surface remains stable |
| `APPROACHING` | visible contact | `CONTACTING` | hand + declared surface during transition | hand/grip alignment |
| `CONTACTING` | grasp event | `HELD` | hand attachment | scene-space continuity |
| `HELD` | tool/motion begins | `HELD` or `IN_PROCESS` | selected primary driver | grip and weight response |
| `HELD` | destination support established | `RELEASED` | destination/surface | no floating or penetration |
| `RELEASED` | residual motion ends | `SETTLING` | surface | decreasing motion |
| `SETTLING` | support stable | `RESTING_ON_SURFACE` | surface | stable home/support transform |

`MACHINE_CLAMPED` is a separate owner transition for future machine actions; it must not be mixed with hand-held state.

## Cancellation

At any interruptible phase, record the cancellation policy. A safe default is: kill the action timeline, preserve the current scene-space prop pose, then resolve to a declared release/reset state. Never let a stale completion callback change the state after cancellation.