# Celeb-DF v2 diagnostic analysis

- Read-only diagnostic of the saved paired experiments; neither evaluation JSON was modified or overwritten.
- Cohort: 518 official test videos (178 real, 340 fake); same ordered manifest and sampled frames in both arms.
- Model/settings unchanged: 8 frames/video, mean aggregation, fixed threshold 0.5. No weight changes or threshold tuning.
- Manifest SHA-256: `d96f572a54c0e5cddf3db07b81fbb81b2db1c16a64dcf1d8378a710abb8cfa0d`.

## Metrics at the existing threshold

Confusion matrix convention: rows are ground truth `[real, fake]`, columns are prediction `[real, fake]`.

| Metric | Full-frame | MTCNN crop |
|---|---:|---:|
| Accuracy | 0.6680 | 0.6776 |
| Precision / PPV | 0.6641 | 0.6868 |
| Recall / sensitivity | 1.0000 | 0.9353 |
| Specificity / TNR | 0.0337 | 0.1854 |
| False-positive rate | 0.9663 | 0.8146 |
| False-negative rate | 0.0000 | 0.0647 |
| Balanced accuracy | 0.5169 | 0.5603 |
| F1 | 0.7981 | 0.7920 |
| Negative predictive value | 1.0000 | 0.6000 |
| Matthews correlation coefficient | 0.1496 | 0.1861 |

- Confusion matrix, full-frame: `[[6, 172], [0, 340]]`; ROC-AUC: 0.5192.
- Confusion matrix, MTCNN: `[[33, 145], [22, 318]]`; ROC-AUC: 0.6664.
- The class mix is fake-heavy (340/518). Accuracy alone masks the very low real-class specificity, particularly for full-frame inference.

## Paired probability comparison

- Across all videos, MTCNN minus full-frame fake-score difference: mean -0.1540, median -0.1094, SD 0.1743, 10th–90th percentile [-0.3841, -0.0006].
- Scores decreased for 468, increased for 50, and were unchanged for 0 videos; paired score correlation: 0.4383.
- Mean score difference for real videos: -0.2106 (median -0.1576); for fake videos: -0.1244 (median -0.0885).
- Prediction disagreements: 51/518. Of these, cropping corrected 28 full-frame errors (all real false positives) and introduced 23 errors (22 fake misses and 1 additional real false positive). Exact two-sided McNemar test on discordant predictions: p=0.5758; descriptive only, with no claim of generalization.

### Disagreeing predictions

