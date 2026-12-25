# Inverse Problems and Imaging

A laboratory course built on [sel](https://github.com/tjamescouch/sel) and [sellab](https://github.com/tjamescouch/sellab). In an inverse problem the answer is one kind of thing (a picture) and the data are another (counts, projections, blurred samples). A selection states the reconstruction as the picture that best explains the data under a model and a penalty.

**The one claim it teaches:** a fit that looks right can still leave structure in its residuals.

**Audience:** advanced undergraduates or first-year graduate students in imaging, medical physics, signal processing or applied mathematics.

**Prerequisite:** [Selections and Solvers](../selections-and-solvers/README.md).

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-ct/README.md) | The smallest residual is not the best picture | 90 min | Tomography from photon counts: misfit against error, over- and under-fitting, a leftover map read as a picture, a model that is itself approximate (`ct.sel`) |
| [Lab 01](lab01-xray/README.md) | Clean residuals, six different answers | 90 min | A spectrum from 23 transmission readings: fits that all match the data, what holds still when the penalty changes and what does not (`xray.sel`) |
| [Lab 02](lab02-denoise/README.md) | What the denoiser took away | 90 min | Five denoisers differing in one term: the removed part drawn as a picture, compared with the noise in flat regions, at edges and at spikes (`denoise.sel`) |
| [Lab 03](lab03-color/README.md) | Zero residual, four answers | 90 min | A spectrum from three numbers: exact fits that differ wherever the data do not look, shown up by lights the data never saw; bounds enforced at points (`upsample.sel`) |
| [Lab 04](lab04-dicom/README.md) | A real slice, and where the error lives | 90 min | Lab 00's program on a real CT slice: one error figure broken down by tissue and drawn as a map; a check on how the test data were made (`dicom.sel`) |

## How the labs fit together

| Lab | What the leftover looked like | What it told you |
|---|---|---|
| 00 | structured, even for the truth | the model is approximate; the smallest misfit is not the best picture |
| 01 | clean | the answer is consistent with the data, and so are five others |
| 02 | the noise, or the noise plus an outline of the scene | whether the denoiser took signal |
| 03 | exactly zero | nothing; the objective supplied everything beyond three numbers |
| 04 | near 1 at the best penalty | nothing about bone, where the error was twice the average |

Labs 00 and 02 use the leftover to catch a bad answer. Labs 01 and 03 show what it cannot catch. Lab 04 turns the same habit on the error figure.

## After this course

Students should ask of any reconstruction: what was left over and does it have structure, what moves when the penalty changes, and averaged over what.
