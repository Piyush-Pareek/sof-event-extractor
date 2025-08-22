# backend/train_model.py

import spacy
from spacy.tokens import DocBin
import random

# This is our "gold standard" data from the previous step.
TRAIN_DATA = [
    ("Vessel dropped anchor at 08:30 on 12/08/2025", {"entities": [(0, 21, "EVENT"), (25, 30, "START_TIME"), (34, 44, "START_TIME")]}),
    ("Commenced cargo loading from 10:00 - 17:30.", {"entities": [(0, 25, "EVENT"), (31, 36, "START_TIME"), (39, 44, "END_TIME")]}),
    ("Pilot on board at 09:15 12-08-2025", {"entities": [(0, 16, "EVENT"), (20, 25, "START_TIME"), (26, 36, "START_TIME")]}),
    ("Tugs assisting vessel to berth from 09:00 to 10:00", {"entities": [(0, 31, "EVENT"), (37, 42, "START_TIME"), (46, 51, "END_TIME")]}),
    ("Discharging stopped due to rain at 14:00.", {"entities": [(0, 31, "EVENT"), (35, 40, "START_TIME")]}),
    ("Vessel sailed from port 18:00 13/08/2025", {"entities": [(0, 24, "EVENT"), (25, 30, "START_TIME"), (31, 41, "START_TIME")]}),
]

# Create a blank English model.
# We will use this to create the DocBin object, which is a container for spaCy documents.
nlp = spacy.blank("en")
db = DocBin()

# Iterate over our training examples
for text, annotations in TRAIN_DATA:
    doc = nlp.make_doc(text)
    ents = []
    for start, end, label in annotations.get("entities"):
        # Create a spaCy Span object for each entity
        span = doc.char_span(start, end, label=label, alignment_mode="contract")
        if span is None:
            # If a span is invalid (e.g., overlaps), we'll know about it
            print(f"Skipping entity: Text='{text}', Span=({start}, {end}, '{label}')")
        else:
            ents.append(span)

    # Assign the collected entities to the document
    try:
        doc.ents = ents
        # Add the document to our DocBin container
        db.add(doc)
    except ValueError:
        print(f"Skipping document due to entity overlap: '{text}'")


# Save the DocBin to a binary file on disk. This is our training set.
db.to_disk("./training_data.spacy")
print("\n✅ Successfully created 'training_data.spacy' file.")