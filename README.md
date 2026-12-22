# Comparing digital reconstructions of lacquer surfaces

**Xuelan He and Qiling Huang**  
Research data for *Texture and gradient measures rank digital reconstructions of lacquer surfaces differently*.

[Download all files](https://github.com/QilingHuang/lacquer-reconstruction-data/archive/refs/heads/main.zip) · [Measurements](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Measurements.csv) · [Photograph sources and credits](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Sources.csv) · [Training inventory](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Training-inventory.csv)

## Which files do I need?

| Purpose | Download | Contents |
| --- | --- | --- |
| Inspect the two main comparisons | [Measurements.csv](Measurements.csv) | One row for each of 209 photographs, six workflows and three distances. Identical to Supplementary Data 3. |
| Trace the photographs | [Sources.csv](Sources.csv) | Supplementary Data 2. Filter `Record_set` to `Study` for the 209 records. The other rows describe the training archive, 173 later screening records and eight figure credits. |
| Recompute the numerical results | [Analysis.zip](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Analysis.zip) | All measurements, 209 masks, analysis and modelling code, model settings, 11 checkpoint files and training records. The statistical analysis runs offline without a GPU or source photographs. |
| Recreate the four figures | [Examples-A.zip](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Examples-A.zip) and [Examples-B.zip](https://raw.githubusercontent.com/QilingHuang/lacquer-reconstruction-data/main/Examples-B.zip) | Six CC0 photographic examples by Gary Todd and the corresponding digital outputs. Extract both alongside the contents of Analysis.zip. |
| Check the training collection | [Training-inventory.csv](Training-inventory.csv) | File identifiers, relative paths, dimensions and SHA-256 digests for 2,194 training photographs. The same inventory is in the analysis archive. |

## Read the measurements

The unit is a photograph. Multiple views may show the same object. Use `split=check` for the 157 photographs in the main tables. These photographs had previously been inspected. The 52 `dev` photographs were used for development. No independent test set is implied.

- `width_px`, `height_px` and `mask_px` give the image dimensions and number of selected pixels. `mask_fraction` is a proportion from 0 to 1. `mask_sha256` is the digest of the decoded single-channel mask bytes. Use `id` to join the records to the mask filenames and to `Identifier` in the source register.
- The prefixes `untouched`, `lama`, `corrected`, `direct_patch`, `patch` and `learned` correspond to the six rows in Table 1. The last two workflows add detail to the corrected fill by patch transfer with attenuation or by a trained model.
- The suffixes `boundary`, `texture` and `gradient` denote distances for RGB steps at the boundary, high-pass residuals and Sobel magnitudes. Smaller values indicate closer local distributions. These measurements cannot establish the historical appearance of lost material. J11_05 has blank gradient entries because too few pixels were available.
- `original_opposite`, `matched_near_opposite` and `matched_far_opposite` compare patch transfer with learned detail. A value of 1 indicates strict opposite rankings. A 0 includes agreement or a tie. The fields are blank for development photographs. The original definition uses separate sampling regions for the two features. The matched definitions use identical interior pixels and either the near or the far exterior band.

## Reproduce the results

Download the complete repository ZIP and extract it. Run the following in its top-level directory. The first command checks file hashes and recalculates the main counts with the Python standard library. The next commands unpack the numerical records into a separate working directory and regenerate six result tables. The reference versions are Python 3.11 and NumPy 2.4.6.

```sh
python verify.py
python -m zipfile -e Analysis.zip work
python work/analysis/analysis.py
python work/analysis/robustness.py
```

The expected counts of opposite rankings are 77, 55 and 58 among 157 photographs under the original, matched near and matched far definitions. Twenty-one photographs show opposite rankings under all three definitions. Detailed outputs appear in `work/analysis/`. Use `work/README.txt` for workflow labels and the steps needed to remeasure pixels or fit a model.

To redraw the figures, install Matplotlib 3.10.7 and Pillow in the same environment and run the following commands.

```sh
python -m zipfile -e Examples-A.zip work
python -m zipfile -e Examples-B.zip work
python work/analysis/figures.py work/analysis figures work/examples/cases work/examples/predictions
```

The three archives together reproduce all 461 files of Supplementary Data 1. Each file retains its original path and contents. The top-level checksum list covers the downloads. The inner list covers the extracted supplement.

## Image access and rights

The separate [LacquerArt-2194 v1.0.0 training collection](https://zenodo.org/records/21288810) is available by request through Zenodo under the depositor's terms. Third-party rights restrict redistribution of the JPEGs. Its 2,194 files were used for training and are separate from the 209 study photographs. The inventory records their identity without distributing the images.

The source register links each study photograph to its source and records the applicable terms. Six CC0 examples are distributed here with credits in `work/examples/Credits.txt`. Other source photographs, third-party model assets and materials restricted to editorial review are excluded. Rerunning model training or reconstructing every output requires the relevant authorised images and external model assets. A digital reconstruction is a proposed fill and does not document a physical conservation treatment.
