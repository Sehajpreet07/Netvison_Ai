"""Map CIC-IDS2017 label text (e.g. 'DoS Hulk', 'Web Attack_XSS') to the 8 NetVision classes."""
import config

_MAP = {k.strip().lower(): v for k, v in config.LABEL_MAP.items()}
for _c in config.CLASS_NAMES:
    _MAP[_c.lower()] = _c


def to_class(value):
    key = str(value).strip().lower()
    if key in _MAP:
        return _MAP[key]
    if key.startswith("web attack"):
        return "Web Attack"
    if key.startswith("dos"):
        return "DoS"
    return None