| Video | Ground truth | Full-frame score → prediction | MTCNN score → prediction | Score delta (B−A) |
|---|---|---:|---:|---:|
| `Celeb-real/id1_0008.mp4` | real | 0.7138 → fake | 0.3594 → real | -0.3544 |
| `Celeb-real/id20_0008.mp4` | real | 0.9198 → fake | 0.4556 → real | -0.4642 |
| `Celeb-real/id24_0009.mp4` | real | 0.9248 → fake | 0.1873 → real | -0.7375 |
| `Celeb-real/id32_0006.mp4` | real | 0.8522 → fake | 0.0726 → real | -0.7796 |
| `Celeb-real/id32_0008.mp4` | real | 0.9418 → fake | 0.4119 → real | -0.5299 |
| `Celeb-real/id35_0008.mp4` | real | 0.8716 → fake | 0.3087 → real | -0.5629 |
| `Celeb-real/id36_0008.mp4` | real | 0.9216 → fake | 0.4526 → real | -0.4690 |
| `Celeb-synthesis/id1_id9_0007.mp4` | fake | 0.8300 → fake | 0.4588 → real | -0.3712 |
| `Celeb-synthesis/id23_id16_0003.mp4` | fake | 0.9311 → fake | 0.3454 → real | -0.5857 |
| `Celeb-synthesis/id23_id26_0003.mp4` | fake | 0.9201 → fake | 0.4067 → real | -0.5134 |
| `Celeb-synthesis/id23_id2_0007.mp4` | fake | 0.8843 → fake | 0.2133 → real | -0.6710 |
| `Celeb-synthesis/id24_id20_0009.mp4` | fake | 0.9205 → fake | 0.2587 → real | -0.6618 |
| `Celeb-synthesis/id24_id21_0006.mp4` | fake | 0.9038 → fake | 0.3296 → real | -0.5742 |
| `Celeb-synthesis/id24_id26_0004.mp4` | fake | 0.9144 → fake | 0.4804 → real | -0.4340 |
| `Celeb-synthesis/id24_id26_0009.mp4` | fake | 0.9261 → fake | 0.2302 → real | -0.6959 |
| `Celeb-synthesis/id28_id3_0001.mp4` | fake | 0.9471 → fake | 0.4193 → real | -0.5278 |
| `Celeb-synthesis/id28_id6_0006.mp4` | fake | 0.9638 → fake | 0.4882 → real | -0.4756 |
| `Celeb-synthesis/id32_id31_0006.mp4` | fake | 0.8604 → fake | 0.1172 → real | -0.7432 |
| `Celeb-synthesis/id32_id33_0004.mp4` | fake | 0.8589 → fake | 0.3647 → real | -0.4942 |
| `Celeb-synthesis/id33_id29_0004.mp4` | fake | 0.8251 → fake | 0.3310 → real | -0.4941 |
| `Celeb-synthesis/id34_id32_0007.mp4` | fake | 0.8722 → fake | 0.3021 → real | -0.5701 |
| `Celeb-synthesis/id35_id23_0007.mp4` | fake | 0.8951 → fake | 0.4804 → real | -0.4147 |
| `Celeb-synthesis/id35_id31_0007.mp4` | fake | 0.8921 → fake | 0.4836 → real | -0.4085 |
| `Celeb-synthesis/id35_id31_0009.mp4` | fake | 0.9016 → fake | 0.2193 → real | -0.6823 |
| `Celeb-synthesis/id35_id32_0007.mp4` | fake | 0.8728 → fake | 0.4105 → real | -0.4623 |
| `Celeb-synthesis/id38_id33_0005.mp4` | fake | 0.8682 → fake | 0.4564 → real | -0.4118 |
| `Celeb-synthesis/id50_id56_0005.mp4` | fake | 0.9985 → fake | 0.4029 → real | -0.5956 |
| `Celeb-synthesis/id54_id49_0003.mp4` | fake | 0.9954 → fake | 0.4009 → real | -0.5945 |
| `Celeb-synthesis/id8_id5_0008.mp4` | fake | 0.6699 → fake | 0.3193 → real | -0.3506 |
| `YouTube-real/00023.mp4` | real | 0.9280 → fake | 0.4896 → real | -0.4384 |
| `YouTube-real/00024.mp4` | real | 0.9965 → fake | 0.3249 → real | -0.6716 |
| `YouTube-real/00036.mp4` | real | 0.6353 → fake | 0.2570 → real | -0.3783 |
| `YouTube-real/00061.mp4` | real | 0.9215 → fake | 0.4923 → real | -0.4292 |
| `YouTube-real/00063.mp4` | real | 0.7217 → fake | 0.1420 → real | -0.5797 |
| `YouTube-real/00092.mp4` | real | 0.6242 → fake | 0.0637 → real | -0.5605 |
| `YouTube-real/00095.mp4` | real | 0.6585 → fake | 0.1792 → real | -0.4793 |
| `YouTube-real/00119.mp4` | real | 0.9698 → fake | 0.0757 → real | -0.8941 |
| `YouTube-real/00133.mp4` | real | 0.9609 → fake | 0.2156 → real | -0.7453 |
| `YouTube-real/00138.mp4` | real | 0.8345 → fake | 0.4273 → real | -0.4072 |
| `YouTube-real/00193.mp4` | real | 0.9719 → fake | 0.2662 → real | -0.7057 |
| `YouTube-real/00207.mp4` | real | 0.7711 → fake | 0.3431 → real | -0.4280 |
| `YouTube-real/00208.mp4` | real | 0.8007 → fake | 0.1161 → real | -0.6846 |
| `YouTube-real/00213.mp4` | real | 0.6896 → fake | 0.0463 → real | -0.6433 |
| `YouTube-real/00236.mp4` | real | 0.6416 → fake | 0.0162 → real | -0.6254 |
| `YouTube-real/00254.mp4` | real | 0.9442 → fake | 0.0552 → real | -0.8890 |
| `YouTube-real/00257.mp4` | real | 0.6674 → fake | 0.4660 → real | -0.2014 |
| `YouTube-real/00258.mp4` | real | 0.9203 → fake | 0.2699 → real | -0.6504 |
| `YouTube-real/00259.mp4` | real | 0.7194 → fake | 0.1537 → real | -0.5657 |
| `YouTube-real/00260.mp4` | real | 0.4088 → real | 0.6469 → fake | +0.2381 |
| `YouTube-real/00264.mp4` | real | 0.7691 → fake | 0.4648 → real | -0.3043 |
| `YouTube-real/00281.mp4` | real | 0.9130 → fake | 0.3684 → real | -0.5446 |

## Incorrectly classified video identities

The tables list every error; scores are fake-class softmax outputs. The matching score in the other arm is included for paired comparison.

### Real videos called fake by full-frame (172)

