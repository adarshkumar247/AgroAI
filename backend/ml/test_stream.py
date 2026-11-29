from datasets import load_dataset
import os

# Test rice dataset with streaming
ds = load_dataset('Project-AgML/rice_leaf_disease_classification', split='train', streaming=True)
print('Dataset loaded (streaming)')
print('Features:', ds.features)

# Get first few examples
count = 0
for example in ds:
    img = example["image"]
    label = example["label"]
    if isinstance(img, dict):
        img_keys = list(img.keys())
    else:
        img_keys = type(img).__name__
    print(f'Example {count}: label={label}, image={img_keys}')
    count += 1
    if count >= 3:
        break

print("\n--- Now checking label distribution (first 200 examples) ---")
from collections import Counter
ds2 = load_dataset('Project-AgML/rice_leaf_disease_classification', split='train', streaming=True)
label_counter = Counter()
for i, example in enumerate(ds2):
    label_counter[example["label"]] += 1
    if i >= 199:
        break
print(dict(label_counter))
