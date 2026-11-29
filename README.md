# TreeMorph — keypoint-based assessment of apple tree trunk morphology

**TreeMorph** is software for the automatic assessment of the trunk (stem) geometry of young apple trees from the
cameras of a robotic orchard platform. A YOLO26-pose neural network detects each trunk and six keypoints along its
axis; from the keypoints, TreeMorph calculates the indices of verticality, straightness, taper and symmetry and an
integral stem condition index, finds defective trees (unacceptable lean or bend of the stem) and links every
measurement to RTK coordinates and agrometeorological data.

This repository contains **selected fragments** of TreeMorph (the index formulas) and illustrations. It accompanies
the article

> Kutyrev, A.; Khort, D.; Smirnov, I.; Pupin, D.; Zubina, V.; Potapenkov, N.
> **Keypoint-Based Assessment of Apple Tree Trunk Morphology for Robotic Orchard Monitoring.**
> *Agriculture* (MDPI), 2026 (submitted).

If you use the code, the indices or the ideas of this work, **please cite the article** (see [How to cite](#how-to-cite)).

**Contact and requests:** Alexey Kutyrev, Federal Scientific Agroengineering Center VIM, Moscow, Russia —
[alexeykutyrev@gmail.com](mailto:alexeykutyrev@gmail.com)

![TreeMorph Image Analysis module](images/treemorph_image_analysis.png)

## Why

In intensive apple orchards the geometry of the stem determines the uniformity of the canopy, the operation of
orchard machinery and the positioning accuracy of robot end effectors. Trees with an unacceptable lean or bend of the
stem have to be found for replanting or corrective training, which is usually done by visual inspection and manual
measurements. A bounding box only gives the position of the trunk; segmentation needs pixel-wise masks and mask
post-processing; LiDAR and RGB-D sensors are more expensive. Six keypoints give the trunk axis directly, in one
network pass, from inexpensive action cameras on a NUC-class on-board computer.

## How it works

### 1. Six keypoints on the trunk axis

P0 — root collar; P1 and P2 — 1/3 and 2/3 of the stem height; P3 — first scaffold branches (top of the stem);
P4 and P5 — central leader. Occluded points (grass, stake) are annotated with visibility flag v = 1.

<img src="images/keypoint_scheme.png" width="520" alt="Keypoints P0–P5">

### 2. YOLO26-pose detector

- dataset: 11,850 annotated images of a commercial apple orchard (cultivar 'Mayak Zagorya', dormant season),
  8315 / 2336 / 1199 images in the training, validation and test sets;
- five model variants (n, s, m, l, x) trained at a 1280 × 1280 input with the same recipe;
- validation: pose mAP50-95 = 0.9877–0.9883 and box mAP50-95 = 0.948–0.951; the differences between the models are
  not statistically significant (paired bootstrap, Holm correction);
- geometric accuracy: median keypoint error 2.4–3.9 pixels (0.6–1.0 % of the trunk length), mean absolute error of the
  stem inclination angle 0.57–0.64°;
- the lightweight **YOLO26n-pose** (2.9 M parameters) was selected for the on-board computer: full frame processing
  takes 21 ms (48 fps) on an ASUS NUC 14 Pro with integrated Intel Arc graphics (OpenVINO).

### 3. Morphology indices

| Index | Meaning | Normalization |
|---|---|---|
| Verticality **V** | mean inclination ᾱ of the five segments from the vertical | V = max(0, 1 − ᾱ / 45°) |
| Straightness **S** | mean lateral deviation of the points from the mean line | relative to the half-width of the skeleton |
| Taper **T** | narrowing of the skeleton: spread of the points in the upper 30 % / lower 30 % of the height (describes the point arrangement, not the trunk thickness) | 1 inside 0.3–0.7, linear decrease outside |
| Symmetry **Sym** | mirrored left points vs. nearest right points | relative to the skeleton width |
| **H** | integral stem condition index | **H = 100 (0.35 V + 0.30 S + 0.20 T + 0.15 Sym)** |

A tree is classified as **defective if H < 50 or V < 0.70** (V < 0.70 corresponds to a mean segment inclination of
more than 13.5°). Classes for the orchard map: H ≥ 80 excellent, 60–80 good, 50–60 satisfactory, < 50 defective.

<img src="images/index_calculation.png" width="430" alt="Index calculation for an inclined tree">

### 4. TreeMorph software

Modules: **Image Analysis** (single images, batch), **Video / Live Stream** (real-time processing of the platform
cameras), **Field Sensors** (TNHY-10 agrometeorological station, 19 parameters, 4G LTE + MQTT; RTK GNSS receiver),
**Orchard Map** (geo-referenced trunk condition along the rows), **Analytics** and **Records** (SQLite project
database, CSV export).

### 5. Digital model of the orchard

Before the field work, the imaging geometry, the platform route and the index calculation were checked on a
digital model of the orchard block built in Blender (tracked platform, two side cameras, TNHY-10 station). In the
digital model the keypoints are projected from the scene geometry, so it verifies the imaging scheme and the index
calculation, not the neural network.

![Orchard Map module, digital model of the orchard](images/treemorph_orchard_map_digital_model.png)

## Example: test video

Results of processing a test run of the platform along a row (video not included in the dataset) by the five
YOLO26-pose models (columns n, s, m, l, x; Figure 18 of the article): (a) correct recognition of two trunks;
(b) different positions of the upper points P4 and P5 with several shoots in the upper part of the canopy; (c) a tree
with a forked crown missed in this frame by some models; (d) the same tree in an earlier frame with low confidence and
a trunk cut by the frame edge; (e) detections of every model along the whole video. None of the models produced false
detections on the trees of the neighboring rows.

![Five YOLO26-pose models on the test video](images/test_video_five_models.png)

## Repository content

| File | Content |
|---|---|
| `treemorph_metrics.py` | **excerpt**: functions for V, S, T, Sym, H and the H classes (Equations (7)–(11) of the article) |
| `images/` | illustrations from the article |
| `CITATION.cff` | citation data (GitHub button "Cite this repository") |

The full TreeMorph software (keypoint detection, video processing, orchard map, RTK and MQTT data exchange, database
and user interface), the annotated dataset and the trained YOLO26-pose weights are **not published**; they are
available for non-commercial research on reasonable request to
[alexeykutyrev@gmail.com](mailto:alexeykutyrev@gmail.com).

## How to cite

```bibtex
@article{Kutyrev2026TreeMorph,
  author  = {Kutyrev, Alexey and Khort, Dmitry and Smirnov, Igor and Pupin, Daniil and Zubina, Valeria and Potapenkov, Nikita},
  title   = {Keypoint-Based Assessment of Apple Tree Trunk Morphology for Robotic Orchard Monitoring},
  journal = {Agriculture},
  year    = {2026},
  note    = {Submitted}
}
```

## License and funding

The published fragments are released under the MIT License (see `LICENSE`); please keep the citation of the article.
The research was supported by the Russian Science Foundation, grant No. 24-76-10071.