| Video | Full-frame fake score | MTCNN fake score | MTCNN prediction |
|---|---:|---:|---|
| `Celeb-real/id0_0001.mp4` | 0.7098 | 0.6438 | fake |
| `Celeb-real/id10_0001.mp4` | 0.8890 | 0.6814 | fake |
| `Celeb-real/id10_0007.mp4` | 0.9199 | 0.8632 | fake |
| `Celeb-real/id11_0006.mp4` | 0.9004 | 0.9259 | fake |
| `Celeb-real/id11_0008.mp4` | 0.9268 | 0.8612 | fake |
| `Celeb-real/id12_0000.mp4` | 0.9589 | 0.8853 | fake |
| `Celeb-real/id12_0005.mp4` | 0.9875 | 0.9146 | fake |
| `Celeb-real/id13_0004.mp4` | 0.9264 | 0.9325 | fake |
| `Celeb-real/id13_0011.mp4` | 0.9930 | 0.9729 | fake |
| `Celeb-real/id13_0013.mp4` | 0.9555 | 0.9610 | fake |
| `Celeb-real/id16_0007.mp4` | 0.8460 | 0.8880 | fake |
| `Celeb-real/id16_0010.mp4` | 0.8978 | 0.8569 | fake |
| `Celeb-real/id16_0011.mp4` | 0.9505 | 0.9186 | fake |
| `Celeb-real/id17_0000.mp4` | 0.9394 | 0.8082 | fake |
| `Celeb-real/id17_0002.mp4` | 0.9245 | 0.7628 | fake |
| `Celeb-real/id19_0005.mp4` | 0.8351 | 0.6290 | fake |
| `Celeb-real/id19_0007.mp4` | 0.8971 | 0.8783 | fake |
| `Celeb-real/id1_0001.mp4` | 0.9230 | 0.8167 | fake |
| `Celeb-real/id1_0006.mp4` | 0.9011 | 0.6836 | fake |
| `Celeb-real/id1_0007.mp4` | 0.8770 | 0.5909 | fake |
| `Celeb-real/id1_0008.mp4` | 0.7138 | 0.3594 | real |
| `Celeb-real/id20_0008.mp4` | 0.9198 | 0.4556 | real |
| `Celeb-real/id21_0006.mp4` | 0.9100 | 0.8480 | fake |
| `Celeb-real/id21_0009.mp4` | 0.9565 | 0.8411 | fake |
| `Celeb-real/id22_0000.mp4` | 0.9562 | 0.6385 | fake |
| `Celeb-real/id22_0009.mp4` | 0.8692 | 0.6084 | fake |
| `Celeb-real/id23_0001.mp4` | 0.7519 | 0.7822 | fake |
| `Celeb-real/id24_0009.mp4` | 0.9248 | 0.1873 | real |
| `Celeb-real/id25_0010.mp4` | 0.9212 | 0.8124 | fake |
| `Celeb-real/id26_0008.mp4` | 0.8478 | 0.9072 | fake |
| `Celeb-real/id27_0008.mp4` | 0.9443 | 0.6429 | fake |
| `Celeb-real/id27_0009.mp4` | 0.9029 | 0.8821 | fake |
| `Celeb-real/id28_0004.mp4` | 0.7610 | 0.5651 | fake |
| `Celeb-real/id28_0007.mp4` | 0.8887 | 0.7751 | fake |
| `Celeb-real/id28_0009.mp4` | 0.9334 | 0.6606 | fake |
| `Celeb-real/id29_0008.mp4` | 0.9342 | 0.7336 | fake |
| `Celeb-real/id29_0009.mp4` | 0.9256 | 0.6558 | fake |
| `Celeb-real/id2_0001.mp4` | 0.9567 | 0.9294 | fake |
| `Celeb-real/id2_0002.mp4` | 0.8298 | 0.7671 | fake |
| `Celeb-real/id2_0003.mp4` | 0.8969 | 0.8991 | fake |
| `Celeb-real/id2_0004.mp4` | 0.5800 | 0.7303 | fake |
| `Celeb-real/id2_0008.mp4` | 0.9257 | 0.7807 | fake |
| `Celeb-real/id30_0007.mp4` | 0.9436 | 0.8715 | fake |
| `Celeb-real/id31_0003.mp4` | 0.8553 | 0.7889 | fake |
| `Celeb-real/id31_0004.mp4` | 0.7060 | 0.7425 | fake |
| `Celeb-real/id31_0007.mp4` | 0.7071 | 0.7075 | fake |
| `Celeb-real/id32_0002.mp4` | 0.9488 | 0.7105 | fake |
| `Celeb-real/id32_0003.mp4` | 0.8881 | 0.5662 | fake |
| `Celeb-real/id32_0006.mp4` | 0.8522 | 0.0726 | real |
| `Celeb-real/id32_0008.mp4` | 0.9418 | 0.4119 | real |
| `Celeb-real/id33_0002.mp4` | 0.9492 | 0.5600 | fake |
| `Celeb-real/id33_0005.mp4` | 0.9428 | 0.6297 | fake |
| `Celeb-real/id33_0008.mp4` | 0.9350 | 0.6962 | fake |
| `Celeb-real/id34_0006.mp4` | 0.9685 | 0.5240 | fake |
| `Celeb-real/id35_0000.mp4` | 0.9647 | 0.5817 | fake |
| `Celeb-real/id35_0003.mp4` | 0.9423 | 0.9140 | fake |
| `Celeb-real/id35_0008.mp4` | 0.8716 | 0.3087 | real |
| `Celeb-real/id36_0000.mp4` | 0.8963 | 0.5817 | fake |
| `Celeb-real/id36_0001.mp4` | 0.7634 | 0.5091 | fake |
| `Celeb-real/id36_0002.mp4` | 0.9413 | 0.5617 | fake |
| `Celeb-real/id36_0006.mp4` | 0.8928 | 0.5954 | fake |
| `Celeb-real/id36_0008.mp4` | 0.9216 | 0.4526 | real |
| `Celeb-real/id37_0004.mp4` | 0.8954 | 0.5017 | fake |
| `Celeb-real/id37_0005.mp4` | 0.8194 | 0.7689 | fake |
| `Celeb-real/id37_0009.mp4` | 0.9191 | 0.7525 | fake |
| `Celeb-real/id39_0004.mp4` | 0.9882 | 0.9130 | fake |
| `Celeb-real/id39_0005.mp4` | 0.9440 | 0.7980 | fake |
| `Celeb-real/id3_0001.mp4` | 0.9205 | 0.8813 | fake |
| `Celeb-real/id3_0002.mp4` | 0.9057 | 0.7768 | fake |
| `Celeb-real/id3_0008.mp4` | 0.9432 | 0.8371 | fake |
| `Celeb-real/id40_0003.mp4` | 0.9850 | 0.8766 | fake |
| `Celeb-real/id40_0009.mp4` | 0.9378 | 0.5751 | fake |
| `Celeb-real/id42_0002.mp4` | 0.9968 | 0.9130 | fake |
| `Celeb-real/id43_0001.mp4` | 0.9847 | 0.7562 | fake |
| `Celeb-real/id43_0002.mp4` | 0.9778 | 0.8355 | fake |
| `Celeb-real/id43_0006.mp4` | 0.9939 | 0.6354 | fake |
| `Celeb-real/id44_0001.mp4` | 0.9953 | 0.8174 | fake |
| `Celeb-real/id44_0003.mp4` | 0.9621 | 0.9535 | fake |
| `Celeb-real/id45_0003.mp4` | 0.9913 | 0.9596 | fake |
| `Celeb-real/id46_0000.mp4` | 0.9987 | 0.9227 | fake |
| `Celeb-real/id48_0000.mp4` | 0.9801 | 0.5655 | fake |
| `Celeb-real/id48_0003.mp4` | 0.9876 | 0.8160 | fake |
| `Celeb-real/id49_0004.mp4` | 0.9726 | 0.8751 | fake |
| `Celeb-real/id4_0004.mp4` | 0.9308 | 0.6896 | fake |
| `Celeb-real/id50_0000.mp4` | 0.9636 | 0.8030 | fake |
| `Celeb-real/id50_0003.mp4` | 0.9804 | 0.6304 | fake |
| `Celeb-real/id50_0006.mp4` | 0.9673 | 0.8246 | fake |
| `Celeb-real/id51_0001.mp4` | 0.9580 | 0.9585 | fake |
| `Celeb-real/id51_0005.mp4` | 0.8609 | 0.6759 | fake |
| `Celeb-real/id51_0006.mp4` | 0.9912 | 0.8350 | fake |
| `Celeb-real/id52_0001.mp4` | 0.9613 | 0.8909 | fake |
| `Celeb-real/id52_0002.mp4` | 0.9529 | 0.8756 | fake |
| `Celeb-real/id53_0000.mp4` | 0.9853 | 0.9590 | fake |
| `Celeb-real/id53_0003.mp4` | 0.9968 | 0.7511 | fake |
| `Celeb-real/id53_0007.mp4` | 0.9977 | 0.9595 | fake |
| `Celeb-real/id54_0007.mp4` | 0.9580 | 0.6698 | fake |
| `Celeb-real/id56_0000.mp4` | 0.9842 | 0.8293 | fake |
| `Celeb-real/id56_0002.mp4` | 0.9812 | 0.6939 | fake |
| `Celeb-real/id56_0009.mp4` | 0.9600 | 0.6972 | fake |
| `Celeb-real/id57_0003.mp4` | 0.9982 | 0.8484 | fake |
| `Celeb-real/id57_0007.mp4` | 0.9949 | 0.8837 | fake |
| `Celeb-real/id58_0002.mp4` | 0.9958 | 0.9571 | fake |
| `Celeb-real/id6_0002.mp4` | 0.8776 | 0.6768 | fake |
| `Celeb-real/id6_0005.mp4` | 0.8474 | 0.7775 | fake |
| `Celeb-real/id7_0006.mp4` | 0.9827 | 0.8602 | fake |
| `Celeb-real/id8_0000.mp4` | 0.9688 | 0.8316 | fake |
| `Celeb-real/id8_0009.mp4` | 0.9383 | 0.8930 | fake |
| `Celeb-real/id9_0000.mp4` | 0.9429 | 0.7702 | fake |
| `YouTube-real/00011.mp4` | 0.9350 | 0.7858 | fake |
| `YouTube-real/00021.mp4` | 0.6815 | 0.6955 | fake |
| `YouTube-real/00023.mp4` | 0.9280 | 0.4896 | real |
| `YouTube-real/00024.mp4` | 0.9965 | 0.3249 | real |
| `YouTube-real/00036.mp4` | 0.6353 | 0.2570 | real |
| `YouTube-real/00047.mp4` | 0.9902 | 0.7962 | fake |
| `YouTube-real/00048.mp4` | 0.8275 | 0.5483 | fake |
| `YouTube-real/00061.mp4` | 0.9215 | 0.4923 | real |
| `YouTube-real/00063.mp4` | 0.7217 | 0.1420 | real |
| `YouTube-real/00076.mp4` | 0.9643 | 0.7989 | fake |
| `YouTube-real/00082.mp4` | 0.9967 | 0.9820 | fake |
| `YouTube-real/00092.mp4` | 0.6242 | 0.0637 | real |
| `YouTube-real/00095.mp4` | 0.6585 | 0.1792 | real |
| `YouTube-real/00106.mp4` | 0.9780 | 0.8359 | fake |
| `YouTube-real/00119.mp4` | 0.9698 | 0.0757 | real |
| `YouTube-real/00133.mp4` | 0.9609 | 0.2156 | real |
| `YouTube-real/00138.mp4` | 0.8345 | 0.4273 | real |
| `YouTube-real/00168.mp4` | 0.9915 | 0.6297 | fake |
| `YouTube-real/00170.mp4` | 0.9360 | 0.6312 | fake |
| `YouTube-real/00188.mp4` | 0.9005 | 0.6438 | fake |
| `YouTube-real/00193.mp4` | 0.9719 | 0.2662 | real |
| `YouTube-real/00194.mp4` | 0.8651 | 0.6471 | fake |
| `YouTube-real/00197.mp4` | 0.9043 | 0.8041 | fake |
| `YouTube-real/00202.mp4` | 0.8141 | 0.9524 | fake |
| `YouTube-real/00207.mp4` | 0.7711 | 0.3431 | real |
| `YouTube-real/00208.mp4` | 0.8007 | 0.1161 | real |
| `YouTube-real/00213.mp4` | 0.6896 | 0.0463 | real |
| `YouTube-real/00227.mp4` | 0.9982 | 0.9786 | fake |
| `YouTube-real/00236.mp4` | 0.6416 | 0.0162 | real |
| `YouTube-real/00244.mp4` | 0.9171 | 0.8430 | fake |
| `YouTube-real/00251.mp4` | 0.9558 | 0.8051 | fake |
| `YouTube-real/00254.mp4` | 0.9442 | 0.0552 | real |
| `YouTube-real/00255.mp4` | 0.9903 | 0.7994 | fake |
| `YouTube-real/00256.mp4` | 0.9854 | 0.8364 | fake |
| `YouTube-real/00257.mp4` | 0.6674 | 0.4660 | real |
| `YouTube-real/00258.mp4` | 0.9203 | 0.2699 | real |
| `YouTube-real/00259.mp4` | 0.7194 | 0.1537 | real |
| `YouTube-real/00262.mp4` | 0.9677 | 0.5395 | fake |
| `YouTube-real/00263.mp4` | 0.7993 | 0.6648 | fake |
| `YouTube-real/00264.mp4` | 0.7691 | 0.4648 | real |
| `YouTube-real/00265.mp4` | 0.7954 | 0.7894 | fake |
| `YouTube-real/00267.mp4` | 0.9850 | 0.7700 | fake |
| `YouTube-real/00268.mp4` | 0.8501 | 0.7603 | fake |
| `YouTube-real/00269.mp4` | 0.9670 | 0.8553 | fake |
| `YouTube-real/00270.mp4` | 0.9736 | 0.8660 | fake |
| `YouTube-real/00271.mp4` | 0.9238 | 0.6401 | fake |
| `YouTube-real/00272.mp4` | 0.8960 | 0.5899 | fake |
| `YouTube-real/00273.mp4` | 0.9549 | 0.5966 | fake |
| `YouTube-real/00274.mp4` | 0.9980 | 0.7590 | fake |
| `YouTube-real/00275.mp4` | 0.9932 | 0.9295 | fake |
| `YouTube-real/00276.mp4` | 0.9973 | 0.9016 | fake |
| `YouTube-real/00277.mp4` | 0.9741 | 0.8762 | fake |
| `YouTube-real/00278.mp4` | 0.7582 | 0.7557 | fake |
| `YouTube-real/00279.mp4` | 0.8863 | 0.8147 | fake |
| `YouTube-real/00280.mp4` | 0.9610 | 0.8194 | fake |
| `YouTube-real/00281.mp4` | 0.9130 | 0.3684 | real |
| `YouTube-real/00282.mp4` | 0.9736 | 0.8405 | fake |
| `YouTube-real/00283.mp4` | 0.8693 | 0.5290 | fake |
| `YouTube-real/00284.mp4` | 0.9762 | 0.7951 | fake |
| `YouTube-real/00285.mp4` | 0.9790 | 0.8358 | fake |
| `YouTube-real/00286.mp4` | 0.9255 | 0.7666 | fake |
| `YouTube-real/00287.mp4` | 0.9401 | 0.8083 | fake |
| `YouTube-real/00288.mp4` | 0.9689 | 0.7713 | fake |
| `YouTube-real/00289.mp4` | 0.9700 | 0.6302 | fake |

