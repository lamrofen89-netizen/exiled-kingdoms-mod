#!/usr/bin/env python3
# Reproducible Stage23 experiment script. See ZIP for generator and assets.
# Formula: h=clamp(8+1.25*sqrt(A),8,30), spread=clamp(1+.35*sqrt(A),2,8),
# intensity=clamp(.72+.18*sqrt(A/250),.72,.90). Alpha threshold 8, components min 3.
