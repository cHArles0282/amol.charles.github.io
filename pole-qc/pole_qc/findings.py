from dataclasses import dataclass


@dataclass
class Finding:
    row: int          # Vital sheet row
    item: str
    pole: str
    category: str
    text: str
    source: str = "vital"   # vital | ocalc