### Real videos called fake by MTCNN (145)

| Video | Full-frame fake score | MTCNN fake score | MTCNN prediction |
|---|---:|---:|---|
| `Celeb-real/id0_0001.mp4` | 0.7098 | 0.6438 | fake |
| `Celeb-real/id10_0001.mp4` | 0.8890 | 0.6814 | fake |
| `Celeb-real/id10_0007.mp4` | 0.9199 | 0.8632 | fake |
| `Celeb-real/id11_0006.mp4` | 0.9004 | 0.9259 | fake |
| `Celeb-real/id11_0008.mp4` | 0.9268 | 0.8612 | fake |
| `Celeb-real/id12_0000.mp4` | 0.9589 | 0.8853 | fake |
| `Celeb-real/id12_0005.mp4` | 0.9875 | 0.9146 | fake |
| `Celeb-real/id13_0004.mp4` | 0.9264 | 0.9325 | fake |
| `Celeb-real/id13_0011.mp4` | 0.9930 | 0.9729 | fake |
| `Celeb-real/id13_0013.mp4` | 0.9555 | 0.9610 | fake |
| `Celeb-real/id16_0007.mp4` | 0.8460 | 0.8880 | fake |
| `Celeb-real/id16_0010.mp4` | 0.8978 | 0.8569 | fake |
| `Celeb-real/id16_0011.mp4` | 0.9505 | 0.9186 | fake |
| `Celeb-real/id17_0000.mp4` | 0.9394 | 0.8082 | fake |
| `Celeb-real/id17_0002.mp4` | 0.9245 | 0.7628 | fake |
| `Celeb-real/id19_0005.mp4` | 0.8351 | 0.6290 | fake |
| `Celeb-real/id19_0007.mp4` | 0.8971 | 0.8783 | fake |
| `Celeb-real/id1_0001.mp4` | 0.9230 | 0.8167 | fake |
| `Celeb-real/id1_0006.mp4` | 0.9011 | 0.6836 | fake |
| `Celeb-real/id1_0007.mp4` | 0.8770 | 0.5909 | fake |
| `Celeb-real/id21_0006.mp4` | 0.9100 | 0.8480 | fake |
| `Celeb-real/id21_0009.mp4` | 0.9565 | 0.8411 | fake |
| `Celeb-real/id22_0000.mp4` | 0.9562 | 0.6385 | fake |
| `Celeb-real/id22_0009.mp4` | 0.8692 | 0.6084 | fake |
| `Celeb-real/id23_0001.mp4` | 0.7519 | 0.7822 | fake |
| `Celeb-real/id25_0010.mp4` | 0.9212 | 0.8124 | fake |
| `Celeb-real/id26_0008.mp4` | 0.8478 | 0.9072 | fake |
| `Celeb-real/id27_0008.mp4` | 0.9443 | 0.6429 | fake |
| `Celeb-real/id27_0009.mp4` | 0.9029 | 0.8821 | fake |
| `Celeb-real/id28_0004.mp4` | 0.7610 | 0.5651 | fake |
| `Celeb-real/id28_0007.mp4` | 0.8887 | 0.7751 | fake |
| `Celeb-real/id28_0009.mp4` | 0.9334 | 0.6606 | fake |
| `Celeb-real/id29_0008.mp4` | 0.9342 | 0.7336 | fake |
| `Celeb-real/id29_0009.mp4` | 0.9256 | 0.6558 | fake |
| `Celeb-real/id2_0001.mp4` | 0.9567 | 0.9294 | fake |
| `Celeb-real/id2_0002.mp4` | 0.8298 | 0.7671 | fake |
| `Celeb-real/id2_0003.mp4` | 0.8969 | 0.8991 | fake |
| `Celeb-real/id2_0004.mp4` | 0.5800 | 0.7303 | fake |
| `Celeb-real/id2_0008.mp4` | 0.9257 | 0.7807 | fake |
| `Celeb-real/id30_0007.mp4` | 0.9436 | 0.8715 | fake |
| `Celeb-real/id31_0003.mp4` | 0.8553 | 0.7889 | fake |
| `Celeb-real/id31_0004.mp4` | 0.7060 | 0.7425 | fake |
| `Celeb-real/id31_0007.mp4` | 0.7071 | 0.7075 | fake |
| `Celeb-real/id32_0002.mp4` | 0.9488 | 0.7105 | fake |
| `Celeb-real/id32_0003.mp4` | 0.8881 | 0.5662 | fake |
| `Celeb-real/id33_0002.mp4` | 0.9492 | 0.5600 | fake |
| `Celeb-real/id33_0005.mp4` | 0.9428 | 0.6297 | fake |
| `Celeb-real/id33_0008.mp4` | 0.9350 | 0.6962 | fake |
| `Celeb-real/id34_0006.mp4` | 0.9685 | 0.5240 | fake |
| `Celeb-real/id35_0000.mp4` | 0.9647 | 0.5817 | fake |
| `Celeb-real/id35_0003.mp4` | 0.9423 | 0.9140 | fake |
| `Celeb-real/id36_0000.mp4` | 0.8963 | 0.5817 | fake |
| `Celeb-real/id36_0001.mp4` | 0.7634 | 0.5091 | fake |
| `Celeb-real/id36_0002.mp4` | 0.9413 | 0.5617 | fake |
| `Celeb-real/id36_0006.mp4` | 0.8928 | 0.5954 | fake |
| `Celeb-real/id37_0004.mp4` | 0.8954 | 0.5017 | fake |
| `Celeb-real/id37_0005.mp4` | 0.8194 | 0.7689 | fake |
| `Celeb-real/id37_0009.mp4` | 0.9191 | 0.7525 | fake |
| `Celeb-real/id39_0004.mp4` | 0.9882 | 0.9130 | fake |
| `Celeb-real/id39_0005.mp4` | 0.9440 | 0.7980 | fake |
| `Celeb-real/id3_0001.mp4` | 0.9205 | 0.8813 | fake |
| `Celeb-real/id3_0002.mp4` | 0.9057 | 0.7768 | fake |
| `Celeb-real/id3_0008.mp4` | 0.9432 | 0.8371 | fake |
| `Celeb-real/id40_0003.mp4` | 0.9850 | 0.8766 | fake |
| `Celeb-real/id40_0009.mp4` | 0.9378 | 0.5751 | fake |
| `Celeb-real/id42_0002.mp4` | 0.9968 | 0.9130 | fake |
| `Celeb-real/id43_0001.mp4` | 0.9847 | 0.7562 | fake |
| `Celeb-real/id43_0002.mp4` | 0.9778 | 0.8355 | fake |
| `Celeb-real/id43_0006.mp4` | 0.9939 | 0.6354 | fake |
| `Celeb-real/id44_0001.mp4` | 0.9953 | 0.8174 | fake |
| `Celeb-real/id44_0003.mp4` | 0.9621 | 0.9535 | fake |
| `Celeb-real/id45_0003.mp4` | 0.9913 | 0.9596 | fake |
| `Celeb-real/id46_0000.mp4` | 0.9987 | 0.9227 | fake |
| `Celeb-real/id48_0000.mp4` | 0.9801 | 0.5655 | fake |
| `Celeb-real/id48_0003.mp4` | 0.9876 | 0.8160 | fake |
| `Celeb-real/id49_0004.mp4` | 0.9726 | 0.8751 | fake |
| `Celeb-real/id4_0004.mp4` | 0.9308 | 0.6896 | fake |
| `Celeb-real/id50_0000.mp4` | 0.9636 | 0.8030 | fake |
| `Celeb-real/id50_0003.mp4` | 0.9804 | 0.6304 | fake |
| `Celeb-real/id50_0006.mp4` | 0.9673 | 0.8246 | fake |
| `Celeb-real/id51_0001.mp4` | 0.9580 | 0.9585 | fake |
| `Celeb-real/id51_0005.mp4` | 0.8609 | 0.6759 | fake |
| `Celeb-real/id51_0006.mp4` | 0.9912 | 0.8350 | fake |
| `Celeb-real/id52_0001.mp4` | 0.9613 | 0.8909 | fake |
| `Celeb-real/id52_0002.mp4` | 0.9529 | 0.8756 | fake |
| `Celeb-real/id53_0000.mp4` | 0.9853 | 0.9590 | fake |
| `Celeb-real/id53_0003.mp4` | 0.9968 | 0.7511 | fake |
| `Celeb-real/id53_0007.mp4` | 0.9977 | 0.9595 | fake |
| `Celeb-real/id54_0007.mp4` | 0.9580 | 0.6698 | fake |
| `Celeb-real/id56_0000.mp4` | 0.9842 | 0.8293 | fake |
| `Celeb-real/id56_0002.mp4` | 0.9812 | 0.6939 | fake |
| `Celeb-real/id56_0009.mp4` | 0.9600 | 0.6972 | fake |
| `Celeb-real/id57_0003.mp4` | 0.9982 | 0.8484 | fake |
| `Celeb-real/id57_0007.mp4` | 0.9949 | 0.8837 | fake |
| `Celeb-real/id58_0002.mp4` | 0.9958 | 0.9571 | fake |
| `Celeb-real/id6_0002.mp4` | 0.8776 | 0.6768 | fake |
| `Celeb-real/id6_0005.mp4` | 0.8474 | 0.7775 | fake |
| `Celeb-real/id7_0006.mp4` | 0.9827 | 0.8602 | fake |
| `Celeb-real/id8_0000.mp4` | 0.9688 | 0.8316 | fake |
| `Celeb-real/id8_0009.mp4` | 0.9383 | 0.8930 | fake |
| `Celeb-real/id9_0000.mp4` | 0.9429 | 0.7702 | fake |
| `YouTube-real/00011.mp4` | 0.9350 | 0.7858 | fake |
| `YouTube-real/00021.mp4` | 0.6815 | 0.6955 | fake |
| `YouTube-real/00047.mp4` | 0.9902 | 0.7962 | fake |
| `YouTube-real/00048.mp4` | 0.8275 | 0.5483 | fake |
| `YouTube-real/00076.mp4` | 0.9643 | 0.7989 | fake |
| `YouTube-real/00082.mp4` | 0.9967 | 0.9820 | fake |
| `YouTube-real/00106.mp4` | 0.9780 | 0.8359 | fake |
| `YouTube-real/00168.mp4` | 0.9915 | 0.6297 | fake |
| `YouTube-real/00170.mp4` | 0.9360 | 0.6312 | fake |
| `YouTube-real/00188.mp4` | 0.9005 | 0.6438 | fake |
| `YouTube-real/00194.mp4` | 0.8651 | 0.6471 | fake |
| `YouTube-real/00197.mp4` | 0.9043 | 0.8041 | fake |
| `YouTube-real/00202.mp4` | 0.8141 | 0.9524 | fake |
| `YouTube-real/00227.mp4` | 0.9982 | 0.9786 | fake |
| `YouTube-real/00244.mp4` | 0.9171 | 0.8430 | fake |
| `YouTube-real/00251.mp4` | 0.9558 | 0.8051 | fake |
| `YouTube-real/00255.mp4` | 0.9903 | 0.7994 | fake |
| `YouTube-real/00256.mp4` | 0.9854 | 0.8364 | fake |
| `YouTube-real/00260.mp4` | 0.4088 | 0.6469 | fake |
| `YouTube-real/00262.mp4` | 0.9677 | 0.5395 | fake |
| `YouTube-real/00263.mp4` | 0.7993 | 0.6648 | fake |
| `YouTube-real/00265.mp4` | 0.7954 | 0.7894 | fake |
| `YouTube-real/00267.mp4` | 0.9850 | 0.7700 | fake |
| `YouTube-real/00268.mp4` | 0.8501 | 0.7603 | fake |
| `YouTube-real/00269.mp4` | 0.9670 | 0.8553 | fake |
| `YouTube-real/00270.mp4` | 0.9736 | 0.8660 | fake |
| `YouTube-real/00271.mp4` | 0.9238 | 0.6401 | fake |
| `YouTube-real/00272.mp4` | 0.8960 | 0.5899 | fake |
| `YouTube-real/00273.mp4` | 0.9549 | 0.5966 | fake |
| `YouTube-real/00274.mp4` | 0.9980 | 0.7590 | fake |
| `YouTube-real/00275.mp4` | 0.9932 | 0.9295 | fake |
| `YouTube-real/00276.mp4` | 0.9973 | 0.9016 | fake |
| `YouTube-real/00277.mp4` | 0.9741 | 0.8762 | fake |
| `YouTube-real/00278.mp4` | 0.7582 | 0.7557 | fake |
| `YouTube-real/00279.mp4` | 0.8863 | 0.8147 | fake |
| `YouTube-real/00280.mp4` | 0.9610 | 0.8194 | fake |
| `YouTube-real/00282.mp4` | 0.9736 | 0.8405 | fake |
| `YouTube-real/00283.mp4` | 0.8693 | 0.5290 | fake |
| `YouTube-real/00284.mp4` | 0.9762 | 0.7951 | fake |
| `YouTube-real/00285.mp4` | 0.9790 | 0.8358 | fake |
| `YouTube-real/00286.mp4` | 0.9255 | 0.7666 | fake |
| `YouTube-real/00287.mp4` | 0.9401 | 0.8083 | fake |
| `YouTube-real/00288.mp4` | 0.9689 | 0.7713 | fake |
| `YouTube-real/00289.mp4` | 0.9700 | 0.6302 | fake |

