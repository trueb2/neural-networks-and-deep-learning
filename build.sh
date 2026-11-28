#!/bin/sh
# Compile the Typst edition of Neural Networks and Deep Learning.
# Regenerating chapters/*.typ from archived HTML is optional; see README.md.
set -e
cd "$(dirname "$0")"
typst compile main.typ neural-networks-and-deep-learning.pdf
