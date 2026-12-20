"""Time-centered smoothing of synthetic Dora's pose, brow and torso controls."""
import numpy as np

from studio import require


def smooth(values, radius):
    """Symmetric Hann kernel on the 30 Hz grid, with held boundary values."""
    weights = np.hanning(2*radius+3)[1:-1]
    weights /= weights.sum()
    padded = np.pad(values, ((radius, radius), (0, 0)), mode="edge")
    return np.column_stack([np.convolve(col, weights, "valid") for col in padded.T])


def prepare(rows, driver):
    """Filter absolute poses offline. Never accumulate state across renders."""
    data = np.asarray(rows, dtype=float)
    require(data.ndim == 2 and 0 < len(data) <= 1800 and data.shape[1] in (17, 18, 20, 23)
            and np.isfinite(data).all(), "Invalid posture controls")
    # All posture layouts end with shoulders, breath, lean and facial emphasis.
    result = data.copy()
    result[:, -5:-1] = smooth(data[:, -5:-1], 5)
    result[:, -5:-2] = np.clip(result[:, -5:-2], 0., 1.)
    result[:, -2] = np.clip(result[:, -2], -1., 1.)
    # Use the same smoothed body for head coupling and the 3-D appearance volume.
    # Keep the original scalar types outside the filtered channels. NumPy
    # scalars can promote otherwise identical float32 operations to float64.
    cues = [(*row[:-5], *r[-5:-1].tolist(), row[-1]) for row, r in zip(rows, result)]
    changes = np.zeros((len(cues), 1, 21, 3), dtype=np.float32)
    poses = np.asarray([driver(i/30, row, changes[i]) for i, row in enumerate(cues)])
    require(np.isfinite(poses).all() and np.isfinite(changes).all(), "Invalid expression")
    poses = smooth(poses, 3)
    # Preserve fast lid closures and consonant releases. The outer brow follows
    # the central lift with a softer curve, without shifting the frame clock.
    for point, radius in ((1, 2), (2, 2), (3, 3), (7, 3)):
        changes[:, 0, point] = smooth(changes[:, 0, point], radius)

    def express(t, cue, delta):
        index = round(t*30)
        require(0 <= index < len(cues) and abs(index-t*30) < 1e-6 and cue == cues[index],
                "Mismatched expression frame")
        # Apply unfiltered points directly to the real source expression,
        # preserving the original order of float32 additions.
        brow = [1, 2, 3, 7]
        lifted = delta[:, brow] + changes[index][:, brow]
        driver(t, cue, delta)
        delta[:, brow] = lifted
        return tuple(poses[index])

    return cues, express