### Fake videos called real by full-frame (0)

| Video | Full-frame fake score | MTCNN fake score | MTCNN prediction |
|---|---:|---:|---|
| None | — | — | — |

### Fake videos called real by MTCNN (22)

| Video | Full-frame fake score | MTCNN fake score | MTCNN prediction |
|---|---:|---:|---|
| `Celeb-synthesis/id1_id9_0007.mp4` | 0.8300 | 0.4588 | real |
| `Celeb-synthesis/id23_id16_0003.mp4` | 0.9311 | 0.3454 | real |
| `Celeb-synthesis/id23_id26_0003.mp4` | 0.9201 | 0.4067 | real |
| `Celeb-synthesis/id23_id2_0007.mp4` | 0.8843 | 0.2133 | real |
| `Celeb-synthesis/id24_id20_0009.mp4` | 0.9205 | 0.2587 | real |
| `Celeb-synthesis/id24_id21_0006.mp4` | 0.9038 | 0.3296 | real |
| `Celeb-synthesis/id24_id26_0004.mp4` | 0.9144 | 0.4804 | real |
| `Celeb-synthesis/id24_id26_0009.mp4` | 0.9261 | 0.2302 | real |
| `Celeb-synthesis/id28_id3_0001.mp4` | 0.9471 | 0.4193 | real |
| `Celeb-synthesis/id28_id6_0006.mp4` | 0.9638 | 0.4882 | real |
| `Celeb-synthesis/id32_id31_0006.mp4` | 0.8604 | 0.1172 | real |
| `Celeb-synthesis/id32_id33_0004.mp4` | 0.8589 | 0.3647 | real |
| `Celeb-synthesis/id33_id29_0004.mp4` | 0.8251 | 0.3310 | real |
| `Celeb-synthesis/id34_id32_0007.mp4` | 0.8722 | 0.3021 | real |
| `Celeb-synthesis/id35_id23_0007.mp4` | 0.8951 | 0.4804 | real |
| `Celeb-synthesis/id35_id31_0007.mp4` | 0.8921 | 0.4836 | real |
| `Celeb-synthesis/id35_id31_0009.mp4` | 0.9016 | 0.2193 | real |
| `Celeb-synthesis/id35_id32_0007.mp4` | 0.8728 | 0.4105 | real |
| `Celeb-synthesis/id38_id33_0005.mp4` | 0.8682 | 0.4564 | real |
| `Celeb-synthesis/id50_id56_0005.mp4` | 0.9985 | 0.4029 | real |
| `Celeb-synthesis/id54_id49_0003.mp4` | 0.9954 | 0.4009 | real |
| `Celeb-synthesis/id8_id5_0008.mp4` | 0.6699 | 0.3193 | real |

