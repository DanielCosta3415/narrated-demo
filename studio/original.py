"""Preserve the two approved Kokoro identities from Narrated Demo v2.0.0."""

_SPEAKERS = {"Dora": "pf_dora", "Alex": "pm_alex"}
_MODEL = "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a"
_VOICES = "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"
_CLONE_FIELDS = frozenset({
    "synthetic_only", "probe_sha256", "compression", "reference", "reference_sha256",
    "ref_audio", "ref_text", "transcript", "voice_lab", "voice_clone_prompt", "clone",
})


def validate_profile(name, profile):
    """Require the original typed profile, including prosody and engine version."""
    if type(name) is not str or name not in _SPEAKERS:
        raise ValueError("Unknown original voice")
    expected = {
        "display_name": name, "speaker": _SPEAKERS[name], "engine": "kokoro-onnx",
        "engine_version": "0.6.1", "model": "kokoro-v1.0", "lang": "pt-br",
        "speed": 1, "trim": False, "sentence_pause": 0, "clause_pause": 0,
        "preference_approved": True,
    }
    # JSON booleans must not compare equal to integer settings such as speed.
    if (type(profile) is not dict or profile != expected or
            any(type(profile[k]) is not type(v) for k, v in expected.items())):
        raise ValueError("Original Kokoro profile mismatch")


def validate_receipt(receipt, doc):
    """Cross-check declared identity and artifact hashes, not acoustic similarity."""
    if type(doc) is not dict or type(doc.get("voice")) is not str:
        raise ValueError("Missing project voice")
    name = doc["voice"]
    if name in ("QwenLab", "QwenClone"):
        return
    if type(receipt) is not dict or _CLONE_FIELDS.intersection(receipt):
        raise ValueError("Invalid original voice receipt")
    validate_profile(name, receipt.get("profile"))
    if receipt.get("model") != _MODEL or receipt.get("voices") != _VOICES:
        raise ValueError("Original Kokoro asset hash mismatch")
