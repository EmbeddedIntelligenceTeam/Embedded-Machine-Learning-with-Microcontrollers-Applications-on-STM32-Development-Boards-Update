"""
Custom re-export of dt_cls_config.c with float VALUES (not int)
"""
import os, sys
import numpy as np
from sklearn2c import DTClassifier

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "hdr_dt.joblib")
OUTPUT_C = r"c:\Users\fusuy\Desktop\Embedded ML Projects\Chapter06\Application3-HDR\F746NG_CH6_EOC3_HandwrittenDigitRecognition\Core\Src\dt_cls_config.c"
OUTPUT_H = r"c:\Users\fusuy\Desktop\Embedded ML Projects\Chapter06\Application3-HDR\F746NG_CH6_EOC3_HandwrittenDigitRecognition\Core\Inc\dt_cls_config.h"

dt = DTClassifier.load(MODEL_PATH)
tree = dt.clf.tree_

NUM_NODES = tree.node_count
NUM_FEATURES = tree.n_features
NUM_CLASSES = int(dt.clf.n_classes_)

left = tree.children_left
right = tree.children_right
feature = tree.feature
threshold = tree.threshold
values = tree.value  # shape: (n_nodes, 1, n_classes) - float probabilities

print(f"Nodes: {NUM_NODES}, Features: {NUM_FEATURES}, Classes: {NUM_CLASSES}")
print(f"Values shape: {values.shape}, dtype: {values.dtype}")
print(f"Sample leaf value: {values[left == -1][0]}")

# Helper to format array
def fmt_int_array(name, arr, per_line=14):
    lines = [f"const int {name}[NUM_NODES] = {{"]
    for i in range(0, len(arr), per_line):
        chunk = arr[i:i+per_line]
        line = ",".join(f"{int(v):4d}" for v in chunk)
        if i + per_line < len(arr):
            line += ","
        lines.append("  " + line)
    lines.append("};")
    return "\n".join(lines)

def fmt_float_array(name, arr, per_line=4):
    lines = [f"const float {name}[NUM_NODES] = {{"]
    for i in range(0, len(arr), per_line):
        chunk = arr[i:i+per_line]
        line = ",".join(f"{float(v):18.8e}" for v in chunk)
        if i + per_line < len(arr):
            line += ","
        lines.append("  " + line)
    lines.append("};")
    return "\n".join(lines)

def fmt_float_2d_array(name, arr_2d, n_classes):
    lines = [f"const float {name}[NUM_NODES][NUM_CLASSES] = {{"]
    for i, row in enumerate(arr_2d):
        vals = ",".join(f"{float(v):.8e}" for v in row)
        suffix = "," if i < len(arr_2d) - 1 else ""
        lines.append(f" {{{vals}}}{suffix}")
    lines.append("};")
    return "\n".join(lines)

# Build the .c file
c_content = '#include "dt_cls_config.h"\n'

# Use -2 sentinel for leaf nodes (matching sklearn convention)
split_feature = feature.copy()
split_feature[split_feature < 0] = -2

c_content += fmt_int_array("LEFT_CHILDREN", left) + "\n"
c_content += fmt_int_array("RIGHT_CHILDREN", right) + "\n"
c_content += fmt_int_array("SPLIT_FEATURE", split_feature) + "\n"

# Thresholds: use -2.0 for leaf nodes
thresh = threshold.copy()
thresh[feature < 0] = -2.0
c_content += fmt_float_array("THRESHOLDS", thresh) + "\n"

# VALUES: normalize to probabilities per node
values_2d = []
for i in range(NUM_NODES):
    v = values[i][0]  # (n_classes,)
    total = v.sum()
    if total > 0:
        probs = v / total
    else:
        probs = np.zeros(NUM_CLASSES)
    values_2d.append(probs)

c_content += fmt_float_2d_array("VALUES", values_2d, NUM_CLASSES) + "\n"

with open(OUTPUT_C, "w") as f:
    f.write(c_content)
print(f"Written: {OUTPUT_C}")

# Build the .h file
h_content = f"""#ifndef HDR_DT_CONFIG_H_INCLUDED
#define HDR_DT_CONFIG_H_INCLUDED
#define NUM_NODES {NUM_NODES}
#define NUM_FEATURES {NUM_FEATURES}
#define NUM_CLASSES {NUM_CLASSES}
extern const int LEFT_CHILDREN[NUM_NODES];
extern const int RIGHT_CHILDREN[NUM_NODES];
extern const int SPLIT_FEATURE[NUM_NODES];
extern const float THRESHOLDS[NUM_NODES];
extern const float VALUES[NUM_NODES][NUM_CLASSES];
#endif
"""
with open(OUTPUT_H, "w") as f:
    f.write(h_content)
print(f"Written: {OUTPUT_H}")

# Verify a leaf node
for i in range(NUM_NODES):
    if left[i] == -1 and sum(values_2d[i]) > 0:
        print(f"\nVerification - Leaf {i}: {[f'{v:.4f}' for v in values_2d[i]]}")
        break