- False-positive overlap: 144 real videos are false positives in both; 28 are full-frame-only errors; 1 are MTCNN-only errors.
- Full-frame has no fake false negatives. The two arms have 51 differing hard predictions (28 corrected by MTCNN, 23 regressions).

## Frame-level contribution to errors

Frame-score votes below count frames with score ≥0.5; this is a diagnostic only, not a change to the video aggregation rule.

- Full-frame real false positives: 7/8 frames: 2, 8/8 frames: 170. Removing the highest-scoring frame and averaging the remaining 7 still leaves all 172 videos above 0.5. These errors are not explained by one isolated high frame.
- MTCNN real false positives: 4/8 frames: 4, 5/8 frames: 7, 6/8 frames: 10, 7/8 frames: 25, 8/8 frames: 99. Removing the highest-scoring frame makes 4/145 fall below 0.5; the remaining 141 still classify fake, consistent with broadly elevated frame scores.
- MTCNN fake false negatives: 0/8 frames: 5, 1/8 frames: 6, 2/8 frames: 3, 3/8 frames: 3, 4/8 frames: 4, 5/8 frames: 1. Removing the lowest-scoring frame would restore a fake video-level score for 3/22; 19 remain below threshold. Most misses therefore are not attributable to a single low-score frame.
- Per-frame scores are rounded to four decimals in the saved JSON, so leave-one-frame-out checks are approximate for scores very close to the threshold.

