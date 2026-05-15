# Adding a new pressure

The four-pressure controller is parametric over the queue set. Adding a fifth pressure (privacy, thermal, accessibility) takes three steps.

## Step 1: Add the virtual queue

In `src/ipilot/types.py`, extend `MeshState` with a new queue field:

```python
@dataclass(slots=True)
class MeshState:
    ...
    queue_privacy: float = 0.0
```

## Step 2: Define the feasibility check

In `src/ipilot/four_pressure_policy.py`, add a method that returns the indicator value for the new pressure given a candidate action:

```python
def _privacy_indicator(self, action: RoutingAction, query: Query) -> float:
    """Return 1.0 if the action leaks sensitive data, 0.0 otherwise."""
    if query.is_sensitive and action.tier == Tier.CLOUD:
        return 1.0
    return 0.0
```

## Step 3: Wire it into the argmin

Update `_argmin` to include `Q_privacy * indicator_privacy(a)` in the drift term. The closed-form argmin is still vectorized; just one more column in the cost-and-indicators matrix.

## Step 4: Test it

Add a test under `tests/` that asserts the new pressure changes the action choice when its queue is high. See `tests/test_four_pressure_policy.py` for the pattern.

## Theoretical implications

Adding a pressure does not change the asymptotic bounds: the Lyapunov analysis is parametric over the queue dimension. The `B` constant in `B / (V * epsilon)` grows linearly with the number of pressures, so V should be retuned accordingly.