## MTCNN detection and crop consistency

- Rechecked the same 8 sampled frames/video with the configured MTCNN detector: 4141/4144 frames had a valid largest-face crop; 3 had no valid face crop; detector exceptions: 0. This matches the saved crop audit. Median per-video detection coverage was 8/8 frames; overall median coverage is 100.0%.
- After 20% padding, median crop area was 10.5% of the original frame. Across videos, median within-video normalized center spread was 0.081; 90th percentile 0.179. Median per-video crop-area coefficient of variation was 0.052.
- MTCNN false-negative videos had median crop area 5.5% of frame versus 10.8% for MTCNN-correct videos; their median crop-area CV was 0.074 versus 0.051. This is consistent with the missed-fake group tending to have smaller face crops, but is not causal evidence.
- The MTCNN false-positive group’s median crop-area CV (0.053) is close to the correctly classified group (0.051); the false-negative group is higher (0.074, n=22). Together with near-complete detection coverage, this does not indicate widespread detector failure, though the false-negative subset merits visual review. Large center shifts/area changes can also reflect actual subject motion, pose, shot changes, or a switch in which face is largest—not necessarily erroneous MTCNN boxes.
- Highest measured normalized center spread: `Celeb-synthesis/id44_id41_0005.mp4` (0.849). Largest crop-area CV: `YouTube-real/00063.mp4` (1.065). These outliers warrant visual inspection; the diagnostic has no saved bounding-box tracks or face identity labels.
- Videos with at least one full-frame fallback: `Celeb-real/id10_0007.mp4` (1 frame), `Celeb-real/id10_0001.mp4` (1 frame), `Celeb-real/id8_0009.mp4` (1 frame).

## Recommendations for follow-up (without changing the current model)

1. Visually inspect MTCNN crops for the 22 MTCNN false negatives, especially videos with smaller crop area, and the highest crop-geometry outliers. Confirm face identity/track continuity and padding; distinguish true subject motion from detector jitter.
2. On a separate development split, compare fixed, predeclared crop policies (largest face vs. temporally consistent face tracking; current 20% padding vs. a small set of prespecified margins). Do not select settings using this test set.
3. Preserve paired video-level evaluation and report class-balanced metrics, per-subset/identity results, confidence intervals, and a second independent dataset before making a production decision.
4. If threshold selection is later needed, select it only on a development/validation set with an explicit false-positive/false-negative cost target, then freeze it before a new held-out evaluation.

## Artifacts and scope

Per-video probability and per-frame score arrays remain in the immutable source JSONs: [full-frame](./celeb_df_fulltest_exp_a_fullframe.json) and [MTCNN](./celeb_df_fulltest_exp_b_mtcnn.json). Baseline aggregate results are in [the comparison report](./celeb_df_fulltest_comparison_report.md). This report is diagnostic only; it makes no model, threshold, or production changes.
